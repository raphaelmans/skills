#!/usr/bin/env python3
"""Materialize and verify the deterministic Next.js + Supabase skill pack."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Any


PACK_NAME = "nextjs-supabase-web-app"
PACK_RELATIVE = Path("packs") / PACK_NAME
LOCK_NAME = "pack.lock.json"
SKILLS = (
    ("tdd", "generic-code"),
    ("vercel-react-best-practices", "next-react"),
    ("vercel-composition-patterns", "next-react"),
    ("vitest", "next-react"),
    ("shadcn", "next-react"),
    ("shadcn-ui", "next-react"),
    ("supabase", "supabase"),
    ("supabase-postgres-best-practices", "supabase"),
)
SKILL_NAMES = tuple(name for name, _brick in SKILLS)
PRESERVED_PACK_FILES = ("PACK.md", "THIRD_PARTY.md")
COPY_IGNORE = shutil.ignore_patterns(
    ".git",
    ".DS_Store",
    "__pycache__",
    "*.pyc",
    "*.pyo",
)


class PackError(Exception):
    """An expected materialization or verification failure."""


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
        "--check",
        action="store_true",
        help="verify the existing pack against its lock without writing files",
    )
    return parser.parse_args(argv)


def validate_sources(source_root: Path) -> None:
    problems: list[str] = []
    for skill_name in SKILL_NAMES:
        skill_root = source_root / skill_name
        if not skill_root.is_dir():
            problems.append(f"missing source skill: {skill_name}")
        elif not (skill_root / "SKILL.md").is_file():
            problems.append(f"missing source SKILL.md: {skill_name}/SKILL.md")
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


def build_lock(staged_pack: Path, source_root: Path) -> dict[str, Any]:
    return {
        "pack": PACK_NAME,
        "schema_version": 1,
        "skills": [
            {
                "brick": brick,
                "files": hash_tree(staged_pack / skill_name),
                "name": skill_name,
            }
            for skill_name, brick in SKILLS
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


def materialize(source_root: Path, repo_root: Path) -> None:
    source_root = source_root.expanduser().resolve()
    repo_root = repo_root.expanduser().resolve()
    validate_sources(source_root)

    pack = repo_root / PACK_RELATIVE
    pack.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f".{PACK_NAME}-", dir=pack.parent) as temp:
        temporary_root = Path(temp)
        staged_pack = temporary_root / "staged"
        staged_pack.mkdir()
        copy_preserved_documentation(pack, staged_pack)
        for skill_name in SKILL_NAMES:
            shutil.copytree(
                source_root / skill_name,
                staged_pack / skill_name,
                ignore=COPY_IGNORE,
            )
        write_lock(staged_pack / LOCK_NAME, build_lock(staged_pack, source_root))
        replace_pack(staged_pack, pack, temporary_root)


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


def check_pack(repo_root: Path) -> list[str]:
    pack = repo_root.expanduser().resolve() / PACK_RELATIVE
    lock = load_lock(pack / LOCK_NAME)
    errors: list[str] = []
    if lock.get("pack") != PACK_NAME:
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
    expected_names = set(SKILL_NAMES)
    locked_names = set(locked_by_name)
    errors.extend(f"missing: {LOCK_NAME} skill {name}" for name in sorted(expected_names - locked_names))
    errors.extend(f"unexpected: {LOCK_NAME} skill {name}" for name in sorted(locked_names - expected_names))

    actual_directories = {path.name for path in pack.iterdir() if path.is_dir()} if pack.is_dir() else set()
    errors.extend(
        f"unexpected: skill directory {name}"
        for name in sorted(actual_directories - expected_names)
    )

    bricks_by_name = dict(SKILLS)
    for skill_name in SKILL_NAMES:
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
        errors.extend(compare_file_maps(skill_name, files, hash_tree(pack / skill_name)))
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    arguments = parse_arguments(argv)
    try:
        if arguments.check:
            errors = check_pack(arguments.repo_root)
            if errors:
                print("\n".join(errors), file=sys.stderr)
                return 1
            print(f"pack check passed: {len(SKILLS)} skills")
            return 0
        materialize(arguments.source_root, arguments.repo_root)
        print(f"materialized {len(SKILLS)} skills into {PACK_RELATIVE.as_posix()}")
        return 0
    except (OSError, PackError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
