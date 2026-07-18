# Next.js Supabase Materialized Pack Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build, verify, commit, and locally tag a deterministic materialized release pack containing the eight required skills from the existing Next.js + Supabase stack.

**Architecture:** A Python standard-library materializer copies an allowlisted set of canonical skill directories into `packs/nextjs-supabase-web-app/` and generates a stable file-hash lock. The same command provides a read-only check mode. Git records the generated pack and an immutable local release tag; remote publication remains outside this plan.

**Tech Stack:** Python 3 standard library, `unittest`, Git, Skillshare CLI v0.20.21, Markdown, JSON.

## Global Constraints

- Canonical source is `/Users/raphaelm/.config/skillshare/skills` and must remain read-only.
- Target repository is `/Users/raphaelm/Documents/Coding/skills`.
- Include exactly: `tdd`, `vercel-react-best-practices`, `vercel-composition-patterns`, `vitest`, `shadcn`, `shadcn-ui`, `supabase`, and `supabase-postgres-best-practices`.
- Do not author or rewrite any `SKILL.md` content.
- Exclude `.git`, `.DS_Store`, `__pycache__`, `*.pyc`, and `*.pyo` from snapshots.
- Lock output must be stable and contain no timestamp.
- Initial tag is `nextjs-supabase-web-app-v1.0.0`.
- Do not push commits or tags to `origin` in this plan.

---

### Task 1: Materializer behavior contract

**Files:**
- Create: `tests/test_materialize_pack.py`
- Test: `tests/test_materialize_pack.py`

**Interfaces:**
- Consumes: CLI `python3 scripts/materialize_pack.py --source-root PATH --repo-root PATH [--check]`
- Produces: Behavioral contract for exact skill selection, stable lock generation, exclusions, and drift detection.

- [ ] **Step 1: Write the failing integration tests**

Create a `unittest.TestCase` that builds a temporary source root with all eight required skill directories, writes `SKILL.md` plus nested reference files, runs the CLI, and asserts:

```python
result = subprocess.run(
    [sys.executable, str(SCRIPT), "--source-root", str(source), "--repo-root", str(repo)],
    text=True,
    capture_output=True,
)
self.assertEqual(result.returncode, 0, result.stderr)
self.assertTrue((repo / "packs/nextjs-supabase-web-app/tdd/SKILL.md").is_file())
self.assertFalse((repo / "packs/nextjs-supabase-web-app/tdd/.DS_Store").exists())
```

Add tests that run materialization twice and compare lock bytes, run `--check`, modify a packed file, and assert that a second `--check` fails with `modified` in stderr.

- [ ] **Step 2: Run tests and verify the expected failure**

Run:

```bash
python3 -m unittest -v tests/test_materialize_pack.py
```

Expected: FAIL because `scripts/materialize_pack.py` does not exist.

- [ ] **Step 3: Commit the test contract**

```bash
git add tests/test_materialize_pack.py
git commit -m "test: define materialized pack behavior"
```

### Task 2: Deterministic materializer

**Files:**
- Create: `scripts/materialize_pack.py`
- Test: `tests/test_materialize_pack.py`

**Interfaces:**
- Consumes: `--source-root`, `--repo-root`, and optional `--check` CLI arguments.
- Produces: `main(argv: Sequence[str] | None = None) -> int`, materialized skill directories, and `pack.lock.json`.

- [ ] **Step 1: Implement constants and validation**

Define the exact composition:

```python
PACK_NAME = "nextjs-supabase-web-app"
PACK_RELATIVE = Path("packs") / PACK_NAME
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
```

Validate every source directory and `SKILL.md` before changing the pack.

- [ ] **Step 2: Implement filtered copying**

Use `shutil.copytree()` with a filter that excludes `.git`, `.DS_Store`, `__pycache__`, `*.pyc`, and `*.pyo`. Copy into a temporary sibling directory first, then replace only the managed pack directory after all eight skills succeed.

- [ ] **Step 3: Implement stable hashing and lock generation**

Hash files in sorted relative-path order with SHA-256. Write JSON using:

```python
json.dumps(lock, indent=2, sort_keys=True) + "\n"
```

Resolve the source commit with `git -C SOURCE rev-parse HEAD` and dirty state with `git -C SOURCE status --porcelain`.

- [ ] **Step 4: Implement check mode**

Load `pack.lock.json`, compare the expected and actual per-skill file maps, print `missing`, `unexpected`, and `modified` paths to stderr, and return `1` on any mismatch.

