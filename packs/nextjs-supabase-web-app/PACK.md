# Next.js + Supabase Web App Pack

This is the materialized release pack for a production Next.js + Supabase web app.
Its composition comes from the required bricks in the canonical
`NEXTJS_SUPABASE_WEB_APP_STACK.md` stack definition. Optional design, marketing,
browser automation, and deployment skills are intentionally outside this pack.

## Composition

| Brick | Skill | Purpose |
| --- | --- | --- |
| `generic-code` | `tdd` | Test-first feature and bug-fix workflow |
| `next-react` | `vercel-react-best-practices` | React and Next.js performance practices |
| `next-react` | `vercel-composition-patterns` | Maintainable React composition patterns |
| `next-react` | `vitest` | Unit and integration testing with Vitest |
| `next-react` | `shadcn` | shadcn project and component operations |
| `next-react` | `shadcn-ui` | shadcn/ui component implementation patterns |
| `supabase` | `supabase` | Supabase product and integration guidance |
| `supabase` | `supabase-postgres-best-practices` | Supabase/Postgres schema and performance practices |

The materializer copies all files nested within these eight canonical skill
directories without changing `SKILL.md`. `pack.lock.json` records a SHA-256 digest
for every copied file. Run this read-only verification after checkout:

```bash
python3 scripts/materialize_pack.py --check
```

## Release coordinate

```text
Repository: github.com/raphaelmans/skills
Subfolder:  packs/nextjs-supabase-web-app
Tag:        nextjs-supabase-web-app-v1.0.0
```

All three parts are required to identify this release. The subfolder selects the
pack; the immutable tag pins the repository commit; the lock verifies the copied
payload.

## Strict audit review

Skillshare's strict static audit reports three CRITICAL prompt-override findings in
the copied Vitest references:

- `vitest/references/advanced-projects.md` lines 81 and 89: the `root` property in
  two fenced TypeScript project-configuration examples.
- `vitest/references/features-context.md` line 219: the `admin` fixture property in
  a fenced TypeScript test example.

These are reviewed false positives in inert documentation examples, not agent
instructions. The audit also reports expected external documentation links and
interpreter/network command-density warnings. This review does not suppress or
weaken the strict audit; maintainers should rerun it and reassess new findings for
every release.
