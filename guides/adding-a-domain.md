# Add a New Domain Pack

Use this workflow when the repository does not yet have the domain you want to
publish. A domain is one independently installable subdirectory under `packs/`,
with its own explicit skill allowlist and release-tag namespace.

## Outcome

This example publishes three canonical skills as version `1.0.0` of a new domain:

```text
packs/example-domain/
├── PACK.md
├── THIRD_PARTY.md
├── pack.lock.json
├── example-skill-one/
│   └── SKILL.md
├── example-skill-two/
│   └── SKILL.md
└── example-skill-three/
    └── SKILL.md
```

The consumer coordinate is:

```text
Repository: github.com/raphaelmans/skills
Subfolder:  packs/example-domain
Tag:        example-domain-v1.0.0
```

The materializer creates the skill subdirectories and `pack.lock.json`. You create
the registry entry, `PACK.md`, and `THIRD_PARTY.md`.

## Before you begin

Confirm that:

- Skillshare is installed and the global source is initialized.
- Every intended skill can be installed or authored in the canonical source.
- You have reviewed the upstream source and redistribution terms of every skill.
- The skills monorepo and canonical Skillshare repository have no unrelated work
  that could be included accidentally.

```bash
cd /Users/raphaelm/Documents/Coding/skills
git status --short --branch

skillshare status -g --json
git -C ~/.config/skillshare/skills status --short --branch
```

Preserve existing changes. Do not discard, overwrite, or release someone else's
work to obtain a clean status.

## 1. Set the working values

Use lowercase kebab-case for the domain name:

```bash
SKILLS_REPO="/Users/raphaelm/Documents/Coding/skills"
DOMAIN_NAME="example-domain"
PACK_VERSION="1.0.0"
PACK_TAG="${DOMAIN_NAME}-v${PACK_VERSION}"

cd "$SKILLS_REPO"
```

Check that neither the pack directory nor release tag is already published:

```bash
test ! -e "packs/$DOMAIN_NAME"
git tag --list "$PACK_TAG"
```

The first command should succeed and the second should print nothing. If either
check shows an existing domain or tag, choose a different name or a new version;
never replace a published release.

## 2. Prepare the canonical skills

The materializer reads canonical skills from:

```text
~/.config/skillshare/skills/<skill-name>/
```

Do not create the working skill copies under `packs/example-domain/`. Choose one
of the following source paths for each skill.

### Install an upstream skill with Skillshare

For example, install one named skill from a multi-skill Git repository:

```bash
UPSTREAM_REPO="vercel-labs/skills"
SKILL_NAME="find-skills"

skillshare install "$UPSTREAM_REPO" --skill "$SKILL_NAME" -g
skillshare sync -g
```

Using Skillshare for the installation retains the upstream source metadata needed
by `skillshare check` and `skillshare update` later.

### Author a local canonical skill

```bash
SKILL_NAME="example-skill-one"

skillshare new "$SKILL_NAME" -g
```

Complete and review:

```text
~/.config/skillshare/skills/example-skill-one/SKILL.md
```

Then publish the canonical source to global AI-tool targets:

```bash
skillshare sync -g
```

Repeat the chosen path until all domain skills exist as canonical directories and
each contains a valid `SKILL.md`.

## 3. Register the domain allowlist

Open [`packs/registry.json`](../packs/registry.json). Inside its existing `packs`
object, add a sibling property like this without removing the registered domains:

```json
"example-domain": {
  "description": "Skills for the example domain.",
  "skills": [
    {
      "name": "example-skill-one",
      "brick": "example-domain"
    },
    {
      "name": "example-skill-two",
      "brick": "example-domain"
    },
    {
      "name": "example-skill-three",
      "brick": "example-domain"
    }
  ]
}
```

Registry rules:

- The registry root keeps `"schema_version": 1`.
- The domain and skill names use lowercase kebab-case.
- Every domain has a non-empty description and at least one skill.
- A skill appears only once inside a domain.
- `name` resolves to `~/.config/skillshare/skills/<name>`.
- `brick` is provenance/grouping metadata written into the pack lock. It does not
  change where the canonical skill is found. Use the domain name when no more
  specific provenance group is needed.

## 4. Create the preserved pack documents

Before the first materialization, create:

```text
packs/example-domain/PACK.md
packs/example-domain/THIRD_PARTY.md
```

The materializer preserves these two files if they already exist. All generated
skill folders are replaced.

Use this structure for `PACK.md`:

```markdown
# Example Domain Pack

Purpose and intended project types.

## Composition

| Skill | Purpose |
|---|---|
| `example-skill-one` | First capability |
| `example-skill-two` | Second capability |
| `example-skill-three` | Third capability |

## Verification

Run `python3 scripts/materialize_pack.py --check --pack example-domain`.

## Release coordinate

Repository: `github.com/raphaelmans/skills`  
Subfolder: `packs/example-domain`  
Tag: `example-domain-v1.0.0`

## Strict audit review

Record the reviewed aggregate risk, finding severities, and accepted limitations.
```

Use this structure for `THIRD_PARTY.md`:

```markdown
# Third-party provenance and license review

| Skill | Brick | Author | Version or commit | License | Source |
|---|---|---|---|---|---|
| `example-skill-one` | `example-domain` | Reviewed value | Reviewed value | Reviewed value | Upstream URL |
| `example-skill-two` | `example-domain` | Reviewed value | Reviewed value | Reviewed value | Upstream URL |
| `example-skill-three` | `example-domain` | Reviewed value | Reviewed value | Reviewed value | Upstream URL |

## Publication notice

Record any attribution, redistribution requirement, or unresolved publication
review before release.
```

