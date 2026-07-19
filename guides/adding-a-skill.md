# Add a Skill to an Existing Domain

Use this workflow when a domain is already registered and released, but its next
version needs one additional skill. The canonical skill is acquired first, then
the domain allowlist is extended and the complete domain is rematerialized.

Do not copy the new skill directly into `packs/<domain-name>`. That generated copy
would have no durable registry membership and would be removed by the next
materialization.

## Outcome

This example adds `example-skill` to `example-domain` and publishes the expanded
pack as `example-domain-v1.1.0`.

```text
Canonical source: ~/.config/skillshare/skills/example-skill
Domain allowlist: packs/registry.json → example-domain.skills[]
Generated copy:   packs/example-domain/example-skill
Release tag:      example-domain-v1.1.0
```

## Before you begin

Check the skills monorepo, the canonical source, and the current domain definition:

```bash
cd /Users/raphaelm/Documents/Coding/skills
git status --short --branch

skillshare status -g --json
git -C ~/.config/skillshare/skills status --short --branch
jq '.packs["example-domain"]' packs/registry.json
```

Preserve unrelated changes. Review the domain's current `PACK.md`,
`THIRD_PARTY.md`, release tag, and audit notes before extending it.

## 1. Set the working values

Use the next semantic version for the existing domain:

```bash
SKILLS_REPO="/Users/raphaelm/Documents/Coding/skills"
DOMAIN_NAME="example-domain"
SKILL_NAME="example-skill"
PACK_VERSION="1.1.0"
PACK_TAG="${DOMAIN_NAME}-v${PACK_VERSION}"

cd "$SKILLS_REPO"
```

Confirm that the domain exists, the skill is not already allowlisted, and the new
tag is unused:

```bash
jq -r --arg domain "$DOMAIN_NAME" '.packs[$domain].description // empty' \
  packs/registry.json

jq -r --arg domain "$DOMAIN_NAME" --arg skill "$SKILL_NAME" \
  '.packs[$domain].skills | any(.name == $skill)' \
  packs/registry.json

git tag --list "$PACK_TAG"
```

The first command must print the domain description, the second should print
`false`, and the tag check should print nothing.

## 2. Put the skill in the canonical source

The required source location is:

```text
~/.config/skillshare/skills/<skill-name>/SKILL.md
```

If the reviewed skill already exists there, keep it and continue to the registry
step. Otherwise choose one acquisition path.

### Option A: install an upstream skill

Use Skillshare rather than `npx skills` so Skillshare retains the Git source and
update metadata. This concrete example installs `find-skills`:

```bash
UPSTREAM_REPO="vercel-labs/skills"
SKILL_NAME="find-skills"

skillshare install "$UPSTREAM_REPO" --skill "$SKILL_NAME" -g
skillshare sync -g
```

For a different skill, set both values to its actual repository and discovered
skill name. Review the install audit before accepting any override.

### Option B: author a local skill

```bash
SKILL_NAME="example-skill"
skillshare new "$SKILL_NAME" -g
```

Complete the generated skill at:

```text
~/.config/skillshare/skills/example-skill/SKILL.md
```

Include any references, scripts, and assets that belong to the skill directory.
Review and test the complete canonical skill, then sync it globally:

```bash
skillshare sync -g
```

Verify the canonical source before touching the pack:

```bash
test -f ~/.config/skillshare/skills/"$SKILL_NAME"/SKILL.md
skillshare list -g --json
```

## 3. Add the skill to the domain allowlist

Open [`packs/registry.json`](../packs/registry.json), find the domain's `skills`
array, and append one object:

```json
{
  "name": "example-skill",
  "brick": "example-domain"
}
```

Use the exact canonical directory name. Follow the domain's existing `brick`
convention when it has meaningful provenance groups; otherwise the domain name is
the default. Do not add a duplicate object or change other domain definitions.

Confirm the edited registry resolves the expected skill names:

```bash
jq -r --arg domain "$DOMAIN_NAME" \
  '.packs[$domain].skills[].name' \
  packs/registry.json
```

## 4. Update composition and provenance

Update `packs/$DOMAIN_NAME/THIRD_PARTY.md` with the new skill's reviewed:

- upstream repository or canonical source note;
- author or maintainer;
- declared version or exact commit;
- license and redistribution requirements; and
- attribution files that must accompany the copied bytes.

If metadata is unavailable, record that publication review is required. Do not
infer permission from public visibility.

Update `packs/$DOMAIN_NAME/PACK.md` when the new skill changes:

- the composition table;
- the advertised capabilities or exclusions;
- the release coordinate; or
- the strict-audit result and accepted limitations.

