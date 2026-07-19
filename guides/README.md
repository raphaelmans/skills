# Maintainer Guides

Use these guides to maintain the domain packs published from this repository.
They document the complete path from a canonical Skillshare skill to a pinned pack
installed in a consuming project.

## Choose a workflow

| You want to | Guide |
|---|---|
| Publish a new domain with its first set of skills | [Add a new domain pack](./adding-a-domain.md) |
| Extend an existing domain with another skill | [Add a skill to an existing domain](./adding-a-skill.md) |
| Refresh a skill already published in one or more domains | [Update a published skill](./updating-a-skill.md) |

## Operating model

```mermaid
flowchart LR
    SOURCE["Canonical Skillshare source<br/>~/.config/skillshare/skills"]
    PACK["Materialized domain pack<br/>packs/domain-name"]
    TAG["Immutable release tag<br/>domain-name-v1.0.0"]
    PROJECT["Project Skillshare source<br/>.skillshare/skills/_domain-name"]
    TARGETS["AI tool targets<br/>Claude · Codex · Cursor"]

    SOURCE -->|"materialize allowlist"| PACK
    PACK -->|"commit and tag"| TAG
    TAG -->|"skillshare install -p"| PROJECT
    PROJECT -->|"skillshare sync -p"| TARGETS
```

The maintainer side has one editable source and one generated release artifact:

1. Install, author, or update a skill under
   `~/.config/skillshare/skills/<skill-name>`.
2. Declare each domain's exact skill allowlist in
   [`packs/registry.json`](../packs/registry.json).
3. Run [`scripts/materialize_pack.py`](../scripts/materialize_pack.py) to replace
   the generated skill copies and write their content hashes.
4. Verify, audit, commit, and create a new immutable domain-specific tag.
5. Consumers install the domain subdirectory at that tag and run project sync.

## Source versus release artifact

| Layer | Location | How it changes |
|---|---|---|
| Canonical source | `~/.config/skillshare/skills/<skill-name>` | `skillshare install`, `skillshare update`, `skillshare new`, or direct authoring |
| Pack definition | `packs/registry.json` | Maintainer edits the domain's explicit allowlist |
| Release artifact | `packs/<domain-name>/<skill-name>` | Materializer replaces it from canonical source |
| Consumer checkout | `.skillshare/skills/_<domain-name>` | Consumer installs or reinstalls a pinned tag |

Never edit `packs/<domain-name>/<skill-name>` as the canonical source. Direct
changes there are overwritten the next time that domain is materialized. Make the
change in the canonical Skillshare directory, then rematerialize the pack.

## Repository layout

```text
skills/
├── guides/                         # Maintainer workflows
├── packs/
│   ├── registry.json               # Domain definitions and skill allowlists
│   └── <domain-name>/              # Self-contained generated release pack
├── scripts/
│   └── materialize_pack.py         # Copy, lock, and verification CLI
└── tests/
    └── test_materialize_pack.py    # Materializer regression tests
```

## Pack contract

Every published domain follows this layout:

```text
packs/<domain-name>/
├── PACK.md                         # Purpose, composition, release coordinate
├── THIRD_PARTY.md                  # Source, authorship, version, and license
├── pack.lock.json                  # SHA-256 hashes and canonical source state
├── <skill-one>/
│   └── SKILL.md
└── <skill-two>/
    └── SKILL.md
```

The materializer copies only skills listed for that domain in the registry. It
preserves `PACK.md` and `THIRD_PARTY.md`, replaces the generated skill folders,
and creates a stable `pack.lock.json` without timestamps.

## Naming and release rules

- Domain and skill names use lowercase kebab-case, such as `marketing-growth`.
- Release versions use semantic versioning, such as `1.0.0` or `1.1.0`.
- Tags use `<domain-name>-v<version>`, such as `marketing-growth-v1.0.0`.
- Never move, overwrite, or reuse a published tag.
- A tag identifies a repository commit, but its domain prefix declares which
  pack's release intent it represents.
- Consumers pin both the domain subdirectory and its immutable tag. They do not
  install a released pack from mutable `main`.

## Common preflight

Before changing a domain, inspect both repositories:

```bash
cd /Users/raphaelm/Documents/Coding/skills
git status --short --branch

skillshare status -g --json
git -C ~/.config/skillshare/skills status --short --branch
```

Preserve unrelated work in either repository. Prefer a clean canonical source
before materialization so `pack.lock.json` records `"dirty": false`. If the
canonical source is intentionally dirty, review and record exactly which working
tree bytes are being released.

## Shared release checks

All three workflows eventually run the same checks for each affected domain:

```bash
python3 scripts/materialize_pack.py --check --pack "domain-name"
python3 -m unittest -v tests/test_materialize_pack.py
skillshare audit ./packs/domain-name --profile strict --no-tui --yes
git diff -- packs/registry.json packs/domain-name
```

Do not tag or push until the lock check and test suite pass, audit findings have
been reviewed, provenance is current, and the diff contains only intended files.

