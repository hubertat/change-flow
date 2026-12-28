# Resuming an interrupted cycle

Load before starting, taking over or closing any session after a crash, restart, usage limit or closed conversation, with [run.md](run.md) and the relevant adapters ([rex.md](rex.md), [herdr.md](herdr.md), [builtin.md](builtin.md), [headless.md](headless.md), [remote-sessions.md](remote-sessions.md)). Git and the record show what is done; register and panes show what ran.

## Steps

1. **Read the record:** `Status`, `Revision`, `Approved`, last round and dispositions, `implementation.md`, `git log`, `git status`. Uncommitted record files are usually the cut-off session's work.
2. **Find sessions** in the register, then by label for any it misses (adapter's "Finding sessions"; run on the session's host).
3. **Verify ownership** before touching one. Its directory is a worktree of the coordinating or a participating repository (compare `git rev-parse --path-format=absolute --git-common-dir`; on another host, the remote URL), and task and revision match the register, or its brief or output if unregistered. Change IDs repeat across repositories, so a label is not enough. Leave unverified ones alone and mention them.
4. **Tell the user** in one message what is done, the sessions and their states, and the next step. In a new conversation ask whether to continue; consent does not carry over. If another orchestrator is running, ask which continues. Agreement lets you take over the listed sessions.
5. **Check the change is active:**
   - `Cancelled` or `Complete`: clean up only. Close stopped or idle sessions, ask before ending a working one, report uncommitted work, delete the register once all have ended.
   - `Deferred`: the same, but keep the register (it holds the limit) and leave it paused. When the user takes it up again, the owning role restores and commits the status. Without approval of the current set: planner sets `Draft`, or `Ready for approval` if met. With it: orchestrator sets `Approved` (no work yet), `Implementing` (work in `implementation.md` or the branch) or `Ready for acceptance` (results documented and checked). No new approval unless scope changed.
6. **Settle each session** before starting another:

| Session | Action |
| --- | --- |
| Still working | Wait; no second session for the task |
| Waiting for input | Read it. Task done: check the result. Else tell it to continue from current files |
| Finished | Run checks and record a returned round only if absent ([run.md](run.md)); keep or close |
| Stopped unfinished, with evidence | Planner or implementer: resume its conversation, or brief a new one from record and uncommitted work. Reviewer: resume only to finish the same round, else remove its incomplete uncommitted round |
| Not found, or no evidence of stopping | Treat as still writing: no replacement, no editing or removing its output. Search, then ask the user |

## Evidence that a session stopped

- Its tool says so (Rex exit status, herdr pane at shell prompt, task reported finished).
- On its host, the registered process is gone or the PID has another start time.
- That host restarted after the session began and the tool did not resume it.
- The user confirms it.

Check processes only on the registered host; a missing local PID, an unreachable host or a line without a host proves nothing. Without command access rely on the tool's exit report or ask. Silence, a missing label, an old timestamp and an unchanged file are not evidence.

Without a registered process, list agent processes in each worktree and participating repository on that host, and ask about any you cannot explain. They may be the user's own; never stop them yourself.

```sh
for pid in $(pgrep -f 'codex|claude|vibe|agy'); do
  lsof -a -d cwd -p "$pid" -Fn 2>/dev/null | grep -qF "n$repo" && ps -o pid=,lstart=,command= -p "$pid"
done
```

## Round limit and terms

The limit is the last one in the register. Never reset the count. Every completed round in `review.md` counts, including those before the interruption; a removed incomplete round does not, and its retry keeps the number.

A cycle begun before release 2.0.0 (register without a release) keeps its original terms: its recorded limit, or four if none, and its stopping rules. A 2.0.0 cycle without a recorded limit uses three. If you cannot tell which applies, ask.

## Next step

Take the first matching row:

| Record | Next step |
| --- | --- |
| `Cancelled`, `Complete`, `Deferred` | Clean up only (step 5) |
| `Approved` or `Implementing`, approval covers the current set or approved part | Implementer continues from `implementation.md` and the branch |
| `Ready for acceptance` | Acceptance request |
| Last round has findings without dispositions | Planner handles the round |
| Current plan text uncommitted | Planner finishes and commits |
| Current set unreviewed and unwaived, limit used up or a convergence pause met ([review.md](review.md)) | No reviewer; ask the user: simplify, explicitly extend, or waive review for identified revisions (a waiver clears no blocker and authorizes no implementation) |
| Current set unreviewed and unwaived otherwise | Start the reviewer, even if earlier findings all have dispositions |
| Blocking findings or topics remain | Planner revises or the user decides, within the limit |
| Otherwise | Approval request |

Never discard uncommitted work of unclear origin; ask. Rewrite briefs if the scratch directory is gone.
