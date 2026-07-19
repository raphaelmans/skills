# Skill Pack Maintainer Guides Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an indexed maintainer handbook that documents how to create, extend, update, release, install, and upgrade deterministic domain packs in this repository.

**Architecture:** Four task-oriented Markdown files under `guides/` document the repository's existing canonical-source-to-materialized-pack pipeline. The root README links to the guide index, while each workflow remains independently usable and converges on the same materialization, verification, audit, tagging, and consumer-install contract.

**Tech Stack:** Markdown, Git, Skillshare CLI v0.20.x, Python 3 standard-library materializer and unit tests, JSON pack registry.

## Global Constraints

- Canonical skills live at `~/.config/skillshare/skills/<skill>`.
- Generated skill copies under `packs/<domain>/<skill>` are never edited as canonical sources.
- Domain and skill names use lowercase kebab-case.
- Pack definitions remain explicit allowlists in `packs/registry.json` schema version 1.
- Published tags use immutable `<domain>-v<semver>` names and are never moved or overwritten.
- Consumer installations pin the pack subdirectory to an immutable tag.
- Every Skillshare install, update, collect, or target mutation is followed by `skillshare sync` in the same scope.
- This work changes Markdown only; it does not alter the registry schema, materializer, tests, packs, tags, or Skillshare configuration.

---

## File map

- Create `guides/README.md`: operating model, pack contract, naming rules, workflow chooser, and navigation.
- Create `guides/adding-a-domain.md`: complete new-domain creation and first-release workflow.
- Create `guides/adding-a-skill.md`: add an upstream or locally authored canonical skill to an existing domain and release it.
- Create `guides/updating-a-skill.md`: update upstream-managed or local canonical skill content, refresh all affected domains, and release upgrades.
- Modify `README.md`: add one short maintainer-guides section linking to `guides/README.md`.

### Task 1: Add the guide index and root navigation

**Files:**
- Create: `guides/README.md`
- Modify: `README.md`

**Interfaces:**
- Consumes: Existing pack contract and release commands in `README.md`.
- Produces: Stable navigation labels and shared terminology used by the three workflow guides.

- [ ] **Step 1: Verify the guide index does not exist yet**

Run:

```bash
test ! -e guides/README.md
```

Expected: exit status 0.

- [ ] **Step 2: Create the guide index**

Create `guides/README.md` with these sections and content:

```markdown
# Maintainer Guides

## Choose a workflow

- [Add a new domain pack](./adding-a-domain.md)
- [Add a skill to an existing domain](./adding-a-skill.md)
- [Update a skill already published in a domain](./updating-a-skill.md)

## Operating model

Canonical Skillshare source → materializer → self-contained domain pack →
immutable Git tag → project-local Skillshare installation.

## Source versus release artifact

Explain `~/.config/skillshare/skills/<skill>` as the editable source and
`packs/<domain>/<skill>` as a generated snapshot. State that direct pack edits
are overwritten by the next materialization.

## Repository layout

Show `packs/registry.json`, `scripts/materialize_pack.py`, `packs/<domain>`,
`tests/test_materialize_pack.py`, and `guides/`.

## Pack contract

List `PACK.md`, `THIRD_PARTY.md`, `pack.lock.json`, and skill subdirectories.

## Naming and release rules

Document kebab-case names, semantic versions, immutable
`<domain>-v<semver>` tags, and pinned consumer installs.

## Common preflight

Use `git status --short --branch`, `skillshare status -g --json`, and a clean
canonical source preference before materialization.
```

Use a small Mermaid flowchart for the five-stage lifecycle because the source,
generated pack, release tag, and consumer relationship is otherwise easy to
misread.

- [ ] **Step 3: Add root README navigation**

Insert this section after the opening repository description and before the pack
contract:

```markdown
## Maintainer guides

See the [maintainer guides](guides/README.md) for the complete workflows to add a
domain, add a skill to a domain, update a published skill, release a pack, and
upgrade consuming projects.
```

- [ ] **Step 4: Verify navigation and terminology**

Run:

```bash
test -f guides/README.md
rg -n "adding-a-domain.md|adding-a-skill.md|updating-a-skill.md" guides/README.md
rg -n "maintainer guides" README.md
rg -n "never edit|overwritten" guides/README.md
```

Expected: all commands exit 0; the index reports all three guide links and the
generated-artifact warning.

- [ ] **Step 5: Commit the guide index**

```bash
git add README.md guides/README.md
git commit -m "docs: add skill pack maintainer guide index"
```

