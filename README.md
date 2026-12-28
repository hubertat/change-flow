# Change Flow

A skill for coherent changes carried out with agents, in software, documentation, research and other versioned work. It preserves the user's intent, has a different model review every committed plan unless the user waives it, binds approval to exact revisions, and compares the result with what was approved.

Release 2.0.0. The skill is [`skills/change-flow/`](skills/change-flow/SKILL.md); installation, tests and measurement stay in this repository.

## Install

Install once per user on each machine that runs agents, from a checkout or copy of this repository. Needs `python3`.

```sh
scripts/install.sh --target codex --dry-run
scripts/install.sh --target codex
scripts/install.sh --target claude
```

| Target | Location |
| --- | --- |
| `codex` | `${CODEX_HOME:-$HOME/.codex}/skills/change-flow` |
| `claude` | `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/change-flow` |

The installer copies the files on disk and never fetches or tags.

- **Release:** check out its tag first, for example `git checkout v2.0.0`, with no local changes to the skill.
- **Development:** any other checkout also installs. It warns if the commit is not tagged for the release or the skill has uncommitted changes.
- **Standalone copy:** without `.git` at its root, it installs with no source revision. Enclosing repositories are not consulted.

The manifest, `.change-flow-install.json` in the installed directory, records the release and, from a checkout, the source revision, matching release tag and dirty flag.

- **Upgrade:** check out the new version, then run with `--replace`.
- **Remove:** run with `--remove`. Records and preferences stay.
- `--dry-run` works with every action.

Only unmodified copies made by the installer are replaced or removed. It refuses hand-made, edited or symlinked copies (move those aside yourself) and a symlinked `skills/` directory. Python bytecode caches and Finder's `.DS_Store` do not count as edits. If a temporary or removed copy cannot be deleted, a warning names the leftover path.

Machines and clients that share a cycle, including remote and restricted workers, need the same release: see the `Release:` line in `SKILL.md`. Development installs can differ under the same number; compare their manifests.

## Use

Ask for it: "plan this with change-flow", "review the CHG-012 plan", "resume CHG-012". One entry point covers planning, review, implementation, handoffs and authorized agent cycles. Explicit requests and delegated tracked briefs work in any repository. Small fixes stay untracked.

Records live under `changes/`:

```sh
grep -H "^Status:" changes/*/plan.md                          # every change and its status
grep -H "^Blocked on:" changes/*/plan.md | grep -v "None$"    # what is blocked
git log --grep "CHG-012"                                      # code belonging to a change
```

## Adopt in a repository

Adoption is optional and per repository. The section below enrolls it; installing the skill or having old records does not.

1. Add the section to the root `AGENTS.md`, keeping unrelated rules. If there is a `CLAUDE.md`, or your Claude Code does not read `AGENTS.md`, add `@AGENTS.md` to `CLAUDE.md`. Keep one copy of the section.
2. Exempt tracked changes from competing planning rules, such as a required `IMPLEMENTATION_PLAN.md`.
3. Name historical plan locations in the section, for example "Plans under `docs/plans/` are history; do not convert them." Keep this line even if `project.json` lists the same path. Continue numbering after any existing `CHG-NNN` IDs.

```markdown
## Tracked changes

Use change-flow for tracked work and check its thresholds before substantial
untracked work. Reload the skill and record on resume or compaction. Preserve
human-only input.md. Use the change records instead of duplicate plans. Require
independent different-model review of committed plans unless the user waives
it. Bind approval to exact revisions. Launch only authorized phases in
confirmed tools. Respect coding tier limits. Include the change ID in branches,
commits and PR titles. Follow scoped handoffs and local instructions. Report a
missing skill before tracked work.
```

## Configure

Both files are optional strict JSON, at most 8 KiB. They guide recommendations and never authorize sessions, remote access, implementation, review waivers or publication. Fields and troubleshooting: [preferences.md](skills/change-flow/references/preferences.md).

**Personal settings** live at `~/.config/change-flow/preferences.json`, or under `$XDG_CONFIG_HOME` when that is an absolute path. Nothing creates the file for you. To create it privately without overwriting an existing one:

```sh
case ${XDG_CONFIG_HOME:-} in /*) base=$XDG_CONFIG_HOME ;; *) base=$HOME/.config ;; esac
(umask 077; set -C; mkdir -p "$base/change-flow" &&
  printf '%s\n' '{"version":1,"review":{"max_rounds":3},"agents":["codex","claude"]}' \
  > "$base/change-flow/preferences.json")
```

To prefer a harness, and a model and effort per role, edit that file. With this example, "run the review loop" proposes Rex and Claude Fable at medium effort, and still asks before starting:

```json
{
  "version": 1,
  "harness": ["rex", "herdr", "builtin"],
  "agents": ["codex", "claude"],
  "roles": {
    "review": {"agent": "claude", "model": "fable", "effort": "medium"}
  }
}
```

Model names are illustrative; use ones your installed tools offer.

**Project settings** are tracked in `.change-flow/project.json` at the worktree root:

```json
{"version":1,"history":["docs/plans/"],"agents":["claude","codex"]}
```

This file does not enroll the repository. An explicit request overrides personal settings, which override project settings.

## Migrate from 1.2.0

Version 1.2.0 was copied into each repository as `docs/change-flow.md` and `docs/change-flow/`. Commit `220b900` holds it; for example, `git show 220b900:change-flow.md` prints the specification.

- Unfinished changes keep their vendored instructions until finished or explicitly migrated. List their IDs in `AGENTS.md`, for example "CHG-007 follows `docs/change-flow.md`; other tracked work uses change-flow."
- Interrupted cycles keep their original terms, including the four-round default. New cycles default to three.
- Replace the old `AGENTS.md` section with the one above, keeping your history and tool-preference lines. Remove the vendored files once no active change needs them.

## Develop

```sh
python3 -m unittest discover -s tests
python3 scripts/measure.py    # size of each reading route, against 220b900
```

Token counts need `tiktoken`; add `--no-tokens` for bytes only.