These two files are preserved during materialization. The skill directory and
`pack.lock.json` are generated.

## 5. Rematerialize the domain

```bash
cd "$SKILLS_REPO"
python3 scripts/materialize_pack.py --pack "$DOMAIN_NAME"
```

The command copies every currently allowlisted skill, not only the new one. This
ensures the resulting pack exactly matches the registry rather than accumulating
manual files over time.

Never edit `packs/$DOMAIN_NAME/$SKILL_NAME` after materialization. Fix the
canonical skill and rematerialize instead.

## 6. Verify, test, and audit

```bash
python3 scripts/materialize_pack.py --check --pack "$DOMAIN_NAME"
python3 -m unittest -v tests/test_materialize_pack.py
skillshare audit "./packs/$DOMAIN_NAME" --profile strict --no-tui --yes
```

Confirm that the lock contains the new skill and file hashes:

```bash
jq --arg skill "$SKILL_NAME" \
  '.skills[] | select(.name == $skill) | {name, brick, files}' \
  "packs/$DOMAIN_NAME/pack.lock.json"
```

The command must print one entry with a non-empty `files` object. Then review the
complete change:

```bash
git diff -- packs/registry.json "packs/$DOMAIN_NAME"
```

Confirm that:

- the allowlist gained exactly one intended skill;
- the generated directory matches its canonical source;
- the lock gained the new file hashes and retained the other expected skills;
- provenance and license review cover the new bytes;
- audit findings are resolved or intentionally documented; and
- no unrelated pack changed.

## 7. Publish a new domain version

Adding a capability normally warrants at least a minor version. Use a patch,
minor, or major increment based on consumer impact, but always create a new tag.

```bash
git tag --list "$PACK_TAG"
```

The tag check must print nothing. Commit the registry and materialized pack as one
release change:

```bash
git add packs/registry.json "packs/$DOMAIN_NAME"
git commit -m "feat: add $SKILL_NAME to $DOMAIN_NAME pack"
git tag -a "$PACK_TAG" -m "$DOMAIN_NAME skill pack v$PACK_VERSION"
git push origin main "$PACK_TAG"
```

Never move the previous tag. It remains the reproducible coordinate for consumers
that have not adopted the new skill.

## 8. Upgrade a consuming project

In the consumer, set the same release values and reinstall the tracked pack at the
new immutable tag:

```bash
DOMAIN_NAME="example-domain"
PACK_VERSION="1.1.0"
PACK_TAG="${DOMAIN_NAME}-v${PACK_VERSION}"

skillshare install \
  "github.com/raphaelmans/skills/packs/$DOMAIN_NAME" \
  --track \
  --branch "$PACK_TAG" \
  --name "$DOMAIN_NAME" \
  --force \
  -p
skillshare sync -p
```

Review the new tag and published audit notes before using `--force`. Verify the
project after installation:

```bash
skillshare status -p --json
skillshare doctor -p --json
```

A normal `skillshare update` does not deliberately change an immutable pinned tag
to a different version. Reinstalling with the new `--branch` makes dependency
adoption explicit and reviewable.

## Troubleshooting

| Symptom | Cause and action |
|---|---|
| The canonical skill is missing | Install it with Skillshare or author it under the global canonical source before editing the registry. |
| The registry query prints `true` before editing | The skill is already a member; use the [update workflow](./updating-a-skill.md) instead. |
| Materialization reports a duplicate | Remove the duplicate skill object from that domain's registry array. |
| `THIRD_PARTY.md` has no source or license entry | Complete publication review before tagging; do not silently omit the new skill. |
| The lock has no matching skill | Check that `SKILL_NAME` equals the registry `name`, then rematerialize the selected domain. |
| The lock does not change | Confirm the skill was actually added to the selected domain and that its canonical directory contains files. |
| An unrelated pack changes | Stop and inspect the command and worktree; `--pack "$DOMAIN_NAME"` should replace only the selected domain. |
| Audit risk increases | Review the new skill's commands, links, scripts, and instructions; resolve or explicitly document each accepted finding. |
| The proposed tag exists | Choose the next valid semantic version. Never overwrite the existing tag. |

## Completion checklist

- [ ] The new skill exists and is reviewed in the canonical Skillshare source.
- [ ] The domain registry array contains the skill exactly once.
- [ ] `PACK.md` and `THIRD_PARTY.md` describe the expanded pack.
- [ ] The materialized pack contains the new directory and locked file hashes.
- [ ] The domain lock check, full tests, and strict audit are reviewed.
- [ ] The registry and pack are committed under a new immutable domain tag.
- [ ] The remote has both the release commit and tag.
- [ ] A consumer can reinstall the pack at the new tag and sync project targets.
