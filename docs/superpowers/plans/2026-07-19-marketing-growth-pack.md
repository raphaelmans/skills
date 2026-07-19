# Marketing Growth Pack Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add, verify, tag, and publish a five-skill Marketing Growth pack while generalizing the existing deterministic materializer for multiple registered packs.

**Architecture:** `packs/registry.json` becomes the composition source for both packs. The Python standard-library CLI loads validated immutable pack definitions and applies the existing staged copy, stable lock, and drift-check behavior to selected packs or every registered pack.

**Tech Stack:** Python 3.11 standard library, `unittest`, JSON, Git, Skillshare CLI v0.20.21.

## Global Constraints

- Canonical source is `/Users/raphaelm/.config/skillshare/skills` and remains read-only.
- Existing tag `nextjs-supabase-web-app-v1.0.0` must not move or change.
- New pack name and tag are `marketing-growth` and `marketing-growth-v1.0.0`.
- Include exactly `schema-markup`, `site-architecture`, `page-cro`, `analytics-tracking`, and `product-marketing-context`.
- Do not rewrite copied skill content.
- Validate every selected pack and source before modifying any pack.
- Preserve stable locks with no timestamps.
- Push `main` and only the new Marketing Growth tag after local verification.

---

### Task 1: Define multi-pack behavior

**Files:**
- Modify: `tests/test_materialize_pack.py`
- Create: `packs/registry.json`

**Interfaces:**
- Consumes: `python3 scripts/materialize_pack.py [--pack NAME] [--check]`.
- Produces: Tests for targeted/all-pack operation, five-skill composition, unknown-pack failure, and preflight validation.

- [ ] **Step 1: Add the registry with both exact compositions**

Use schema version `1`; each pack object contains `description` and ordered
`skills`, where each skill has `name` and `brick`. Preserve the existing eight-skill
order and use `marketing-growth` as the brick for all five new entries.

- [ ] **Step 2: Write failing targeted and all-pack tests**

Extend the fixture to create all thirteen source skills. Add a CLI helper that can
pass `--pack`. Assert targeted materialization creates only the selected pack and
default materialization creates both with lock counts `8` and `5`.

```python
result = self.run_materializer("--pack", "marketing-growth")
self.assertEqual(result.returncode, 0, result.stderr)
self.assertEqual(
    {path.name for path in (self.repo / "packs/marketing-growth").iterdir() if path.is_dir()},
    set(MARKETING_GROWTH_SKILLS),
)
self.assertFalse((self.repo / "packs/nextjs-supabase-web-app").exists())
```

- [ ] **Step 3: Add failure-contract tests**

Assert `--pack missing-pack` returns `1` with `unknown pack: missing-pack`. Remove a
Marketing Growth source, run default materialization against an existing Next.js
marker, and assert no selected pack is rewritten.

- [ ] **Step 4: Run the tests and observe the expected failures**

```bash
python3 -m unittest -v tests/test_materialize_pack.py
```

Expected: new tests fail because `--pack` and registry-backed composition do not
exist.

- [ ] **Step 5: Commit the behavior contract**

```bash
git add packs/registry.json tests/test_materialize_pack.py
git commit -m "test: define multi-pack materialization"
```

### Task 2: Generalize the deterministic materializer

**Files:**
- Modify: `scripts/materialize_pack.py`
- Test: `tests/test_materialize_pack.py`

**Interfaces:**
- Produces: `PackDefinition`, `SkillDefinition`, `load_registry(path)`,
  `select_packs(registry, names)`, and generic materialize/check functions.

- [ ] **Step 1: Add validated definition types and registry loading**

Use frozen dataclasses:

```python
@dataclass(frozen=True)
class SkillDefinition:
    name: str
    brick: str

@dataclass(frozen=True)
class PackDefinition:
    name: str
    description: str
    skills: tuple[SkillDefinition, ...]
```

Reject unsupported schema versions, invalid/duplicate names, empty compositions,
missing strings, and duplicate skills with `PackError`.

- [ ] **Step 2: Add repeatable pack selection**

Add `--pack` with `action="append"`. No selections returns every registry pack in
JSON order. Explicit names return only those definitions and reject unknown names
before source or destination work.