### Task 2: Document new-domain creation and first release

**Files:**
- Create: `guides/adding-a-domain.md`

**Interfaces:**
- Consumes: Registry schema version 1, canonical source default, materializer CLI, pack contract, and guide-index terminology.
- Produces: Complete first-release workflow linked from `guides/README.md`.

- [ ] **Step 1: Verify the domain guide does not exist yet**

Run:

```bash
test ! -e guides/adding-a-domain.md
```

Expected: exit status 0.

- [ ] **Step 2: Write the domain guide's setup and source sections**

Create `guides/adding-a-domain.md` with the title `# Add a New Domain Pack` and
these opening sections:

- `Outcome`: exact resulting pack layout and release coordinate.
- `Before you begin`: clean worktree, Skillshare installed, canonical source
  available, provenance/license information available.
- `Set the working values`: define `SKILLS_REPO`, `DOMAIN_NAME`, `PACK_VERSION`,
  and `PACK_TAG` with concrete reusable values.
- `Prepare canonical skills`: show both `skillshare install ... -g` for upstream
  skills and `skillshare new "$SKILL_NAME"` for local authoring, followed by
  `skillshare sync -g`.

The variables must be:

```bash
SKILLS_REPO="/Users/raphaelm/Documents/Coding/skills"
DOMAIN_NAME="example-domain"
PACK_VERSION="1.0.0"
PACK_TAG="${DOMAIN_NAME}-v${PACK_VERSION}"
```

- [ ] **Step 3: Write the registry and pack-document sections**

Document an exact schema-version-1 JSON entry containing three example skills,
each with `brick` set to `example-domain`. Explain that the new entry is added
beside existing packs rather than replacing them.

Document initial creation of:

```text
packs/example-domain/
├── PACK.md
└── THIRD_PARTY.md
```

Explain that `PACK.md` records purpose, composition, and release coordinate, while
`THIRD_PARTY.md` records source, author, version or commit, and license for every
skill. State that both files must exist before first materialization so the current
materializer preserves them.

- [ ] **Step 4: Write materialization, validation, and review sections**

Include these commands in order:

```bash
cd "$SKILLS_REPO"
python3 scripts/materialize_pack.py --pack "$DOMAIN_NAME"
python3 scripts/materialize_pack.py --check --pack "$DOMAIN_NAME"
python3 -m unittest -v tests/test_materialize_pack.py
skillshare audit "./packs/$DOMAIN_NAME" --profile strict --no-tui --yes
git status --short
git diff -- packs/registry.json "packs/$DOMAIN_NAME"
```

Explain expected outcomes, how to inspect `pack.lock.json`, why audit findings must
be reviewed before proceeding, and why a dirty canonical source recorded in the
lock deserves investigation.

- [ ] **Step 5: Write release and consumer-install sections**

Include exact commit and release commands:

```bash
git add packs/registry.json "packs/$DOMAIN_NAME"
git commit -m "feat: materialize $DOMAIN_NAME skill pack"
git tag -a "$PACK_TAG" -m "$DOMAIN_NAME skill pack v$PACK_VERSION"
git push origin main "$PACK_TAG"
```

Include consumer commands:

```bash
skillshare init -p --targets "claude,codex,cursor"
skillshare install \
  "github.com/raphaelmans/skills/packs/$DOMAIN_NAME" \
  --track \
  --branch "$PACK_TAG" \
  --name "$DOMAIN_NAME" \
  --force \
  -p
skillshare sync -p
```

Explain that `--force` is used only after reviewing the audit result, and that the
consumer should commit project `.skillshare` configuration as appropriate.

- [ ] **Step 6: Add troubleshooting and completion checklist**

Cover missing canonical skill, invalid registry name, materializer check drift,
audit block, existing tag, and accidental edits inside a generated pack. End with
a checklist that confirms the remote tag, pack files, lock check, project install,
and target sync.

- [ ] **Step 7: Verify the domain guide**

Run:

```bash
rg -n "canonical|registry.json|materialize_pack.py|pack.lock.json|THIRD_PARTY.md" guides/adding-a-domain.md
rg -n "git tag -a|git push|skillshare install|skillshare sync -p" guides/adding-a-domain.md
rg -n "never edit|generated" guides/adding-a-domain.md
```

Expected: all commands exit 0 and show the canonical-source, materialization,
release, consumer-install, and generated-artifact instructions.

- [ ] **Step 8: Commit the domain guide**

