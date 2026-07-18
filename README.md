# Skill Pack Monorepo

This repository publishes curated, materialized Skillshare packs. Each pack is a
self-contained subfolder containing unchanged copies of canonical skills, a content
lock, provenance notes, and a pack-specific release tag.

Skillshare supports Git repository subdirectories, including tracked sparse clones.
That allows one monorepo to hold multiple independently consumed packs:

```text
packs/
  nextjs-supabase-web-app/
  finance/
  mobile/
```

Use tags named `<pack>-v<semver>` so a consumer can pin one pack's release intent,
even though a Git tag always identifies a commit for the whole repository. Never
move or overwrite a published tag.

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

Install this pack as a tracked sparse clone pinned to its immutable release tag,
then sync its eight skills to the project's configured AI tools:

```bash
skillshare install \
  github.com/raphaelmans/skills/packs/nextjs-supabase-web-app \
  --track \
  --branch nextjs-supabase-web-app-v1.0.0 \
  --name nextjs-supabase-web-app \
  -p
skillshare sync -p
```

The tracked checkout is stored under the project's Skillshare source as
`_nextjs-supabase-web-app`. Skillshare recursively discovers the skills inside the
sparse-checked-out pack and syncs them to the project targets.

To upgrade, replace the tag in the install command with the next immutable release,
add `--force`, then run `skillshare sync -p` again. Review the new tag's diff and
`THIRD_PARTY.md` before upgrading.

## Maintain the Next.js + Supabase pack

The current canonical source defaults to `~/.config/skillshare/skills`. Refresh the
local Skillshare source/targets, materialize the allowlisted skills, and verify the
result:

```bash
skillshare sync -g
python3 scripts/materialize_pack.py
python3 scripts/materialize_pack.py --check
python3 -m unittest -v tests/test_materialize_pack.py
skillshare audit ./packs/nextjs-supabase-web-app --profile strict --no-tui --yes
skillshare install ./packs/nextjs-supabase-web-app --all --dry-run
```

`materialize_pack.py` validates all eight sources before replacing the pack. It
excludes local artifacts, stages the full snapshot first, preserves the two pack
documents, and writes the lock only after copying succeeds.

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
