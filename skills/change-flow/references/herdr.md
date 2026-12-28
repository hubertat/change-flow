# herdr adapter

Use only inside a herdr pane (`test "${HERDR_ENV:-}" = 1`); never control herdr from outside. Load the `herdr` skill (or `herdr --skill`); installed help outranks these examples. Layout, register and checks: [run.md](run.md).

Target explicitly by the workspace, tab and pane IDs returned at creation and by agent name, never focus or `--current`.

```sh
# Set these first.
: "${scratch:?}" "${planner_model:?}" "${planner_effort:?}" "${reviewer_model:?}"
brief=$scratch/chg-012-review-2.md

# Background tab, opened by a planner kept across rounds.
created=$(herdr tab create --workspace "$HERDR_WORKSPACE_ID" --label "$(basename "$PWD") CHG-012" --cwd "$PWD" --no-focus) || exit
tab=$(printf '%s' "$created" | jq -er '.result.tab.tab_id')
planner=$(printf '%s' "$created" | jq -er '.result.root_pane.pane_id')
herdr pane rename "$planner" planner
herdr agent start chg012-planner --kind claude --pane "$planner" -- --name "CHG-012 planner" --model "$planner_model" --effort "$planner_effort"

# Reviewer beside it.
reviewer=$(herdr pane split "$planner" --direction right --cwd "$PWD" --no-focus | jq -er '.result.pane.pane_id')
herdr pane rename "$reviewer" "review 2 of r3"
herdr agent start chg012-review-2 --kind codex --pane "$reviewer" -- -m "$reviewer_model" -c model_reasoning_effort=high
herdr agent prompt chg012-review-2 "Read and carry out the task in $brief" --wait --timeout 1200000
herdr agent read chg012-review-2 --source recent-unwrapped --lines 120
herdr pane close "$reviewer"   # once the round is checked
herdr tab close "$tab"         # once nothing in the tab is needed
```

- Start a new agent each round, with the round in its name.
- `blocked` means a question or approval prompt. Read it; answer only what is clearly within the user's authorization, else ask.
- `agent_not_ready` at startup is usually an update or folder-trust dialog. Read the pane before prompting.
- A timeout or `agent_prompt_stalled` does not prove the prompt was lost. Read before resending.
- `herdr agent` lists the kinds `agent start --kind` accepts. Run others (such as Mistral Vibe at the time of writing) in their own pane, preferably headless: `herdr pane run "$pane" "vibe --prompt-file '$brief'"` (path without single quotes), then `herdr pane wait-output` and `herdr pane read`. No agent state is reported.
- These paths and IDs are local. For another machine follow [remote-sessions.md](remote-sessions.md); adding `--machine` is not enough.

## Finding sessions

Run `herdr tab list`, `herdr pane list` and `herdr agent list`, starting from registered pane IDs. Label matches may come from another repository: check the pane's `cwd`. `herdr agent get <name>` gives state; `herdr pane process-info --pane <id>` gives processes to register. After a server restart, supported agents with an installed integration (`herdr integration status`) resume by default (`resume_agents_on_restore`).
