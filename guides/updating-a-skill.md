# Update a Skill in a Domain Pack

Use this workflow when a published pack already contains a skill and the canonical
skill's content must change. Update the canonical source first, find every domain
that consumes it, then rematerialize and release each affected domain.

A canonical skill can belong to more than one domain. Updating only one generated
copy would leave the monorepo with inconsistent snapshots, so registry discovery
is part of the workflow.

## Outcome

This example updates `example-skill` and releases `example-domain-v1.1.1`:

```text
Updated source:  ~/.config/skillshare/skills/example-skill
Affected pack:   packs/example-domain/example-skill
New pack lock:   packs/example-domain/pack.lock.json
Release tag:     example-domain-v1.1.1
```

The same process is repeated for every additional domain returned by the registry
query.

## Before you begin

Inspect the skills monorepo and canonical Skillshare source before updating:

```bash
cd /Users/raphaelm/Documents/Coding/skills
git status --short --branch

skillshare status -g --json
git -C ~/.config/skillshare/skills status --short --branch
```

Preserve unrelated or uncommitted work. Do not use `--force` to discard a dirty
tracked source unless you have reviewed and intentionally decided to replace those
changes.

## 1. Set the working values

```bash
SKILLS_REPO="/Users/raphaelm/Documents/Coding/skills"
SKILL_NAME="example-skill"
DOMAIN_NAME="example-domain"
PACK_VERSION="1.1.1"
PACK_TAG="${DOMAIN_NAME}-v${PACK_VERSION}"

cd "$SKILLS_REPO"
```

`DOMAIN_NAME`, `PACK_VERSION`, and `PACK_TAG` describe one affected domain release.
Use separate values for each additional domain that consumes the skill.

## 2. Find every affected domain

Query the registry before changing generated files:

```bash
jq -r --arg skill "$SKILL_NAME" \
  '.packs | to_entries[] | select(any(.value.skills[]; .name == $skill)) | .key' \
  packs/registry.json
```

Expected output contains at least one domain, for example:

```text
example-domain
```

If it prints multiple domain names, record all of them. Each domain needs its own
rematerialization, audit review, semantic version, and immutable release tag.

If it prints nothing, confirm the skill name. A canonical skill that is not in the
registry is not currently part of a materialized domain pack.

## 3. Determine who owns the canonical update

There are two supported paths.

### Option A: upstream-managed Skillshare installation

Use this path when the skill was installed with `skillshare install` and retains
source metadata.

Check only the selected skill and preview its update:

```bash
skillshare check "$SKILL_NAME" -g --json
skillshare update "$SKILL_NAME" --dry-run --diff -g
```

Review the upstream commit, file changes, version notes, license changes, and audit
result. If they are acceptable, apply the named update and sync global targets:

```bash
skillshare update "$SKILL_NAME" --diff -g
skillshare sync -g
```

Do not use `skillshare update --all` for a one-skill pack release. A broad update
can change unrelated canonical skills and expand the release diff unexpectedly.

If Skillshare reports no stored source metadata, use the local path below or
reinstall the skill from its reviewed upstream repository with Skillshare.

### Option B: locally authored canonical skill

Edit the source directory:

```text
~/.config/skillshare/skills/example-skill/
```

Review all changed instructions, references, scripts, and assets in the canonical
repository:

```bash
git -C ~/.config/skillshare/skills status --short
git -C ~/.config/skillshare/skills diff -- "example-skill"
```

Run any skill-specific checks, then sync the reviewed canonical source to global
targets:

```bash
skillshare sync -g
```

Commit or otherwise record the canonical change according to that repository's
maintenance policy before publishing its bytes in a domain pack.

## 4. Rematerialize every affected domain

For each domain returned by the registry query, set `DOMAIN_NAME` and run:

```bash
cd "$SKILLS_REPO"
python3 scripts/materialize_pack.py --pack "$DOMAIN_NAME"
python3 scripts/materialize_pack.py --check --pack "$DOMAIN_NAME"
```

Expected check output identifies the selected domain and its registered skill
count. The materializer replaces the whole domain from its allowlist; it does not
patch only one generated directory.

Never edit `packs/$DOMAIN_NAME/$SKILL_NAME` to apply the update. That generated
copy is evidence of materialization, not the editable source.

When one skill belongs to several domains, repeat both commands for all of them
before creating any release commit.

## 5. Inspect the changed bytes and provenance

Inspect the updated skill's lock entry:

```bash
jq --arg skill "$SKILL_NAME" \
  '.skills[] | select(.name == $skill) | {name, brick, files}' \
  "packs/$DOMAIN_NAME/pack.lock.json"
```

Review the domain diff:

```bash
git diff -- "packs/$DOMAIN_NAME/$SKILL_NAME" \
  "packs/$DOMAIN_NAME/pack.lock.json" \
  "packs/$DOMAIN_NAME/PACK.md" \
  "packs/$DOMAIN_NAME/THIRD_PARTY.md"
```

Update `THIRD_PARTY.md` when the upstream repository, author, version, commit,
license, attribution, or redistribution terms changed. Update `PACK.md` when the
skill changes the pack's advertised behavior, exclusions, release coordinate, or
strict-audit findings.

