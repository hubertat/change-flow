# Preferences · release 2.0.0

Preferences are declarative JSON data. They never authorize a launch, remote access, implementation, review waiver or publication. Read user settings only when recommending a reviewer, offering or running sessions, or explicitly checking configuration. Resolve on the coordinating host; never copy preferences into briefs, repositories or remote homes.

## Setup

Create `$XDG_CONFIG_HOME/change-flow/preferences.json` when `XDG_CONFIG_HOME` is nonempty and absolute; otherwise create `~/.config/change-flow/preferences.json`. Use owner-only directory and file permissions (normally `700` and `600` on POSIX). The resolver never creates a file. Project configuration is optional, tracked, and read only at `<root>/.change-flow/project.json`, where `<root>` is the selected worktree root supplied with `--root`; the resolver does not run Git or search parent directories.

```json
{
  "version": 1,
  "review": {"max_rounds": 3, "follow_up_scope": "delta"},
  "harness": ["rex", "herdr", "builtin"],
  "agents": ["codex", "claude"],
  "roles": {
    "plan": {"agent": "codex", "model": "gpt-6.3", "effort": "high"},
    "review": {"agent": "claude", "model": "fable", "effort": "medium"}
  },
  "tiers": {"codex": {"gpt-6.3": "high"}}
}
```

```json
{"version":1,"history":["docs/plans/"],"agents":["claude","codex"]}
```

Models above are illustrative. Confirm installed tools, model identity and aliases, provider tiers, role eligibility and effort support before use. Hints cannot reclassify a model to bypass coding limits.

## Schema and precedence

Both layers require integer `version: 1`; booleans do not count as integers. Unknown or duplicate keys, unknown IDs, invalid types and unsafe values invalidate the whole layer. Settings paths must resolve to regular files; FIFOs, devices and directories are rejected without being opened. Files are at most 8 KiB, decoded as strict UTF-8 JSON; nonstandard constants such as `NaN` are rejected. Missing files are normal. A malformed layer produces a diagnostic and is ignored without preventing use of the other valid layer.

| Field | Rules |
| --- | --- |
| `review.max_rounds` | Positive integer; default `3`. |
| `review.follow_up_scope` | `delta` (default) or `full`. Each review field falls back independently: user, project, default. Blocking and stagnation stops remain fixed. |
| `harness` | Nonempty ordered unique list from `rex`, `herdr`, `builtin`, `headless`. The first layer containing it wins; default order is `rex`, `herdr`, `builtin`, `headless`. The coordinator chooses the first available, then uses the workflow fallback order if none is available; herdr applies only inside its own pane. |
| `agents` | Nonempty ordered unique list from `codex`, `claude`, `vibe`, `agy`. |
| `roles` | Optional map for `plan`, `review`, `implement`, `code_review`, `research`. Each role has exactly `agent`, `model`, `effort`. Model and effort may be null. |
| `tiers` | Optional map of configured agent IDs to model-to-`low`/`mid`/`high` hints. Project and user hints merge per agent/model; user wins conflicts. |
| `history` | Project only: a possibly empty unique list of safe repository-relative directories. No absolute paths, drive paths or other colons, backslashes, `.`/`..`, empty components, option-like or home-like paths. One trailing `/` is allowed and preserved; trailing-slash variants count as duplicates. Missing directories are allowed; existing entries must be directories and remain inside the root, including after symlink resolution. It never implies enrollment. |

Model identifiers match `[A-Za-z0-9][A-Za-z0-9._:/-]*`; option-like names and whitespace are rejected. Every role accepts effort null, `low`, `medium` or `high`; `review` (plan review) also accepts `xhigh` and `max`.

### Runtime limits

Acceptance by the resolver does not establish eligibility. Before launch the coordinator applies the role defaults and limits in [offer](offer.md), and checks that the installed tool and model support the effort. Coding defaults to low or medium, never uses the highest effort, and needs an explicit task-specific request for the highest or most expensive model tier. `xhigh` and `max` require a supported, hard plan review. A choice that fails these checks is reported; other settings in the file still apply.

For a role, inspect the user layer then the project layer. Within a layer prefer its complete role tuple over its `agents` list. Thus user `agents` beats a project role tuple. An agents-list result carries no model or effort. When the winning layer has both, `selection` also carries that layer's `agents` list for fallback; lists from the other layer are never mixed in.

Try the tuple first. If it is unavailable or ineligible, report that and propose the first eligible other agent in the list, without the tuple's model or effort. An explicit request for a different agent likewise drops both.

 The coordinator applies precedence in this order: explicit request, personal settings, project settings, legacy hints (such as `AGENTS.md`), workflow defaults. Unavailable choices are reported, never silently replaced.

## CLI and exact output contract

```sh
skill="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/change-flow"  # installed skill directory
root="$PWD"  # selected worktree root
role=review
python3 -I "$skill/scripts/resolve.py" project --root "$root"
python3 -I "$skill/scripts/resolve.py" select "$role" --root "$root"
```

`role` is one of `plan`, `review`, `implement`, `code_review`, `research`. stdout is one compact JSON object followed by `\n`; diagnostics go only to stderr. Source labels are `user`, `project` or `default`, not local paths. Invalid layers still produce exit status `0` and JSON from remaining valid layers/defaults. Command-line usage errors, including a `--root` that is missing or not a directory, exit `2` with nothing on stdout.

The user file needs a home directory only when `XDG_CONFIG_HOME` is not absolute. If none can be determined, `select` reports it on stderr and continues with project settings and defaults.

`project` reads no user file and returns only:

```json
{"history":["docs/plans/"],"sources":{"history":"project"}}
```

`history` is `[]` with source `default` when absent or invalid. `select` returns exactly these top-level keys:

- `role`: the requested role.
- `selection`: null, `{"agents":[...]}`, or `{"agent":...,"model":...,"effort":...}` with an optional `agents` fallback list from the same layer. The key is absent when that layer has no list.
- `review`: effective `max_rounds` and `follow_up_scope`.
- `harness`: effective ordered candidate list, not an availability result.
- `tiers`: merged hints; `sources.tiers` mirrors their agent/model source labels.
- `sources`: `selection`, `harness`, `review.max_rounds`, `review.follow_up_scope`, and `tiers` sources.

With no files, `select review --root <root>` writes exactly:

```json
{"harness":["rex","herdr","builtin","headless"],"review":{"follow_up_scope":"delta","max_rounds":3},"role":"review","selection":null,"sources":{"harness":"default","review.follow_up_scope":"default","review.max_rounds":"default","selection":"default","tiers":{}},"tiers":{}}
```

## Troubleshooting

Invalid-file diagnostics identify the layer, file and known field or object path, then `layer ignored`. They never echo configuration keys outside the fixed schema or any configuration values. Project `.change-flow` and `project.json` symlinks are rejected, including links escaping the root; history links may not escape the root either. Do not retry by copying untrusted values into commands: values are never evaluated.

If Python is absent or denied, report preferences unavailable and use explicit instructions and workflow defaults. If a choice is unavailable, an alias is ambiguous, providers must differ, or a coding tier is unclear, stop for coordinator checks or user clarification rather than guessing.