```bash
git add guides/adding-a-domain.md
git commit -m "docs: add new domain pack guide"
```

### Task 3: Document adding a skill to an existing domain

**Files:**
- Create: `guides/adding-a-skill.md`

**Interfaces:**
- Consumes: Existing registered domain, canonical Skillshare source, registry allowlist, and release contract.
- Produces: Repeatable domain-extension and consumer-upgrade workflow.

- [ ] **Step 1: Verify the skill-addition guide does not exist yet**

Run:

```bash
test ! -e guides/adding-a-skill.md
```

Expected: exit status 0.

- [ ] **Step 2: Write setup and canonical-source acquisition paths**

Create `guides/adding-a-skill.md` with title `# Add a Skill to an Existing Domain`.
Define `SKILLS_REPO`, `DOMAIN_NAME`, `SKILL_NAME`, `PACK_VERSION`, and `PACK_TAG`.
Show two explicit source paths:

```bash
skillshare install vercel-labs/skills --skill find-skills -g
skillshare sync -g
```

and:

```bash
SKILL_NAME="example-skill"
skillshare new "$SKILL_NAME"
skillshare sync -g
```

Explain that the authored skill must be completed at
`~/.config/skillshare/skills/$SKILL_NAME/SKILL.md` before materialization.

- [ ] **Step 3: Write allowlist and provenance updates**

Show the exact registry skill object:

```json
{
  "name": "example-skill",
  "brick": "example-domain"
}
```

Explain where it belongs, reject duplicates, and require a corresponding
`THIRD_PARTY.md` entry. State that `PACK.md` composition should be updated when the
new skill changes the advertised pack capability.

- [ ] **Step 4: Write rematerialization and verification**

Include:

```bash
cd "$SKILLS_REPO"
python3 scripts/materialize_pack.py --pack "$DOMAIN_NAME"
python3 scripts/materialize_pack.py --check --pack "$DOMAIN_NAME"
python3 -m unittest -v tests/test_materialize_pack.py
skillshare audit "./packs/$DOMAIN_NAME" --profile strict --no-tui --yes
git diff -- packs/registry.json "packs/$DOMAIN_NAME"
```

Require confirmation that the new skill directory and its file hashes appear in
`pack.lock.json`, and that no unrelated pack changes appear.

- [ ] **Step 5: Write release and consumer upgrade**

Use a new version such as `1.1.0`, commit the registry and pack together, create an
annotated immutable domain tag, and push `main` plus that tag. Show the consumer
reinstall command with the new `--branch "$PACK_TAG"`, `--force`, and `-p`, followed
by `skillshare sync -p`.

Explain that a pinned old tag will not advance through `skillshare update`; changing
the release coordinate is deliberate dependency adoption.

- [ ] **Step 6: Add troubleshooting and completion checklist**

Cover source skill missing, duplicate registry entry, missing provenance, unchanged
lock, unexpected pack diff, audit findings, and an already-published tag.

- [ ] **Step 7: Verify and commit the guide**

Run:

```bash
rg -n "skillshare install|skillshare new|registry.json|THIRD_PARTY.md" guides/adding-a-skill.md
rg -n "materialize_pack.py|pack.lock.json|git tag -a|skillshare sync -p" guides/adding-a-skill.md
git diff --check
```

Expected: all commands exit 0.

Commit:

```bash
git add guides/adding-a-skill.md
git commit -m "docs: add domain skill addition guide"
```

### Task 4: Document updating a published skill

**Files:**
- Create: `guides/updating-a-skill.md`

**Interfaces:**
- Consumes: Skillshare source metadata or local canonical content, registry membership, and immutable release rules.
- Produces: Upstream/local update paths that refresh every affected pack and consumer.

- [ ] **Step 1: Verify the update guide does not exist yet**

Run:

```bash
test ! -e guides/updating-a-skill.md
```

Expected: exit status 0.

- [ ] **Step 2: Write discovery and update-source paths**

Create `guides/updating-a-skill.md` with title `# Update a Skill in a Domain Pack`.
Define `SKILLS_REPO`, `SKILL_NAME`, `DOMAIN_NAME`, `PACK_VERSION`, and `PACK_TAG`.

Show how to identify every affected pack:

```bash
jq -r --arg skill "$SKILL_NAME" \
  '.packs | to_entries[] | select(any(.value.skills[]; .name == $skill)) | .key' \
  packs/registry.json
```

Show the upstream-managed path:

