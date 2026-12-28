# Change Flow — Sessions on another machine

Companion to `change-flow.md` and `orchestration.md`, which still apply in full. Section numbers refer to `change-flow.md`. Read this file before proposing or running a planner, reviewer or implementer session on another machine.

## Rules

Use another machine only when the user names it or agrees to it in the suggestion, including what is copied there. Its files, tools, logins and paths are its own, so nothing from the local examples carries over:

- **Checkout.** Find the repository on that host and compare its remote URL. Give each session its own worktree at the exact commit, so that the user's checkout there stays as it is. If the commit is missing, it has to be fetched on that host, which may need a push first: section 6 applies. Do not copy uncommitted work instead.
- **Brief.** Write it with the paths of that host, and deliver it: copy the file, or send its text as the prompt. A local path means nothing there.
- **Result of a review.** The reviewer returns its round as text and does not write `review.md`, since a copy on that host is not the change record. The orchestrator fetches the text, checks the revision, commit and model it names, and adds it unchanged to `review.md` in the coordinating repository ("Recording a round returned as text" in `orchestration.md`), before it closes the session or removes any files there.
- **Result of an implementation.** The implementer commits to the change's branch in its worktree. The commits come back through git, by a push the user has authorized or a fetch from that host. Its progress notes come back as text, as for a reviewer. Run the "Checks after every run" in `orchestration.md` on the commits you received.
- **Planner.** Keep it on the machine that holds the coordinating repository.
- **Attempts.** Give every attempt its own new directory for the worktree, brief and result, and never reuse one for a retry. Create it so that an existing one is an error, and register it with the host before launching. After an interruption, fetch a finished result before starting anything again.
- **Cleanup.** Remove an attempt's worktree and files once its result is in the record. Keep a failed attempt until there is evidence that it stopped, its output and any changes or commits in its worktree have been checked, and the outcome is in its `ended` line; then remove it too. A retry does not have to wait for the removal, only for the evidence that the earlier attempt stopped.

## Rex

With a reviewer on `devbox`:

```sh
host=devbox; rev=4f2a9c1
attempt=shop-chg-012-review-2-$(date -u +%Y%m%dT%H%M%SZ)
job=.cache/change-flow/$attempt      # relative to the home directory there
session=$(rex -S "$host" new "shop CHG-012" --json | jq -er '.session_id') || exit
# Register `start` with this host, session and directory now.
rex -S "$host" run -s "$session" --focus=false --wait -- sh -c "
  mkdir -p \"\$HOME/.cache/change-flow\" && mkdir \"\$HOME/$job\"" ||
  { rex -S "$host" kill "$session"; exit 1; }   # fails if the attempt exists
rex -S "$host" cp -s "$session" "$brief" ":$job/brief.md" || exit

# Stops with an error if the checkout or the commit is missing there.
created=$(rex -S "$host" run -s "$session" --label "review 2 of r3" --keep-open --focus=false --json -- sh -c "
  job=\"\$HOME/$job\"
  git -C \"\$HOME/code/shop\" worktree add --detach \"\$job/tree\" $rev && cd \"\$job/tree\" &&
  exec codex exec -m <reviewer-model> -c model_reasoning_effort=high -s read-only -o \"\$job/result.md\" - < \"\$job/brief.md\"") || exit
reviewer=$(printf '%s' "$created" | jq -er '.block_ids[0]')

rex -S "$host" wait -s "$session" "$reviewer" --for 20m --json &&
  rex -S "$host" cp -s "$session" ":$job/result.md" "/path/to/scratch/$attempt-result.md"
```

If creating the directory fails, the example closes the new session; register the failure and do not run the cleanup below, since the directory can belong to another attempt. Any later failure or a timeout leaves the attempt as it is. Clean up separately, only when the reviewer has stopped or never started, and its round is in `review.md` or its failure is in the register:

```sh
rex -S "$host" run -s "$session" --focus=false --wait -- sh -c "
  tree=\"\$HOME/$job/tree\"
  if [ -e \"\$tree\" ]; then git -C \"\$HOME/code/shop\" worktree remove \"\$tree\" || exit; fi
  rm -r \"\$HOME/$job\"" && rex -S "$host" kill "$session"
```

If `git worktree remove` refuses because of uncommitted changes, look at them first; do not add `--force` by default.

Always pass `-s`, since your own pane does not exist on that host, and change directory inside the command: `-c` with a missing directory starts in the home directory without an error.

## herdr

herdr has no file copy. Create the tab with `--machine <label>`, `--workspace` and the `--cwd` of a worktree on that machine, using IDs listed there. Send the brief as text (`herdr --machine <label> agent prompt <name> "$(cat "$brief")" --wait`), and read the result with `agent read`. If the output is cut off, ask the agent to write it to a file outside the worktree and copy that with the user's usual tool, such as `scp`.