Confirm that changed hashes correspond to the reviewed canonical changes. If the
materialized diff is empty, stop and verify that the canonical update actually
changed the selected skill and that the registry name is correct.

## 6. Test and audit all affected packs

Run the materializer test suite once after all affected domains are materialized:

```bash
python3 -m unittest -v tests/test_materialize_pack.py
```

Run a strict audit for each affected domain:

```bash
skillshare audit "./packs/$DOMAIN_NAME" --profile strict --no-tui --yes
```

Record the actual result in that domain's `PACK.md`. An audit regression is a
release decision: investigate new commands, external links, scripts, permissions,
and instruction changes before accepting it.

Run each lock check again after documentation corrections:

```bash
python3 scripts/materialize_pack.py --check --pack "$DOMAIN_NAME"
```

## 7. Choose each domain's semantic version

Version the domain pack according to consumer impact, not only the canonical
skill's internal version:

| Increment | Use when |
|---|---|
| Patch, such as `1.1.1` | Corrections or refinements preserve the pack's existing public workflow and skill names. |
| Minor, such as `1.2.0` | The update adds a backward-compatible capability or materially expands guidance. |
| Major, such as `2.0.0` | The update removes or renames behavior, changes expected workflows, or requires consumer migration. |

Set a new `PACK_VERSION` and `PACK_TAG` for each affected domain. Never reuse its
previous release tag.

## 8. Commit and release the affected domains

Review the complete repository diff first:

```bash
git status --short
git diff --stat
git diff -- packs/registry.json packs
```

Stage only the affected pack directories. If the allowlists did not change, the
registry does not need to be staged:

```bash
git add "packs/$DOMAIN_NAME"
git commit -m "fix: update $SKILL_NAME in domain packs"
```

For one affected domain, create and push its new annotated tag:

```bash
git tag --list "$PACK_TAG"
git tag -a "$PACK_TAG" -m "$DOMAIN_NAME skill pack v$PACK_VERSION"
git push origin main "$PACK_TAG"
```

The tag check must print nothing before creation.

For several affected domains, stage every reviewed pack in the same release
commit, then create one domain-specific tag per new pack version. Multiple tags can
point to the same monorepo commit; their prefixes declare independent pack release
intent. Push `main` and all new tags only after every affected pack passes review.

Never move an existing tag, even to correct a release. Fix the source and publish
the next semantic version.

## 9. Upgrade consuming projects

In each consumer, set the selected domain's new coordinate and reinstall the pack:

```bash
DOMAIN_NAME="example-domain"
PACK_VERSION="1.1.1"
PACK_TAG="${DOMAIN_NAME}-v${PACK_VERSION}"

skillshare install \
  "github.com/raphaelmans/skills/packs/$DOMAIN_NAME" \
  --track \
  --branch "$PACK_TAG" \
  --name "$DOMAIN_NAME" \
  --force \
  -p
skillshare sync -p
skillshare status -p --json
skillshare doctor -p --json
```

Review the tag diff and audit notes before using `--force`. If the consumer's
tracked pack has local changes, preserve or review them first because a forced
reinstall can replace that checkout.

### Roll back a consumer

Reinstall a previously published immutable tag and sync again:

```bash
PACK_TAG="example-domain-v1.1.0"

skillshare install \
  "github.com/raphaelmans/skills/packs/$DOMAIN_NAME" \
  --track \
  --branch "$PACK_TAG" \
  --name "$DOMAIN_NAME" \
  --force \
  -p
skillshare sync -p
```

Rollback changes the consumer's selected coordinate. It never moves or deletes a
published tag.

## Troubleshooting

| Symptom | Cause and action |
|---|---|
| `skillshare check` shows no source | The skill is local or lacks stored install metadata; edit it locally or reinstall it from the reviewed upstream source. |
| Skillshare skips a dirty tracked source | Review and preserve its local changes. Do not use `--force` until discarding them is intentional. |
| The registry query lists several domains | Rematerialize, audit, version, and release every listed domain before pushing. |
| Materialization produces no skill diff | Confirm the canonical source changed and `SKILL_NAME` matches the registry entry. |
| Lock hashes change beyond the selected skill | Inspect canonical changes and other affected sources; do not release an unexplained diff. |
| Strict audit risk regresses | Investigate the new finding and update the pack's audit record before release. |
| Consumer installation reports local modifications | Preserve or review them before using `--force`; reinstall only when replacement is intended. |
| The release tag already exists | Choose the next semantic version. Never move, overwrite, or force-push the tag. |

## Completion checklist

- [ ] The canonical skill update is reviewed and recorded at its source.
- [ ] Every consuming domain is identified through `packs/registry.json`.
- [ ] Every affected domain is rematerialized and passes its lock check.
- [ ] Changed file hashes match the intended canonical update.
- [ ] `PACK.md` and `THIRD_PARTY.md` reflect behavior, audit, and provenance changes.
- [ ] The full materializer tests pass and strict audits are reviewed.
- [ ] Each affected domain has a new semantic version and immutable tag.
- [ ] The release commit and all intended tags are present on the remote.
- [ ] Consumers reinstall the chosen new tag and run project sync.
- [ ] Rollback uses an older immutable tag rather than moving a release.

