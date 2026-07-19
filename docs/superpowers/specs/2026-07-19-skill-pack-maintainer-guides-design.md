# Skill Pack Maintainer Guides Design

**Date:** 2026-07-19

## Objective

Add a concise, task-oriented maintainer handbook for the skill-pack monorepo. The
handbook must explain how to create a domain pack, add a skill to an existing pack,
and update a skill already published in a pack. Each workflow covers canonical
source management, materialization, verification, release, and consumer adoption.

## Audience and success criteria

The primary audience is the repository maintainer returning to the project after
time away. A successful guide lets the maintainer complete a workflow without
reverse-engineering `scripts/materialize_pack.py`, the registry schema, or an old
release commit.

The documentation succeeds when it:

- distinguishes canonical Skillshare skills from generated pack snapshots;
- provides commands that match the current repository and Skillshare CLI;
- covers commit, immutable pack-specific tag, push, install, and upgrade steps;
- explains validation, audit, provenance, and recovery expectations;
- uses generic examples that can be reused for any domain or skill; and
- prevents direct maintenance of generated `packs/<domain>/<skill>` copies.

## Documentation architecture

Create a task-oriented guide set:

```text
guides/
├── README.md
├── adding-a-domain.md
├── adding-a-skill.md
└── updating-a-skill.md
```

Add a short `Maintainer guides` section to the root `README.md` that links to the
guide index. The root README remains the repository overview; the guide index owns
the operating model and routes maintainers to the appropriate workflow.

### `guides/README.md`

Explain the repository's two-layer model:

1. Canonical skills live in `~/.config/skillshare/skills/<skill>`.
2. `packs/<domain>` is a generated, self-contained release artifact.

Document the lifecycle from Skillshare installation or local authoring through
materialization, release tagging, and project installation. Include the pack
contract, naming conventions, a workflow-selection table, and links to the three
task guides.

### `guides/adding-a-domain.md`

Cover the complete creation path:

1. Choose a kebab-case domain name and initial semantic version.
2. Ensure every allowlisted skill exists in the canonical Skillshare source.
3. Add the domain definition to `packs/registry.json`.
4. Create `packs/<domain>/PACK.md` and `THIRD_PARTY.md` before materialization so
   the materializer preserves them.
5. Materialize the domain and verify its lock.
6. Run repository tests and a strict Skillshare audit.
7. Review the diff and provenance documentation.
8. Commit, create an immutable annotated `<domain>-v<semver>` tag, and push both.
9. Install the pinned subdirectory into a new project and sync project targets.

### `guides/adding-a-skill.md`

Cover both supported canonical-source paths: installing an upstream skill with
`skillshare install` and authoring a local skill with `skillshare new`. Then update
the selected domain's explicit allowlist, rematerialize only that domain, verify
the lock and exact skill set, update provenance, audit, release a new pack version,
and show the consumer upgrade command.

### `guides/updating-a-skill.md`

Distinguish an upstream-managed skill from a locally authored skill. For an
upstream-managed skill, use Skillshare's check/update/sync lifecycle. For a local
skill, edit the canonical directory and sync. Both paths converge on domain
rematerialization, diff review, lock verification, audit, semantic version choice,
release, and consumer upgrade.

## Command and example conventions

Commands use task-specific shell variables such as:

```bash
DOMAIN_NAME="example-domain"
SKILL_NAME="example-skill"
PACK_VERSION="1.0.0"
```

Examples assume the monorepo is `/Users/raphaelm/Documents/Coding/skills` and the
published repository is `github.com/raphaelmans/skills`. The prose explains which
values must be replaced in a different environment.

Commands favor narrow operations (`--pack "$DOMAIN_NAME"`, a named skill update,
and a named target) over broad or destructive operations. Installation and update
mutations are followed by the appropriate `skillshare sync`. Published Git tags
are immutable; upgrades always create a new semantic version.

## Safety and error handling

Each guide includes these safeguards where relevant:

- run `git status` before changing the monorepo and preserve unrelated work;
- preview or review changes before using force flags;
- never edit generated pack skill directories as the canonical source;
- do not publish when materializer checks, tests, or audit review are incomplete;
- do not move or overwrite an existing release tag;
- review `THIRD_PARTY.md` whenever skill content or provenance changes;
- install consumer packs at an immutable tag, not mutable `main`; and
- use a new tag plus reinstall for consumer upgrades because pinned tags do not
  advance through a normal update.

## Verification strategy

Documentation verification consists of:

1. Confirm every relative Markdown link resolves.
2. Scan new files for unfinished markers and incomplete instructions.
3. Run `git diff --check` for whitespace and patch-format problems.
4. Run `python3 -m unittest -v tests/test_materialize_pack.py`.
5. Compare materializer commands with `python3 scripts/materialize_pack.py --help`.
6. Compare Skillshare install, update, sync, and audit commands with current CLI
   help and the repository's existing release commands.
7. Review the final diff to ensure the guides document existing behavior without
   changing materializer or pack semantics.

## Scope boundaries

This work adds Markdown documentation and a root README link only. It does not
change the registry schema, materializer, tests, existing packs, release tags, or
Skillshare configuration. Automating releases or adding a project-scoped
`skills.sh` bridge is outside this documentation task.
