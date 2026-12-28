# Sessions on another machine

Load before proposing or running a planner, reviewer or implementer elsewhere, with [offer.md](offer.md), [run.md](run.md) and the adapter.

## Rules

Use another machine only when the user names it or agrees to it in the suggestion, including what is copied there. Its files, tools, logins, paths and agent capabilities are its own; check them on that host.

- **Checkout:** find the repository there and compare remote URLs. Give each session its own worktree at the exact commit, leaving the user's checkout alone. A missing commit must be fetched there, possibly after an authorized push ([approval.md](approval.md)). Do not copy uncommitted work instead.
- **Brief:** use that host's paths and deliver the file or its text. Confirm release 2.0.0 is readable there, or include the matching rules and templates; otherwise do not delegate. Never copy preferences.
- **Review result:** returned as text; a copy of `review.md` there is not the record. Fetch it, check revision, commit and model, and record it in the coordinating repository ([run.md](run.md)) before closing the session or removing files.
- **Implementation result:** committed to the change's branch in the worktree and brought back through git (authorized push, or fetch). Progress notes return as text. Run the checks in [run.md](run.md) on the received commits.
- **Planner:** stays on the machine holding the coordinating repository.
- **Attempts:** each gets its own new directory for worktree, brief and result; creation fails if it exists, and it is registered with the host before launch. Never reuse one. After an interruption fetch a finished result before starting anything again.
- **Cleanup:** remove an attempt once its result is recorded. Keep a failed one until it has evidently stopped, its output and worktree changes and commits are checked, and the outcome is in its `ended` line. A retry need only wait for the evidence that it stopped.

## Rex

```sh
host=devbox; rev=4f2a9c1
attempt=shop-chg-012-review-2-$(date -u +%Y%m%dT%H%M%SZ)
job=.cache/change-flow/$attempt      # relative to home there
session=$(rex -S "$host" new "shop CHG-012" --json | jq -er '.session_id') || exit
# Register `start` with this host, session and directory now.
rex -S "$host" run -s "$session" --focus=false --wait -- sh -c "
  mkdir -p \"\$HOME/.cache/change-flow\" && mkdir \"\$HOME/$job\"" ||
  { rex -S "$host" kill "$session"; exit 1; }   # fails if the attempt exists
rex -S "$host" cp -s "$session" "$brief" ":$job/brief.md" || exit

# Errors if checkout or commit is missing.
created=$(rex -S "$host" run -s "$session" --label "review 2 of r3" --keep-open --focus=false --json -- sh -c "
  job=\"\$HOME/$job\"
  git -C \"\$HOME/code/shop\" worktree add --detach \"\$job/tree\" $rev && cd \"\$job/tree\" &&
  exec codex exec -m <reviewer-model> -c model_reasoning_effort=high -s read-only -o \"\$job/result.md\" - < \"\$job/brief.md\"") || exit
reviewer=$(printf '%s' "$created" | jq -er '.block_ids[0]')

rex -S "$host" wait -s "$session" "$reviewer" --for 20m --json &&
  rex -S "$host" cp -s "$session" ":$job/result.md" "/path/to/scratch/$attempt-result.md"
```

If creating the directory fails, the new session is closed: register the failure and do not run the cleanup, since the directory may belong to another attempt. Any later failure or timeout leaves the attempt in place. Clean up only when the reviewer has stopped or never started and its round or failure is recorded:

```sh
rex -S "$host" run -s "$session" --focus=false --wait -- sh -c "
  tree=\"\$HOME/$job/tree\"
  if [ -e \"\$tree\" ]; then git -C \"\$HOME/code/shop\" worktree remove \"\$tree\" || exit; fi
  rm -r \"\$HOME/$job\"" && rex -S "$host" kill "$session"
```

If `worktree remove` refuses over uncommitted changes, inspect them; do not default to `--force`. Always pass `-s` (your pane does not exist there) and `cd` inside the command: `-c` with a missing directory silently starts at home.

## herdr

There is no file copy. Create the tab with `--machine <label>`, `--workspace` and the `--cwd` of a worktree there, using IDs listed on that machine. Send the brief as text (`herdr --machine <label> agent prompt <name> "$(cat "$brief")" --wait`) and read with `agent read`. If output is cut off, have the agent write it to a file outside the worktree and copy it with the user's usual tool, such as `scp`.
