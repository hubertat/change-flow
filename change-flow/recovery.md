# Change Flow — Resuming an interrupted cycle

Companion to `change-flow.md` and `orchestration.md`, which still apply in full. Section numbers refer to `change-flow.md`. Read this file when an orchestrated cycle was interrupted, before starting, taking over or closing any session. The session register it uses is described in `orchestration.md`.

## Steps

A cycle can be cut off by a crash, a restart, a usage limit or a closed conversation. The change record and git hold what is done; the register, and the tabs and panes, show what was running.

1. **Read the record.** `Status`, `Revision` and `Approved` in `plan.md`, the last round and its dispositions in `review.md`, `implementation.md`, `git log` and `git status`. Uncommitted record files are usually the work of the session that was cut off.
2. **Find the sessions** in the register, then search the labels for any it misses, as shown in "Finding sessions" below.
3. **Verify that each one belongs to this cycle** before touching it. Its directory must be a worktree of the coordinating repository or of a repository participating in the change (compare `git rev-parse --path-format=absolute --git-common-dir`; on another host, compare the remote URL instead), and its task and revision must match the register, or its brief or output when it is not registered. Change IDs repeat across repositories, so a matching label is not enough. Leave alone what you cannot verify, and mention it to the user.
4. **Tell the user** in one message what is done, which sessions you found and in what state, and the next step. In a new conversation, ask whether to continue, since consent does not carry over (section 9). If another orchestrator's session is still running, ask which one continues: two must not run the same cycle. The user's agreement lets you take over the sessions you listed.
5. **Check that the change is active.** For these statuses, do not resume or start any work, whatever the tables below say:
   - `Cancelled` or `Complete`: only clean up. Check and close the sessions that have stopped or are idle, ask the user before ending one that is still working, report uncommitted work, and delete the register once every session has ended.
   - `Deferred`: clean up in the same way, but keep the register, which holds the round limit, and leave the change paused. Continue only when the user asks to take it up again; the status is then restored and committed by the role that owns it:
     - No approval covers the current revision set: the planner sets `Draft`, or `Ready for approval` when its conditions are met.
     - A recorded approval covers it: the orchestrator sets `Approved` when `implementation.md` and the branch show no work yet, `Implementing` when they do, or `Ready for acceptance` when the results are documented and checked. This restores the earlier state and needs no new approval, unless the user changed the scope.
6. **Settle each session** before starting a new one:

| Session | Action |
| --- | --- |
| Still working | Wait for it. Do not start a second session for the same task. |
| Waiting for input | Read its output. If its task is done, check the result; if not, tell it to continue from the current files. |
| Finished | Run the "Checks after every run" in `orchestration.md`. Record a round returned as text only if it is not in `review.md` yet ("Recording a round returned as text" in `orchestration.md`). Then keep or close it. |
| Stopped before finishing, with evidence | Planner or implementer: resume its conversation, or brief a new session to continue from the record and the uncommitted work. Reviewer: resume it only to finish the same round; otherwise remove its incomplete, uncommitted round and let the next table decide about a new reviewer. |
| Not found, or no evidence that it stopped | Treat it as still writing. Do not replace it, and do not edit or remove its output. Look for it as described under the table, then ask the user. |

A session that cannot be found has not necessarily stopped: headless runs can outlive the conversation that launched them. Any of these is evidence that it stopped:

- its tool says so: an exit status in Rex, a herdr pane back at its shell prompt, or a subagent or background task reported as finished;
- on the host that ran it, its registered process is gone, or that PID now has a different start time;
- that host has restarted since the session started, and the tool did not resume it;
- the user confirms it.

Check processes only on the registered host. A PID that is missing on this machine says nothing about a session on another one, and neither does a host that cannot be reached or a line without a host. If you cannot run commands there, rely on the tool's own exit report or ask the user.

Silence, a missing label, an old timestamp and an unchanged file are not evidence. Without a registered process, list the agent processes working in the repository on the session's host and ask the user about any you cannot account for; they may be the user's own sessions, so never stop them yourself. Repeat this for each worktree and participating repository:

```sh
for pid in $(pgrep -f 'codex|claude|vibe|agy'); do
  lsof -a -d cwd -p "$pid" -Fn 2>/dev/null | grep -qF "n$repo" && ps -o pid=,lstart=,command= -p "$pid"
done
```

Then continue with the first row that matches the record:

| Record | Next step |
| --- | --- |
| `Cancelled`, `Complete` or `Deferred` | None: clean up only, as in step 5 |
| `Approved` or `Implementing`, for the current revision set or its approved part | Implementer continues from `implementation.md` and the branch |
| `Ready for acceptance` | Acceptance request |
| Last round has findings without dispositions | Planner handles the round |
| Current plan text not committed | Planner finishes and commits the revision |
| No completed independent round on the current revision set, no recorded waiver for it, and the limit on review rounds is used up | Do not start a reviewer. Ask the user, with the options of section 9: simplify and review again, waive the review, or allow more rounds |
| The same, with rounds left | Start the reviewer, even if every earlier finding has a disposition |
| Blocking findings or topics left | Planner revises, or the user decides |
| Otherwise | Approval request |

Never discard uncommitted work whose origin is unclear; ask the user. Write briefs again if the scratch directory is gone. The limit on review rounds is the last one in the register, or four when none is recorded. Every completed round in `review.md` counts towards it, also those from before the interruption; an incomplete round that was removed does not.

## Finding sessions

For a session on another machine, run these on its host (`remote-sessions.md`).

### Rex

- To find a change's sessions, use the registered block IDs, then search the labels for others. The search can match another repository: check `.child.cwd` in the `process` result. A finished pane no longer reports its directory, so if it is not registered, its output has to show the repository and revision. Without `SESSION`, `rex session inspect` covers your own Rex session; `rex ls --json` lists the others.

  ```sh
  rex session inspect --json | jq -r '.windows[] | .label as $tab | .layers[].blocks[]
    | select("\($tab) \(.label)" | contains("CHG-012")) | [$tab, .label, .block_id] | @tsv'
  rex block call -b "$block" process          # running program and its cwd, or last_exit
  rex block call -b "$block" program_status   # for agents that report it: idle, working, done
  ```

- Panes and their programs keep running when the Rex app or the orchestrator's conversation closes. After a restart of the Rex server or the machine, Rex restores the tabs, panes and labels. An interactive Claude Code session comes back in its own conversation if `rex skill setup` installed the hook. Most other agents, including Codex, and all headless runs come back as a plain shell: they have stopped. Rex ends a pane's program when the pane is closed, but confirm it with the registered process when a pane is missing.

### herdr

- To find a change's sessions, run `herdr tab list`, `herdr pane list` and `herdr agent list`, and start from the registered pane IDs. Matches on the change ID in labels and agent names can come from another repository, so check the pane's `cwd`. `herdr agent get <name>` gives the state, and `herdr pane process-info --pane <id>` the processes to register. After a server restart, herdr resumes supported agents in their conversations by default (`resume_agents_on_restore`), if their herdr integration is installed (`herdr integration status`).
