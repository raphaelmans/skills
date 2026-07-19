# Skill Pack Monorepo

This repository publishes curated, materialized Skillshare packs. Each pack is a
self-contained subfolder containing unchanged copies of canonical skills, a content
lock, provenance notes, and a pack-specific release tag.

Skillshare supports Git repository subdirectories, including tracked sparse clones.
That allows one monorepo to hold multiple independently consumed packs:

```text
packs/
  nextjs-supabase-web-app/
  marketing-growth/
```

Use tags named `<pack>-v<semver>` so a consumer can pin one pack's release intent,
even though a Git tag always identifies a commit for the whole repository. Never
move or overwrite a published tag.

## Maintainer guides

See the [maintainer guides](guides/README.md) for the complete workflows to add a
domain, add a skill to a domain, update a published skill, release a pack, and
upgrade consuming projects.

## Pack contract

Every pack follows this layout:

```text
packs/<pack>/
  PACK.md
  THIRD_PARTY.md
  pack.lock.json
  <skill>/SKILL.md
```

- Skill directories are copied from the canonical Skillshare source without
  rewriting their contents.
- `pack.lock.json` hashes every copied file and records the source repository state.
- `PACK.md` explains the pack composition.
- `THIRD_PARTY.md` records available authorship, version, source, and license data.

## Install a pinned pack in a project

Initialize project-level Skillshare configuration once:

```bash
cd /path/to/your-project
skillshare init -p
```

Install the application pack as a tracked sparse clone pinned to its immutable
release tag:

```bash
skillshare install \
  github.com/raphaelmans/skills/packs/nextjs-supabase-web-app \
  --track \
  --branch nextjs-supabase-web-app-v1.0.0 \
  --name nextjs-supabase-web-app \
  --force \
  -p
```

Install Marketing Growth as a second tracked sparse clone:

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

The tracked checkouts coexist as `_nextjs-supabase-web-app` and
`_marketing-growth`. Skillshare recursively discovers eight application skills and
five growth skills, then syncs both sets to the project targets. `--force` keeps the
reviewed strict-audit findings visible while allowing installation.

To upgrade, replace the tag in the install command with the next immutable release,
add `--force`, then run `skillshare sync -p` again. Review the new tag's diff and
`THIRD_PARTY.md` before upgrading.

## Maintain registered packs

The current canonical source defaults to `~/.config/skillshare/skills`. Refresh the
local Skillshare source/targets, materialize the allowlisted skills, and verify the
result:

```bash
skillshare sync -g
python3 scripts/materialize_pack.py --pack marketing-growth
python3 scripts/materialize_pack.py --check --pack marketing-growth
python3 scripts/materialize_pack.py --check
python3 -m unittest -v tests/test_materialize_pack.py
skillshare audit ./packs/nextjs-supabase-web-app --profile strict --no-tui --yes
skillshare audit ./packs/marketing-growth --profile strict --no-tui --yes
```

Pack definitions live in `packs/registry.json`. With no `--pack`, the materializer
operates on every registered pack; repeat `--pack NAME` to select one or more. It
validates all selected definitions and sources before replacing any pack, excludes
local artifacts, stages each snapshot, preserves the two pack documents, and writes
the lock only after copying succeeds.

## Release playbook

1. Update the pack's explicit allowlist or canonical skill sources.
2. Run the maintenance commands above and review every copied-file diff.
3. Resolve or explicitly accept audit findings and complete license review.
4. Commit the pack and create an annotated `<pack>-v<semver>` tag.
5. Push the commit and tag only after review; consumers then pin that exact tag.

For a new domain, add a sibling under `packs/`, materialize its exact skill
allowlist, generate its lock, and release it with its own tag namespace. Do not make
one pack depend on live mutable copies from another repository at install time—the
release pack itself is the deterministic artifact.