Do not infer a license from repository visibility or skill availability. If a
license is not declared, say that review is required instead of inventing one.

## 5. Materialize the domain

Run the materializer for only the new registered domain:

```bash
cd "$SKILLS_REPO"
python3 scripts/materialize_pack.py --pack "$DOMAIN_NAME"
```

Expected output:

```text
materialized 3 skills into packs/example-domain
```

The command validates every canonical source before it replaces the pack. On
success it copies the exact skill directories and writes a stable
`pack.lock.json` with one SHA-256 digest per copied file.

Never edit the generated `packs/example-domain/<skill-name>` directories. Make
corrections in the canonical Skillshare source and run materialization again.

## 6. Verify, test, and audit

Verify the generated bytes against the new lock:

```bash
python3 scripts/materialize_pack.py --check --pack "$DOMAIN_NAME"
```

Expected output:

```text
pack check passed: 3 skills (example-domain)
```

Inspect the locked source state and skill list:

```bash
jq '{source, skills: [.skills[] | {name, brick}]}' \
  "packs/$DOMAIN_NAME/pack.lock.json"
```

Prefer `"dirty": false`. If the canonical repository is dirty, identify the
uncommitted canonical files and decide explicitly whether those working-tree bytes
are intended for the release.

Run the complete materializer regression suite:

```bash
python3 -m unittest -v tests/test_materialize_pack.py
```

Run the strict audit and read every finding:

```bash
skillshare audit "./packs/$DOMAIN_NAME" --profile strict --no-tui --yes
```

Update the strict-audit review in `PACK.md` with the actual result. Do not publish
because an audit merely completed; resolve or explicitly accept each finding first.

## 7. Review the release diff

```bash
git status --short
git diff -- packs/registry.json "packs/$DOMAIN_NAME"
```

Confirm that:

- the registry contains exactly the intended skill allowlist;
- all copied files belong to the three selected canonical skills;
- `pack.lock.json` contains every copied file and no unexpected skill;
- `PACK.md` matches the actual composition and audit result;
- `THIRD_PARTY.md` records current provenance and license review; and
- no other domain pack changed.

Repeat materialization and verification after correcting any canonical source or
pack document.

## 8. Commit and publish the first release

Check the tag once more before creating it:

```bash
git tag --list "$PACK_TAG"
```

It must print nothing. Then commit the registry and self-contained pack together:

```bash
git add packs/registry.json "packs/$DOMAIN_NAME"
git commit -m "feat: materialize $DOMAIN_NAME skill pack"
git tag -a "$PACK_TAG" -m "$DOMAIN_NAME skill pack v$PACK_VERSION"
git push origin main "$PACK_TAG"
```

The domain-specific tag may point to a commit containing other repository files;
the consumer's subfolder path selects this domain. Never force-push or move the
published tag.

## 9. Install the pinned domain in a new project

In the consuming project, initialize project-scoped Skillshare once. Choose only
the targets that project actually uses:

```bash
cd /path/to/consuming-project
skillshare init -p --targets "claude,codex,cursor"
```

Install the domain as a tracked sparse checkout pinned to its release tag:

```bash
skillshare install \
  "github.com/raphaelmans/skills/packs/$DOMAIN_NAME" \
  --track \
  --branch "$PACK_TAG" \
  --name "$DOMAIN_NAME" \
  --force \
  -p
skillshare sync -p
```

`--force` permits the reviewed pack audit findings and replaces an existing pack
of the same name. Use it only after reviewing the published pack and its audit
notes. A first installation that does not need an override can omit it.

Verify the consuming project:

```bash
skillshare status -p --json
skillshare doctor -p --json
```

The checkout appears under `.skillshare/skills/_example-domain`, and Skillshare
recursively discovers the three child skills. Commit the project's `.skillshare`
configuration according to the project's dependency policy.

## Troubleshooting

| Symptom | Cause and action |
|---|---|
| `missing source skill` | The registry name does not exist under `~/.config/skillshare/skills`; install or author it there first. |
| `invalid pack name` or `invalid skill name` | Rename the value to lowercase kebab-case. |
| Materialization removes `PACK.md` | The file did not exist before first materialization; recreate both preserved documents and rerun verification. |
| Lock check reports `missing`, `unexpected`, or `modified` | Generated pack bytes drifted from `pack.lock.json`; rematerialize from the reviewed canonical source. |
| Audit blocks publication | Resolve the finding or document and intentionally override it only after review; never bypass an unknown finding. |
| `git tag` reports that the tag exists | Use the next semantic version. Never delete or move the published tag to reuse its name. |
| A generated skill needs correction | Change the canonical Skillshare copy, sync globally, rematerialize, and recheck. |

## Completion checklist

- [ ] All intended skills exist in the canonical Skillshare source.
- [ ] The registry contains one exact allowlist for the new domain.
- [ ] `PACK.md` and `THIRD_PARTY.md` match the materialized contents.
- [ ] `pack.lock.json` contains the intended skill names and file hashes.
- [ ] The domain lock check and eight-test suite pass.
- [ ] Strict audit findings and redistribution terms are reviewed.
- [ ] The release commit and immutable domain tag are present on the remote.
- [ ] A clean project can install the domain subfolder at that tag.
- [ ] `skillshare sync -p` publishes every child skill to the selected targets.
