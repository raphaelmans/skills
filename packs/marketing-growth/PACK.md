# Marketing Growth Pack

This materialized pack contains the Marketing Growth brick from the canonical
Next.js + Supabase web app stack. It is an optional, independently versioned add-on
for projects that need SEO, analytics, conversion optimization, and reusable
product-marketing context.

## Composition

| Skill | Purpose |
| --- | --- |
| `schema-markup` | Structured data and rich-result implementation |
| `site-architecture` | Page hierarchy, navigation, URLs, and internal linking |
| `page-cro` | Conversion analysis for marketing and product pages |
| `analytics-tracking` | Analytics implementation and measurement planning |
| `product-marketing-context` | Shared positioning and messaging context |

Programmatic SEO, signup/activation, payments, AI, and design skills are separate
bricks and are intentionally excluded.

## Verification

The materializer copies every nested file in the five canonical skill directories
without rewriting `SKILL.md`. `pack.lock.json` records a SHA-256 digest for every
copied file. Verify this pack after checkout with:

```bash
python3 scripts/materialize_pack.py --check --pack marketing-growth
```

## Release coordinate

```text
Repository: github.com/raphaelmans/skills
Subfolder:  packs/marketing-growth
Tag:        marketing-growth-v1.0.0
```

The subfolder selects this pack and the immutable tag pins the repository commit.
The existing `nextjs-supabase-web-app-v1.0.0` tag remains a separate release and is
not moved by this pack.

## Strict audit review

Skillshare's strict audit allows this pack with aggregate risk LOW (`22/100`), no
HIGH or CRITICAL findings, seven LOW structure findings, and one INFO command-tier
finding.

Six LOW findings are links in `analytics-tracking/SKILL.md` to a shared tools
registry and integration documents that are not part of this five-skill brick. The
seventh is an example site-relative `/features/analytics` link in
`site-architecture/SKILL.md`. The INFO finding records one interpreter command.
These are provenance/portability notes rather than prompt-injection findings; copied
skill bytes remain unchanged.
