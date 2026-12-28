# Agent commands, permissions and resume

Examples; installed help outranks them. Selection: [offer](offer.md).

| Tool (ID) | Model | Effort | Headless run | List models |
| --- | --- | --- | --- | --- |
| Codex (`codex`) | `-m <model>` | `-c model_reasoning_effort=<level>`, `/model` | `codex exec … - < brief` | `/model` |
| Claude Code (`claude`) | `--model <model>` | `--effort <level>` | `claude -p … < brief` | `/model` |
| Mistral Vibe (`vibe`) | `--model <alias>` | `--thinking <level>` | `vibe --prompt-file brief` | `vibe config schema`, config `active_model` |
| Antigravity (`agy`) | `--model <model>` | `--effort <level>` | `agy -p "…"` | `agy models` |

Check other tools manually with `--help`. Map low, medium, high to the nearest level. If model or effort cannot be set per session, disclose that the configured default runs. Resolve aliases before comparing planner and reviewer models.

## Permissions

Headless runs cannot ask: disallowed actions are denied, possibly with exit 0. Grant the narrowest role set: reviewer writes `review.md` without committing (read-only if returning text); planner also commits; implementer also runs repository checks; code reviewer and research only read.

| Tool | Write files | Also commit |
| --- | --- | --- |
| Codex | `-s workspace-write` (`.git` stays read-only) | add `--add-dir "$(git rev-parse --path-format=absolute --git-common-dir)"` |
| Claude Code | `--permission-mode acceptEdits` | add `--allowedTools "Bash(git add *)" "Bash(git commit *)"` |
| Mistral Vibe | `--approval-policy accept-edits` | `--approval-policy smart-approve` (Vibe judges command safety) |
| Antigravity | `--mode accept-edits` (untested) | untested; orchestrator commits |

- Allow implementer checks likewise, e.g. `"Bash(npm test *)"`.
- A session unable to commit leaves files uncommitted, per brief; the orchestrator checks and commits them unchanged.
- Never skip approvals or sandbox (such as `--dangerously-skip-permissions`) without the user's agreement for that session.

## Names and resume

Match conversation name to pane label where possible.

| Tool | Name or ID at start | Resume |
| --- | --- | --- |
| Claude Code | `--name "CHG-012 planner"` | `claude --resume "CHG-012 planner"` (`-p` headless) |
| Codex | assigned | `codex resume`, or `codex exec resume <id>` |
| Mistral Vibe | `--session-id <uuid>` | `vibe --resume <uuid>` |
| Antigravity | assigned | `agy --conversation <id>` |
