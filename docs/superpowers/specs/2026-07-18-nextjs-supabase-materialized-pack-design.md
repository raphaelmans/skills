# Next.js Supabase Materialized Pack Design

## Goal

Create a deterministic, self-contained release pack at `packs/nextjs-supabase-web-app/` by snapshotting the eight required canonical skills referenced by the existing Next.js + Supabase stack manifest.

## Source and Target

- Canonical source: `/Users/raphaelm/.config/skillshare/skills`
- Target repository: `/Users/raphaelm/Documents/Coding/skills`
- Existing remote: `git@github.com:raphaelmans/skills.git`
- Initial release tag: `nextjs-supabase-web-app-v1.0.0`
- Consumer source: `github.com/raphaelmans/skills/packs/nextjs-supabase-web-app`

The source library is currently at Git commit `8828e03cd6eb68a49be975601a73271a3c82fa75` with uncommitted working-tree changes. The release pack will snapshot the exact synchronized working-tree files and record both the commit and dirty state in its lock file.

## Pack Composition

The pack contains unchanged copies of these canonical skills:

1. `tdd`
2. `vercel-react-best-practices`
3. `vercel-composition-patterns`
4. `vitest`
5. `shadcn`
6. `shadcn-ui`
7. `supabase`
8. `supabase-postgres-best-practices`

Optional design, marketing, SEO, payments, AI, and state-machine bricks are excluded from the initial release.

## Repository Structure

```text
skills/
├── README.md
├── .gitignore
├── docs/superpowers/
│   ├── specs/
│   └── plans/
├── scripts/
│   └── materialize_pack.py
├── tests/
│   └── test_materialize_pack.py
└── packs/
    └── nextjs-supabase-web-app/
        ├── PACK.md
        ├── pack.lock.json
        ├── THIRD_PARTY.md
        ├── tdd/
        ├── vercel-react-best-practices/
        ├── vercel-composition-patterns/
        ├── vitest/
        ├── shadcn/
        ├── shadcn-ui/
        ├── supabase/
        └── supabase-postgres-best-practices/
```

## Materialization

`scripts/materialize_pack.py` is the single materialization entry point. It:

1. Uses `/Users/raphaelm/.config/skillshare/skills` by default, with `--source-root` available for tests and future machines.
2. Requires every selected source directory and its `SKILL.md`.
3. Replaces only the eight managed skill directories inside the pack.
4. Copies regular files while excluding `.git`, `.DS_Store`, `__pycache__`, and compiled Python files.
5. Computes a SHA-256 digest for every copied file.
6. Writes stable, sorted `pack.lock.json` without timestamps.
7. Records the source Git commit and whether the source working tree was dirty.
8. Provides `--check` to verify the materialized pack against the committed lock without changing files.

The script never edits the canonical source library.

## Lock Format

`pack.lock.json` contains:

- `schema_version`
- `pack`
- `source.commit`
- `source.dirty`
- `skills[].name`
- `skills[].brick`
- `skills[].files`, mapping relative paths to SHA-256 digests

The Git tag freezes the complete pack. The lock file detects accidental changes inside that tagged snapshot and documents exact copied bytes.

## Installation

Consumers install the tagged pack with sparse tracked checkout:

```bash
skillshare install \
  github.com/raphaelmans/skills/packs/nextjs-supabase-web-app \
  --track \
  --branch nextjs-supabase-web-app-v1.0.0 \
  --name nextjs-supabase-web-app \
  -p

skillshare sync
```

The release tag is immutable. Consumers upgrade by explicitly replacing the old tagged installation with a newer tag rather than running `skillshare update` against a detached tag checkout.

## Validation

Automated validation must prove:

- Materialization copies all eight skills and their nested files.
- Excluded artifacts are not copied.
- The lock is stable across repeated materialization.
- `--check` passes immediately after materialization.
- `--check` fails after a packed file changes.
- `skillshare audit packs/nextjs-supabase-web-app --profile strict --no-tui --yes` completes and reports findings for review.
- `skillshare install packs/nextjs-supabase-web-app --all --dry-run` discovers exactly eight skills.

## Licensing and Publication

`THIRD_PARTY.md` records the available author, source, version, and license metadata for every included skill. Missing license metadata is called out explicitly. The local commit and tag may be created, but the remote must not be pushed until the user reviews the licensing notes and explicitly authorizes publication.

## Error Handling

- Missing source skill or `SKILL.md`: abort before replacing pack contents.
- Copy failure: return non-zero and do not rewrite the lock.
- Lock mismatch in `--check`: list each missing, unexpected, or modified file and return non-zero.
- Dirty canonical source: allowed, but recorded as `source.dirty: true`.

## Non-Goals

- No new skill content is authored.
- No optional bricks are included.
- No transitive `BRICK.md` resolver is added to Skillshare.
- No changes are made to `/Users/raphaelm/Documents/Coding/skillshare`.
- No GitHub push occurs without separate publication approval.