- [ ] **Step 5: Run the tests**

```bash
python3 -m unittest -v tests/test_materialize_pack.py
```

Expected: all tests PASS.

- [ ] **Step 6: Commit the materializer**

```bash
git add scripts/materialize_pack.py tests/test_materialize_pack.py
git commit -m "feat: add deterministic skill pack materializer"
```

### Task 3: Pack documentation and provenance

**Files:**
- Create: `README.md`
- Create: `.gitignore`
- Create: `packs/nextjs-supabase-web-app/PACK.md`
- Create: `packs/nextjs-supabase-web-app/THIRD_PARTY.md`

**Interfaces:**
- Consumes: Pack name, eight-skill composition, remote `raphaelmans/skills`, and release tag `nextjs-supabase-web-app-v1.0.0`.
- Produces: Maintainer materialization instructions, consumer installation instructions, upgrade workflow, and redistribution notes.

- [ ] **Step 1: Document repository purpose and materialization**

Document these exact maintainer commands:

```bash
python3 scripts/materialize_pack.py
python3 scripts/materialize_pack.py --check
python3 -m unittest -v tests/test_materialize_pack.py
```

- [ ] **Step 2: Document deterministic consumer installation**

Include:

```bash
skillshare install \
  github.com/raphaelmans/skills/packs/nextjs-supabase-web-app \
  --track \
  --branch nextjs-supabase-web-app-v1.0.0 \
  --name nextjs-supabase-web-app \
  -p
skillshare sync
```

- [ ] **Step 3: Document provenance and license status**

List all eight skills, their brick, available author/version/license frontmatter, and identify missing license metadata as requiring review before public publication.

- [ ] **Step 4: Add repository ignores**

Create `.gitignore` containing only generated local artifacts:

```gitignore
.DS_Store
__pycache__/
*.pyc
*.pyo
```

### Task 4: Materialize and validate the real pack

**Files:**
- Create: `packs/nextjs-supabase-web-app/pack.lock.json`
- Create: eight copied skill directories under `packs/nextjs-supabase-web-app/`

**Interfaces:**
- Consumes: `scripts/materialize_pack.py` and `/Users/raphaelm/.config/skillshare/skills`.
- Produces: Self-contained pack whose content matches `pack.lock.json`.

- [ ] **Step 1: Materialize from the synchronized source**

```bash
python3 scripts/materialize_pack.py
```

Expected: `materialized 8 skills into packs/nextjs-supabase-web-app`.

- [ ] **Step 2: Verify the generated lock**

```bash
python3 scripts/materialize_pack.py --check
```

Expected: `pack check passed: 8 skills`.

- [ ] **Step 3: Run unit tests**

```bash
python3 -m unittest -v tests/test_materialize_pack.py
```

Expected: all tests PASS.

- [ ] **Step 4: Audit the materialized pack**

```bash
skillshare audit ./packs/nextjs-supabase-web-app --profile strict --no-tui --yes
```

Expected: command completes; any HIGH or CRITICAL findings are reviewed before tagging.

- [ ] **Step 5: Verify Skillshare discovery**

```bash
skillshare install ./packs/nextjs-supabase-web-app --all --dry-run
```

Expected: exactly eight skills are discovered.

### Task 5: Commit and locally tag release

**Files:**
- Track: all repository documentation, scripts, tests, lock data, and pack content.

**Interfaces:**
- Consumes: Passing tests, passing pack check, reviewed audit, and eight-skill discovery.
- Produces: Git commit and local annotated tag `nextjs-supabase-web-app-v1.0.0`.

- [ ] **Step 1: Inspect final changes**

```bash
git status --short
git diff --stat
```

Expected: only the planned repository files are present.

- [ ] **Step 2: Commit the release pack**

```bash
git add .gitignore README.md scripts tests packs docs/superpowers/plans
git commit -m "feat: materialize Next.js Supabase skill pack"
```

- [ ] **Step 3: Create the local release tag**

```bash
git tag -a nextjs-supabase-web-app-v1.0.0 -m "Next.js Supabase web app skill pack v1.0.0"
```

- [ ] **Step 4: Verify commit and tag without pushing**

```bash
git status --short --branch
git show-ref --tags nextjs-supabase-web-app-v1.0.0
```

Expected: clean `main` branch and one local tag reference. Do not run `git push`.
