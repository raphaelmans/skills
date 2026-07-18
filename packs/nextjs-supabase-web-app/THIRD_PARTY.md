# Third-party provenance and license review

The table records metadata declared by the materialized source at release time. A
missing declaration is not a statement that a skill is unlicensed; it means this
repository does not yet have enough metadata to make a redistribution claim.

| Skill | Brick | Declared author | Declared version | Declared license | Available source note |
| --- | --- | --- | --- | --- | --- |
| `tdd` | `generic-code` | Not declared | Not declared | **Not declared—review required** | Canonical local Skillshare source |
| `vercel-react-best-practices` | `next-react` | Vercel | 1.0.0 | MIT | Canonical local Skillshare source |
| `vercel-composition-patterns` | `next-react` | Vercel | 1.0.0 | MIT | Canonical local Skillshare source |
| `vitest` | `next-react` | Anthony Fu | 2026.1.28 | **Not declared—review required** | Generated from `vitest-dev/vitest`; scripts attributed to `antfu/skills` |
| `shadcn` | `next-react` | Not declared | Not declared | **Not declared—review required** | Canonical local Skillshare source |
| `shadcn-ui` | `next-react` | Not declared | Not declared | MIT | Canonical local Skillshare source |
| `supabase` | `supabase` | Supabase | 0.1.2 | **Not declared—review required** | `supabase/agent-skills`, subfolder `skills/supabase`, source revision `1ad9aae` |
| `supabase-postgres-best-practices` | `supabase` | Supabase | 1.1.0 | MIT | Canonical local Skillshare source |

## Publication gate

Before making this release public, a maintainer must trace the upstream source and
redistribution terms for `tdd`, `vitest`, `shadcn`, and `supabase`, then add any
required license or attribution files. Do not infer a license from authorship,
repository visibility, or adjacent skills.

The exact bytes included in the pack are enumerated in `pack.lock.json`. The lock
also records the commit and dirty state of the canonical skill library used for the
snapshot; a dirty source requires reviewing the copied diff before publication.
