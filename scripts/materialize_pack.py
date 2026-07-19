#!/usr/bin/env python3
"""Materialize and verify the deterministic Next.js + Supabase skill pack."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any


LOCK_NAME = "pack.lock.json"
REGISTRY_RELATIVE = Path("packs") / "registry.json"
PRESERVED_PACK_FILES = ("PACK.md", "THIRD_PARTY.md")
VALID_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
COPY_IGNORE = shutil.ignore_patterns(
    ".git",
    ".DS_Store",
    "__pycache__",
    "*.pyc",
    "*.pyo",
)


class PackError(Exception):
    """An expected materialization or verification failure."""


@dataclass(frozen=True)
class SkillDefinition:
    name: str
    brick: str


@dataclass(frozen=True)
class PackDefinition:
    name: str
    description: str
    skills: tuple[SkillDefinition, ...]

    @property
    def relative_path(self) -> Path:
        return Path("packs") / self.name


def parse_arguments(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source-root",
        type=Path,
        default=Path.home() / ".config" / "skillshare" / "skills",
        help="canonical Skillshare skills directory",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="skills monorepo root",
    )
    parser.add_argument(
        "--pack",
        action="append",
        dest="packs",
        metavar="NAME",
        help="operate on one registered pack; repeat to select multiple packs",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the existing pack against its lock without writing files",
    )
    return parser.parse_args(argv)


def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise PackError(f"duplicate registry key: {key}")
        result[key] = value
    return result


def require_name(value: Any, label: str) -> str:
    if not isinstance(value, str) or not VALID_NAME.fullmatch(value):
        raise PackError(f"invalid {label}: {value!r}")
    return value


def load_registry(path: Path) -> tuple[PackDefinition, ...]:
    if not path.is_file():
        raise PackError(f"missing registry: {path}")
    try:
        raw = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=reject_duplicate_keys,
        )
    except (OSError, json.JSONDecodeError) as error:
        raise PackError(f"invalid registry: {error}") from error
    if not isinstance(raw, dict) or raw.get("schema_version") != 1:
        raise PackError("invalid registry: schema_version must be 1")
    raw_packs = raw.get("packs")
    if not isinstance(raw_packs, dict) or not raw_packs:
        raise PackError("invalid registry: packs must be a non-empty object")

    definitions: list[PackDefinition] = []
    for raw_name, raw_pack in raw_packs.items():
        pack_name = require_name(raw_name, "pack name")
        if not isinstance(raw_pack, dict):
            raise PackError(f"invalid pack definition: {pack_name}")
        description = raw_pack.get("description")
        if not isinstance(description, str) or not description.strip():
            raise PackError(f"invalid pack description: {pack_name}")
        raw_skills = raw_pack.get("skills")
        if not isinstance(raw_skills, list) or not raw_skills:
            raise PackError(f"invalid pack skills: {pack_name}")

        skills: list[SkillDefinition] = []
        seen_skills: set[str] = set()
        for raw_skill in raw_skills:
            if not isinstance(raw_skill, dict):
                raise PackError(f"invalid skill definition in pack: {pack_name}")
            skill_name = require_name(raw_skill.get("name"), "skill name")
            brick = require_name(raw_skill.get("brick"), "brick name")
            if skill_name in seen_skills:
                raise PackError(f"duplicate skill in {pack_name}: {skill_name}")
            seen_skills.add(skill_name)
            skills.append(SkillDefinition(skill_name, brick))
        definitions.append(PackDefinition(pack_name, description.strip(), tuple(skills)))
    return tuple(definitions)


def select_packs(
    registry: tuple[PackDefinition, ...],
    names: Sequence[str] | None,
) -> tuple[PackDefinition, ...]:
    if not names:
        return registry
    by_name = {pack.name: pack for pack in registry}
    selected: list[PackDefinition] = []
    seen: set[str] = set()
    for name in names:
        if name not in by_name:
            raise PackError(f"unknown pack: {name}")
        if name not in seen:
            selected.append(by_name[name])
            seen.add(name)
    return tuple(selected)


def validate_sources(source_root: Path, packs: Sequence[PackDefinition]) -> None:
    problems: list[str] = []
    checked: set[str] = set()
    for pack in packs:
        for skill in pack.skills:
            if skill.name in checked:
                continue
            checked.add(skill.name)
            skill_root = source_root / skill.name
            if not skill_root.is_dir():
                problems.append(f"missing source skill: {skill.name}")
            elif not (skill_root / "SKILL.md").is_file():
                problems.append(f"missing source SKILL.md: {skill.name}/SKILL.md")
    if problems:
        raise PackError("\n".join(problems))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source_file:
        for chunk in iter(lambda: source_file.read(1024 * 1024), b""):
            digest.update(chunk)
    return f"sha256:{digest.hexdigest()}"


def hash_tree(root: Path) -> dict[str, str]:
    if not root.is_dir():
        return {}
    files = (path for path in root.rglob("*") if path.is_file())
    return {
        path.relative_to(root).as_posix(): sha256_file(path)
        for path in sorted(files, key=lambda item: item.relative_to(root).as_posix())
    }


def run_git(source_root: Path, *arguments: str) -> subprocess.CompletedProcess[str] | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(source_root), *arguments],
            text=True,
            capture_output=True,
            check=False,
        )
    except OSError:
        return None
    return result if result.returncode == 0 else None


def source_git_state(source_root: Path) -> dict[str, str | bool | None]:
    commit_result = run_git(source_root, "rev-parse", "HEAD")
    status_result = run_git(source_root, "status", "--porcelain")
    return {
        "commit": commit_result.stdout.strip() if commit_result else None,
        "dirty": bool(status_result.stdout.strip()) if status_result else None,
    }


def build_lock(
    staged_pack: Path,
    source_root: Path,
    pack: PackDefinition,
) -> dict[str, Any]:
    return {
        "pack": pack.name,
        "schema_version": 1,
        "skills": [
            {
                "brick": skill.brick,
                "files": hash_tree(staged_pack / skill.name),
                "name": skill.name,
            }
            for skill in pack.skills
        ],
        "source": source_git_state(source_root),
    }


def write_lock(path: Path, lock: dict[str, Any]) -> None:
    path.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def copy_preserved_documentation(existing_pack: Path, staged_pack: Path) -> None:
    if not existing_pack.is_dir():
        return
    for filename in PRESERVED_PACK_FILES:
        source = existing_pack / filename
        if source.is_file():
            shutil.copy2(source, staged_pack / filename)


def replace_pack(staged_pack: Path, pack: Path, temporary_root: Path) -> None:
    previous_pack = temporary_root / "previous"
    if pack.exists():
        pack.rename(previous_pack)
    try:
        staged_pack.rename(pack)
    except OSError:
        if previous_pack.exists() and not pack.exists():
            previous_pack.rename(pack)
        raise


def materialize_pack(
    source_root: Path,
    repo_root: Path,
    definition: PackDefinition,
) -> None:
    pack_path = repo_root / definition.relative_path
    pack_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f".{definition.name}-", dir=pack_path.parent) as temp:
        temporary_root = Path(temp)
        staged_pack = temporary_root / "staged"
        staged_pack.mkdir()
        copy_preserved_documentation(pack_path, staged_pack)
        for skill in definition.skills:
            shutil.copytree(
                source_root / skill.name,
                staged_pack / skill.name,
                ignore=COPY_IGNORE,
            )
        write_lock(
            staged_pack / LOCK_NAME,
            build_lock(staged_pack, source_root, definition),
        )
        replace_pack(staged_pack, pack_path, temporary_root)


def load_lock(lock_path: Path) -> dict[str, Any]:
    if not lock_path.is_file():
        raise PackError(f"missing: {LOCK_NAME}")
    try:
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise PackError(f"invalid {LOCK_NAME}: {error}") from error
    if not isinstance(lock, dict):
        raise PackError(f"invalid {LOCK_NAME}: root must be an object")
    return lock


def compare_file_maps(
    skill_name: str,
    expected: dict[str, str],
    actual: dict[str, str],
) -> list[str]:
    errors: list[str] = []
    expected_paths = set(expected)
    actual_paths = set(actual)
    errors.extend(f"missing: {skill_name}/{path}" for path in sorted(expected_paths - actual_paths))
    errors.extend(f"unexpected: {skill_name}/{path}" for path in sorted(actual_paths - expected_paths))
    errors.extend(
        f"modified: {skill_name}/{path}"
        for path in sorted(expected_paths & actual_paths)
        if expected[path] != actual[path]
    )
    return errors


def check_pack(repo_root: Path, definition: PackDefinition) -> list[str]:
    pack_path = repo_root / definition.relative_path
    lock = load_lock(pack_path / LOCK_NAME)
    errors: list[str] = []
    if lock.get("pack") != definition.name:
        errors.append(f"modified: {LOCK_NAME} pack name")
    if lock.get("schema_version") != 1:
        errors.append(f"modified: {LOCK_NAME} schema version")

    locked_skills = lock.get("skills")
    if not isinstance(locked_skills, list):
        raise PackError(f"invalid {LOCK_NAME}: skills must be an array")
    locked_by_name = {
        entry.get("name"): entry
        for entry in locked_skills
        if isinstance(entry, dict) and isinstance(entry.get("name"), str)
    }
    expected_names = {skill.name for skill in definition.skills}
    locked_names = set(locked_by_name)
    errors.extend(f"missing: {LOCK_NAME} skill {name}" for name in sorted(expected_names - locked_names))
    errors.extend(f"unexpected: {LOCK_NAME} skill {name}" for name in sorted(locked_names - expected_names))

    actual_directories = (
        {path.name for path in pack_path.iterdir() if path.is_dir()}
        if pack_path.is_dir()
        else set()
    )
    errors.extend(
        f"unexpected: skill directory {name}"
        for name in sorted(actual_directories - expected_names)
    )

    bricks_by_name = {skill.name: skill.brick for skill in definition.skills}
    for skill_name in (skill.name for skill in definition.skills):
        entry = locked_by_name.get(skill_name)
        if entry is None:
            continue
        if entry.get("brick") != bricks_by_name[skill_name]:
            errors.append(f"modified: {LOCK_NAME} brick for {skill_name}")
        files = entry.get("files")
        if not isinstance(files, dict) or not all(
            isinstance(path, str) and isinstance(digest, str)
            for path, digest in files.items()
        ):
            errors.append(f"invalid: {LOCK_NAME} files for {skill_name}")
            continue
        errors.extend(compare_file_maps(skill_name, files, hash_tree(pack_path / skill_name)))
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    arguments = parse_arguments(argv)
    try:
        repo_root = arguments.repo_root.expanduser().resolve()
        source_root = arguments.source_root.expanduser().resolve()
        registry = load_registry(repo_root / REGISTRY_RELATIVE)
        selected_packs = select_packs(registry, arguments.packs)
        if arguments.check:
            all_errors: list[str] = []
            for pack in selected_packs:
                errors = check_pack(repo_root, pack)
                if errors:
                    all_errors.extend(f"{pack.name}: {error}" for error in errors)
                else:
                    print(f"pack check passed: {len(pack.skills)} skills ({pack.name})")
            if all_errors:
                print("\n".join(all_errors), file=sys.stderr)
                return 1
            return 0

        validate_sources(source_root, selected_packs)
        for pack in selected_packs:
            materialize_pack(source_root, repo_root, pack)
            print(
                f"materialized {len(pack.skills)} skills into "
                f"{pack.relative_path.as_posix()}"
            )
        return 0
    except (OSError, PackError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