```bash
skillshare check -g
skillshare update "$SKILL_NAME" -g
skillshare sync -g
```

Show the local path: edit
`~/.config/skillshare/skills/$SKILL_NAME`, review its diff, then run
`skillshare sync -g`.

- [ ] **Step 3: Write affected-pack rematerialization and review**

For each domain returned by the registry query, require:

```bash
python3 scripts/materialize_pack.py --pack "$DOMAIN_NAME"
python3 scripts/materialize_pack.py --check --pack "$DOMAIN_NAME"
skillshare audit "./packs/$DOMAIN_NAME" --profile strict --no-tui --yes
```

Then run the full unit-test suite once. Explain that all affected packs must be
refreshed or the monorepo will publish inconsistent snapshots of the same canonical
skill. Require reviewing changed hashes, provenance, license, and behavior notes.

- [ ] **Step 4: Write semantic-version and release guidance**

Document patch, minor, and major choices in terms of skill-pack consumer impact.
Show a release commit and one annotated tag per affected domain. Explain that
multiple domain-specific tags may point to the same monorepo commit and that this is
expected.

- [ ] **Step 5: Write consumer upgrade and rollback**

Show reinstalling the same pack source with the new immutable tag, `--force`, and
`-p`, followed by `skillshare sync -p`, `skillshare status -p --json`, and
`skillshare doctor -p --json`.

For rollback, instruct consumers to reinstall a previously published immutable tag
and sync again. Do not instruct maintainers to move a tag.

- [ ] **Step 6: Add troubleshooting and completion checklist**

Cover missing update metadata, dirty tracked source, a skill shared by multiple
packs, no materialized diff, audit regression, local consumer modifications, and
tag collision.

- [ ] **Step 7: Verify and commit the guide**

Run:

```bash
rg -n "skillshare check|skillshare update|jq -r|materialize_pack.py" guides/updating-a-skill.md
rg -n "patch|minor|major|rollback|git tag -a" guides/updating-a-skill.md
git diff --check
```

Expected: all commands exit 0.

Commit:

```bash
git add guides/updating-a-skill.md
git commit -m "docs: add domain skill update guide"
```

### Task 5: Verify the complete maintainer handbook

**Files:**
- Test: `README.md`
- Test: `guides/README.md`
- Test: `guides/adding-a-domain.md`
- Test: `guides/adding-a-skill.md`
- Test: `guides/updating-a-skill.md`

**Interfaces:**
- Consumes: All documentation produced by Tasks 1-4 and current repository commands.
- Produces: Evidence that the guide set is complete, internally linked, and consistent with the current implementation.

- [ ] **Step 1: Verify every expected file exists**

Run:

```bash
test -f guides/README.md
test -f guides/adding-a-domain.md
test -f guides/adding-a-skill.md
test -f guides/updating-a-skill.md
```

Expected: every command exits 0.

- [ ] **Step 2: Verify local Markdown links**

Run:

```bash
test -f guides/adding-a-domain.md && \
test -f guides/adding-a-skill.md && \
test -f guides/updating-a-skill.md && \
test -f guides/README.md
```

Expected: exit status 0 for all link targets referenced by the root README and
guide index.

- [ ] **Step 3: Scan for incomplete instructions**

Run an exact search for common unfinished markers across `README.md` and `guides/`.
Expected: no matches in the new documentation.

- [ ] **Step 4: Verify command coverage against the implementation**

Run:

```bash
python3 scripts/materialize_pack.py --help
skillshare install --help
skillshare update --help
skillshare sync --help
skillshare audit --help
```

Expected: every documented flag exists in current help output.

- [ ] **Step 5: Run repository and patch checks**

Run:

```bash
python3 -m unittest -v tests/test_materialize_pack.py
git diff --check
git status --short --branch
```

Expected: eight tests pass, no whitespace errors are reported, and only intended
documentation commits differ from `origin/main`.

- [ ] **Step 6: Perform final documentation review**

Confirm:

- every workflow begins at the canonical Skillshare source;
- every generated-pack warning is unambiguous;
- every mutation is followed by the correct sync scope;
- every release uses a new immutable domain-specific tag;
- every consumer command pins the domain subdirectory and tag;
- all examples use the same variable names; and
- the root README and guide index route readers to all three workflows.

- [ ] **Step 7: Record final verification**

If verification causes no edits, no additional commit is needed. If review fixes
documentation, stage only those files and commit:

```bash
git add README.md guides
git commit -m "docs: refine skill pack maintainer guides"
```