- [ ] **Step 3: Parameterize materialization and checking**

Pass `PackDefinition` into validation, lock building, documentation preservation,
copying, and drift comparison. Preflight every selected source before creating pack
parents. Print one success line per selected pack.

- [ ] **Step 4: Run all tests and compile the CLI**

```bash
python3 -m unittest -v tests/test_materialize_pack.py
python3 -m py_compile scripts/materialize_pack.py
```

Expected: all tests pass and compilation exits `0`.

- [ ] **Step 5: Commit the registry-driven implementation**

```bash
git add scripts/materialize_pack.py tests/test_materialize_pack.py packs/registry.json
git commit -m "feat: support registered materialized packs"
```

### Task 3: Materialize and document Marketing Growth

**Files:**
- Modify: `README.md`
- Create: `packs/marketing-growth/PACK.md`
- Create: `packs/marketing-growth/THIRD_PARTY.md`
- Generate: `packs/marketing-growth/pack.lock.json`
- Generate: five copied skill directories under `packs/marketing-growth/`

**Interfaces:**
- Consumes: `--pack marketing-growth` and the five canonical source directories.
- Produces: a self-contained five-skill release pack and two-pack consumer playbook.

- [ ] **Step 1: Create pack documentation**

Document the exact five skills, the `marketing-growth-v1.0.0` coordinate, lock/check
commands, and reviewed audit findings. Record versions `1.0.0`, `1.1.0`, `1.0.0`,
`1.0.0`, and `1.0.0` respectively; mark author and license as undeclared for all.

- [ ] **Step 2: Update the root playbook**

Add targeted materialize/check examples and a second tracked install:

```bash
skillshare install \
  github.com/raphaelmans/skills/packs/marketing-growth \
  --track \
  --branch marketing-growth-v1.0.0 \
  --name marketing-growth \
  --force \
  -p
skillshare sync -p
```

- [ ] **Step 3: Materialize and verify both locks**

```bash
python3 scripts/materialize_pack.py --pack marketing-growth
python3 scripts/materialize_pack.py --check
python3 -m unittest -v tests/test_materialize_pack.py
```

Expected: Marketing Growth reports five skills; both registered pack checks pass.

- [ ] **Step 4: Run and review strict audit**

```bash
skillshare audit ./packs/marketing-growth --profile strict --no-tui --yes
```

Document all HIGH or CRITICAL findings before release without changing copied skill
bytes.

- [ ] **Step 5: Validate two tracked subfolders locally**

In a disposable project, install both `file://` repository subfolders from the
feature branch using distinct tracked names and `--skip-audit`. Confirm Skillshare
reports eight and five skills respectively and both tracked directories coexist.

- [ ] **Step 6: Commit the release candidate**

```bash
git add README.md packs/marketing-growth docs/superpowers
git commit -m "feat: materialize Marketing Growth skill pack"
```

### Task 4: Tag, integrate, push, and verify

**Files:**
- Track: all committed repository changes.

**Interfaces:**
- Produces: updated remote `main` and remote annotated tag `marketing-growth-v1.0.0`.

- [ ] **Step 1: Run fresh release verification**

```bash
python3 -m unittest -v tests/test_materialize_pack.py
python3 scripts/materialize_pack.py --check
git status --short --branch
```

Expected: all tests pass, both pack checks pass, and the worktree is clean.

- [ ] **Step 2: Create the annotated tag**

```bash
git tag -a marketing-growth-v1.0.0 -m "Marketing Growth skill pack v1.0.0"
```

- [ ] **Step 3: Fast-forward local main and reverify**

Fast-forward `main` to the feature branch, rerun tests/checks from the repository
root, then remove the temporary worktree and merged branch.

- [ ] **Step 4: Push main and the new tag**

```bash
git push origin main marketing-growth-v1.0.0
```

- [ ] **Step 5: Verify remote refs and GitHub installation**

Confirm `git ls-remote` shows remote `main`, the new annotated tag, and its peeled
commit. In a disposable project, install the GitHub Marketing Growth subfolder at
the new tag with `--track --force -p` and confirm exactly five skills are found.
