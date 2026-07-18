from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "materialize_pack.py"
PACK_RELATIVE = Path("packs") / "nextjs-supabase-web-app"
SKILLS = (
    "tdd",
    "vercel-react-best-practices",
    "vercel-composition-patterns",
    "vitest",
    "shadcn",
    "shadcn-ui",
    "supabase",
    "supabase-postgres-best-practices",
)


class MaterializePackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        temporary_root = Path(self.temporary_directory.name)
        self.source = temporary_root / "source"
        self.repo = temporary_root / "repo"
        self.source.mkdir()
        self.repo.mkdir()

        for skill_name in SKILLS:
            skill = self.source / skill_name
            (skill / "references").mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                f"---\nname: {skill_name}\n---\n# {skill_name}\n",
                encoding="utf-8",
            )
            (skill / "references" / "notes.md").write_text(
                f"Reference for {skill_name}\n",
                encoding="utf-8",
            )

    def run_materializer(self, *extra_arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--source-root",
                str(self.source),
                "--repo-root",
                str(self.repo),
                *extra_arguments,
            ],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_materializes_exact_skill_set_and_excludes_local_artifacts(self) -> None:
        (self.source / "tdd" / ".DS_Store").write_text("ignored", encoding="utf-8")
        cache = self.source / "tdd" / "__pycache__"
        cache.mkdir()
        (cache / "helper.pyc").write_bytes(b"ignored")
        extra = self.source / "not-in-the-pack"
        extra.mkdir()
        (extra / "SKILL.md").write_text("# Extra\n", encoding="utf-8")

        result = self.run_materializer()

        self.assertEqual(result.returncode, 0, result.stderr)
        pack = self.repo / PACK_RELATIVE
        self.assertEqual(
            {path.name for path in pack.iterdir() if path.is_dir()},
            set(SKILLS),
        )
        self.assertTrue((pack / "tdd" / "SKILL.md").is_file())
        self.assertTrue((pack / "tdd" / "references" / "notes.md").is_file())
        self.assertFalse((pack / "tdd" / ".DS_Store").exists())
        self.assertFalse((pack / "tdd" / "__pycache__").exists())

        lock = json.loads((pack / "pack.lock.json").read_text(encoding="utf-8"))
        self.assertEqual(lock["pack"], "nextjs-supabase-web-app")
        self.assertEqual([skill["name"] for skill in lock["skills"]], list(SKILLS))

    def test_lock_is_stable_and_check_detects_modified_files(self) -> None:
        first_result = self.run_materializer()
        self.assertEqual(first_result.returncode, 0, first_result.stderr)
        lock_path = self.repo / PACK_RELATIVE / "pack.lock.json"
        first_lock = lock_path.read_bytes()

        second_result = self.run_materializer()
        self.assertEqual(second_result.returncode, 0, second_result.stderr)
        self.assertEqual(lock_path.read_bytes(), first_lock)

        clean_check = self.run_materializer("--check")
        self.assertEqual(clean_check.returncode, 0, clean_check.stderr)
        self.assertIn("pack check passed: 8 skills", clean_check.stdout)

        packed_skill = self.repo / PACK_RELATIVE / "tdd" / "SKILL.md"
        packed_skill.write_text("modified\n", encoding="utf-8")
        dirty_check = self.run_materializer("--check")
        self.assertEqual(dirty_check.returncode, 1)
        self.assertIn("modified: tdd/SKILL.md", dirty_check.stderr)

    def test_rematerialization_preserves_pack_documentation(self) -> None:
        first_result = self.run_materializer()
        self.assertEqual(first_result.returncode, 0, first_result.stderr)
        pack = self.repo / PACK_RELATIVE
        pack_documentation = pack / "PACK.md"
        third_party = pack / "THIRD_PARTY.md"
        pack_documentation.write_text("pack documentation\n", encoding="utf-8")
        third_party.write_text("license notes\n", encoding="utf-8")

        second_result = self.run_materializer()

        self.assertEqual(second_result.returncode, 0, second_result.stderr)
        self.assertTrue(pack_documentation.is_file())
        self.assertTrue(third_party.is_file())
        self.assertEqual(
            pack_documentation.read_text(encoding="utf-8"),
            "pack documentation\n",
        )
        self.assertEqual(third_party.read_text(encoding="utf-8"), "license notes\n")

    def test_check_reports_missing_and_unexpected_files(self) -> None:
        result = self.run_materializer()
        self.assertEqual(result.returncode, 0, result.stderr)
        pack = self.repo / PACK_RELATIVE
        (pack / "tdd" / "SKILL.md").unlink()
        (pack / "tdd" / "unexpected.txt").write_text("extra\n", encoding="utf-8")

        check = self.run_materializer("--check")

        self.assertEqual(check.returncode, 1)
        self.assertIn("missing: tdd/SKILL.md", check.stderr)
        self.assertIn("unexpected: tdd/unexpected.txt", check.stderr)

    def test_missing_source_fails_without_rewriting_an_existing_pack(self) -> None:
        pack = self.repo / PACK_RELATIVE
        pack.mkdir(parents=True)
        marker = pack / "existing.txt"
        marker.write_text("keep me\n", encoding="utf-8")
        missing_skill = self.source / "vitest"
        for path in sorted(missing_skill.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            else:
                path.rmdir()
        missing_skill.rmdir()

        result = self.run_materializer()

        self.assertEqual(result.returncode, 1)
        self.assertIn("missing source skill", result.stderr)
        self.assertEqual(marker.read_text(encoding="utf-8"), "keep me\n")


if __name__ == "__main__":
    unittest.main()
