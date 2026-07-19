# Marketing Growth Materialized Pack Design

## Goal

Add a second independently installable Skillshare pack to the existing monorepo so
a sample project can install and sync two tracked pack subfolders. The new pack is
the exact Marketing Growth brick from the canonical Next.js + Supabase stack.

## Composition

The pack name is `marketing-growth` and contains unchanged snapshots of exactly:

| Skill | Brick |
| --- | --- |
| `schema-markup` | `marketing-growth` |
| `site-architecture` | `marketing-growth` |
| `page-cro` | `marketing-growth` |
| `analytics-tracking` | `marketing-growth` |
| `product-marketing-context` | `marketing-growth` |

It excludes the separate Programmatic SEO, signup/activation, payments, AI, and
design bricks. None of its skill names overlap the existing
`nextjs-supabase-web-app` pack.

## Architecture

Pack composition moves out of Python constants into `packs/registry.json`. The
registry declares both existing and new packs, their descriptions, ordered skills,
and brick labels. `scripts/materialize_pack.py` loads and validates this registry,
then uses the same copy, hash, atomic replacement, and check implementation for any
selected pack.

The CLI accepts repeatable `--pack NAME`. Omitting `--pack` operates on every
registered pack; `--pack marketing-growth` refreshes or checks only the new pack.
All selected definitions and source `SKILL.md` files are validated before any pack
is rewritten. An unknown name or malformed registry fails without mutation.

The existing `nextjs-supabase-web-app-v1.0.0` tag remains immutable. The new commit
is tagged `marketing-growth-v1.0.0`; consumers select the new pack with both its
subfolder and tag.

## Materialized Output

```text
packs/marketing-growth/
  PACK.md
  THIRD_PARTY.md
  pack.lock.json
  analytics-tracking/
  page-cro/
  product-marketing-context/
  schema-markup/
  site-architecture/
```

Every nested canonical file is copied unchanged except `.git`, `.DS_Store`,
`__pycache__`, `*.pyc`, and `*.pyo`. `PACK.md` and `THIRD_PARTY.md` remain
maintainer-owned and survive refreshes. The stable lock contains no timestamp and
records ordered skill entries, per-file SHA-256 digests, and canonical source Git
commit/dirty state.

## Documentation and Licensing

The root README documents targeted and all-pack maintenance commands plus two
tracked installs in one project. The new `PACK.md` records composition, release
coordinate, and audit review. `THIRD_PARTY.md` records declared version metadata
and flags missing authorship/license declarations rather than inferring terms.

All five selected skills declare versions but no author or license in their copied
frontmatter. Public redistribution therefore remains an explicit maintainer review
item, even though the requested Git push publishes the materialized pack.

## Testing and Verification

Integration tests cover registry loading, targeted materialization, all-pack
materialization, stable locks, artifact exclusion, documentation preservation,
unknown-pack errors, source validation before mutation, and drift reporting.

Release verification requires:

1. All unit tests pass.
2. Both locks pass read-only check mode.
3. Strict audit findings for `marketing-growth` are reviewed and documented.
4. A disposable project installs both tracked local Git subfolders and Skillshare
   reports eight skills in the application pack and five in Marketing Growth.
5. After push, GitHub exposes `main` and `marketing-growth-v1.0.0`, and a remote
   tracked install discovers the five Marketing Growth skills.

## Publication

Commit the registry refactor, tests, documentation, and materialized pack to
`main`. Create the annotated tag `marketing-growth-v1.0.0`, push `main` and only
that new tag, and verify remote refs. Do not move or recreate
`nextjs-supabase-web-app-v1.0.0`.
