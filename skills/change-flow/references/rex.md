# Rex adapter

Use when the user works in Rex or `REX_BLOCK` is set. Load the `rex` skill (or `rex skill show`); installed help outranks these examples. Layout, register and checks: [run](run.md).

A shared process can make `rex whoami` and `REX_BLOCK` name someone else's session or block. Pick the session from `rex ls --json`, confirm it by inspection, and always pass explicit `-s` and `-b` (or the block argument) targets. Keep IDs returned at creation; verify a target's cwd before acting.

```sh
# Set these first; take session from rex ls --json.
: "${session:?}" "${scratch:?}" "${planner_model:?}" "${planner_effort:?}" "${reviewer_model:?}"
rex session inspect "$session" --json            # confirm repository and blocks
repo=$(git rev-parse --show-toplevel)
brief=$scratch/chg-012-review-2.md

# Background tab, opened by a planner kept across rounds.
created=$(rex window new -s "$session" "$(basename "$repo") CHG-012" -c "$repo" --focus=false --json \
  -- claude --name "CHG-012 planner" --model "$planner_model" --effort "$planner_effort") || exit
planner=$(printf '%s' "$created" | jq -er '.block_ids[0]')
window=$(printf '%s' "$created" | jq -er '.window_id')
rex block rename -s "$session" "$planner" planner

# One-shot reviewer beside it; the pane stays after exit.
created=$(rex split -s "$session" -b "$planner" --split=right --label "review 2 of r3" -c "$repo" --keep-open --focus=false --json \
  -- sh -c 'exec codex exec -m "$1" -c model_reasoning_effort=high -s workspace-write - < "$2"' sh "$reviewer_model" "$brief") || exit
reviewer=$(printf '%s' "$created" | jq -er '.block_ids[0]')

rex wait -s "$session" "$reviewer" --for 20m --json            # exit status
rex capture -s "$session" -b "$reviewer" --trim | tail -n 80   # last output
rex block close -s "$session" "$reviewer"                      # once the round is checked
rex window close -s "$session" "$window"                       # once nothing in the tab is needed
```

- Headless runs suit reviewers and record-driven planner rounds; pass role permissions ([agents](agents.md)).
- To prompt an interactive planner, capture to confirm it awaits input, then `rex send -s "$session" -b "$planner" "Read and carry out the task in $brief"` and `rex send-key -s "$session" -b "$planner" enter`. Without a kept planner, the first reviewer opens the tab with `rex window new`.
- A wait timeout proves nothing. Check `rex block call -s "$session" -b "$reviewer" process` and capture.
- Register block ID and `.child.pid` from that `process` call.
- A `--keep-open` pane takes no input after exit. Closing a tab's last pane closes the tab, so open a replacement first.
- Paths are local. For another host read [remote](remote-sessions.md); adding `-S` is not enough.

## Finding sessions

Start from registered block IDs, then labels. Matches may belong to another repository: check `.child.cwd` in `process`. A finished pane reports no directory, so an unregistered one must show repository and revision in output. `rex ls --json` lists sessions; inspect each relevant one.

```sh
rex session inspect "$session" --json | jq -r '.windows[] | .label as $tab | .layers[].blocks[]
  | select("\($tab) \(.label)" | contains("CHG-012")) | [$tab, .label, .block_id] | @tsv'
rex block call -s "$session" -b "$block" process          # program and cwd, or last_exit
rex block call -s "$session" -b "$block" program_status   # idle, working, done, where reported
```

Panes and programs survive closing app or orchestrator. After a Rex server or machine restart, tabs, panes and labels return. Interactive Claude Code resumes if `rex skill setup` installed the hook; most other agents, including Codex, and all headless runs return as plain shells, so they stopped. Closing a pane ends its program, but confirm a missing pane against the registered process.
