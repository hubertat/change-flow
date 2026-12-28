# Change Flow — Orchestrated cycles

Companion to `change-flow.md`, which still applies in full; its section 9 holds the rules for orchestration. Read this file before suggesting orchestration and before running it. The commands below are examples: the installed tool's help and its agent skill take precedence over them.

## Roles

| Role | Session | Writes |
| --- | --- | --- |
| Orchestrator | The session the user is talking to | User decisions and approvals in `review.md`; the `Approved` header line, `Status` from `Approved` onward, and `Deferred` or `Cancelled` when the user decides it (sections 3 and 6); review rounds returned as text, unchanged and attributed to the reviewer; the commits that hold its decisions and status changes; briefs outside the repository. Never reviews; plans only when it is also the planner. |
| Planner | Long-lived, or one run per round | `plan.md`, with `Status` up to `Ready for approval`; dispositions in `review.md`; plan commits. |
| Reviewer | A new session for every round, on a different model from the planner | One review round in `review.md`, left uncommitted, or returned as text. |
| Implementer | One per repository or step | Code, tests, progress in `implementation.md`. |
| Code reviewer (optional) | A new session, on a different model from the implementer | Findings returned as text. |

The orchestrator MAY act as planner itself. It then never reviews, and every reviewer runs a different model from it. The loop runs one session at a time per record file, so two sessions never write the same file at once (section 8).

After the user approves, the orchestrator records the decision, sets `Approved` and `Status: Approved`, and commits them to the default branch (section 2) before it starts an implementer. It sets and commits `Implementing` when the work starts and `Ready for acceptance` when the results are documented and checked. `Complete` follows the user's acceptance.

## Choosing the tool

Use the first one that is available, and name it in the suggestion:

| Order | Tool | Available when | Guide |
| --- | --- | --- | --- |
| 1 | Rex | The agent runs in a Rex terminal (`REX_BLOCK` is set), or the user works in Rex and `rex whoami --json` succeeds. | The `rex` skill, or `rex skill show` |
| 2 | herdr | The agent runs in a herdr pane (`test "${HERDR_ENV:-}" = 1`). Do not control herdr from outside it. | The `herdr` skill, or `herdr --skill` |
| 3 | Built-in subagents | The agent tool can start a subagent on a chosen model without the current conversation. In Claude Code: the Agent tool with a `model` override; never a fork, which inherits the conversation and the model. | The agent tool's documentation |
| 4 | Other | A headless agent command (`claude -p`, `codex exec`, or similar) run in a background shell. | The command's `--help` |

Rex and herdr come first because the user can watch each agent in its own tab or pane and interrupt it. Built-in subagents and background shells work, but the user sees only what the orchestrator reports. If the user names a different tool, use it.

## Choosing agents, models and effort

Section 9 of `change-flow.md` holds the policy. To apply it:

1. List the agent tools installed on the machine (`command -v codex claude vibe agy`, and any others the user mentions) and read the preferences in `AGENTS.md`.
2. Map each tool's models to tiers from its own model list and pricing: low (fast and cheap), mid, and high (the most capable and most expensive). Ask the user when a model's tier is unclear.
3. Propose one tool, model and effort for each role in the suggestion, and let the user confirm or change the list of tools.
4. Check the header or status line of each session for the model and effort that actually ran.

| Tool | Command | Model | Effort | Headless run | List models |
| --- | --- | --- | --- | --- | --- |
| Codex | `codex` | `-m <model>` | `-c model_reasoning_effort=<level>`, or `/model` in a session | `codex exec … - < brief` | `/model` in a session |
| Claude Code | `claude` | `--model <model>` | `--effort <level>` | `claude -p … < brief` | `/model` in a session |
| Mistral Vibe | `vibe` | `--model <alias>` | `--thinking <level>` | `vibe --prompt-file brief` | `vibe config schema`, `active_model` in its config |
| Antigravity CLI | `agy` | `--model <model>` | `--effort <level>` | `agy -p "…"` | `agy models` |

Other agent tools work the same way. Read their `--help` for the flags. A tool that cannot set the model or effort per session runs with its configured default; say so in the suggestion.

Effort names differ between tools. Map "low", "medium" and "high" in section 9 to the nearest level the tool offers, and keep its extreme levels (`xhigh`, `max`) for reviews of hard plans, never for coding.

### Permissions for headless runs

A headless run cannot ask for approval: an action it is not allowed to take is denied, and the run may still exit with status 0. Give each session the narrowest permissions that cover its role. A reviewer writes `review.md` and does not commit; a planner also commits; an implementer also runs the repository's checks.

| Tool | Write files | Also commit |
| --- | --- | --- |
| Codex | `-s workspace-write`, which keeps `.git` read-only | add `--add-dir "$(git rev-parse --path-format=absolute --git-common-dir)"` |
| Claude Code | `--permission-mode acceptEdits` | add `--allowedTools "Bash(git add *)" "Bash(git commit *)"` |
| Mistral Vibe | `--approval-policy accept-edits` | `--approval-policy smart-approve`, which lets Vibe judge which commands are safe |
| Antigravity CLI | `--mode accept-edits` (not tested) | Not tested; let the orchestrator commit |

- Allow an implementer the check commands it needs in the same way, such as `"Bash(npm test *)"` in Claude Code.
- If a session cannot commit, have it leave its files uncommitted and say so in its brief. The orchestrator checks them and commits them unchanged.
- Do not use flags that skip all approvals or the sandbox, such as `--dangerously-skip-permissions`, unless the user agrees to them for that session.

## Suggesting it

Suggest orchestration in one short message. Name what will run, where, with which tools, models and effort, for how long, and when it stops. For example:

> CHG-012 r1 is committed as 4f2a9c1 and ready for review. I can run the review loop in Rex. I found Codex, Claude Code, Vibe and agy installed and propose:
> - Reviewer: Codex, <mid-to-high model>, high effort; a new session every round, in a pane beside the planner in one background tab.
> - Planner: Claude Code, <mid-to-high model>, medium effort; records dispositions and commits each revision.
> - Implementation, after approval: Claude Code, <mid model>, medium effort.
>
> I'll stop when no blocking finding remains, after four review rounds, or if the findings stop decreasing, and come back to you with the approval request. A round takes about 5 to 10 minutes. Shall I start with these tools, or would you change them or launch the reviewer yourself?

Start only after the user clearly says so, then repeat the agreed scope and tools in one line as you start. A reply that only discusses the plan is not consent.

## Briefs

Write each brief to a file outside the repository, for example the agent tool's scratch directory. Pass it on standard input to a headless run, or prompt an interactive agent with "Read and carry out the task in <path>". A brief names:

- the role, and the sections of `change-flow.md` to read for it ("How to read this");
- the change ID, its folder, the plan revision and the commit that holds it, and the round number for a reviewer;
- the agent tool, model and effort the session should be running, so it can report what actually ran;
- what it writes and where, and what it must not touch: other roles' files, `input.md`, the plans (for a reviewer), pushing, merging, approving;
- how to finish: a last message that lists changed files and gives a one-line outcome, such as "Round 2: 1 blocking, 3 minor findings".

Per role:

- **Reviewer:** work only from the committed revision, `input.md` when present, the codebase and the specification. Report defects that would cause wrong behavior, a guessed decision or an acceptance criterion that cannot be checked; mark each finding blocking or not. Write the round into `review.md` and do not commit it.
- **Planner, after a round:** record a disposition for every finding of the round, revise the plan, and commit the plan and `review.md` together. A material change makes a new revision, which needs its own review round, even when it only addresses nonblocking findings; defer those, or fix them with clarifications, when they are not worth another round. Fix findings by simplifying or deleting wording before adding mechanism; a finding caused by wording added in the last revision is usually fixed by removing that wording.
- **Implementer:** the approved revision set, its commit and scope, the acceptance criteria to verify, and the repository's required checks.

## Arranging tabs and panes

In Rex and herdr, arrange the sessions so that the user can follow them at a glance:

- Open new tabs in the background for the sessions you start. Do not split the user's own tab or take its focus. The suggestion names this layout, so the user's agreement covers it, even where the tool's skill asks for an explicit request before opening a tab.
- There is no fixed limit on tabs, but keep the number low. Use several panes inside one tab, and open another tab when the panes become too small to read or the work belongs to another group.
- Group panes by task: usually one tab per change, or one per phase or repository when a change runs many sessions. Use another grouping when it is easier to follow. Start the tab's name with the repository and change ID, and label each pane with its role and round or step, and the revision it works on, such as `shop CHG-012` with `planner` and `review 2 of r3`. In a tab shared by several changes, put the repository and change ID in the pane labels. Labels help people and narrow a search; they do not prove which repository a session belongs to.
- Start the next reviewer in a new pane of the same tab.

## Closing sessions

This applies to every tool, including built-in subagents and background shells:

- Close a session when it is no longer needed: its result is checked, its output is read, and no further work is planned for it. Close its pane or tab with it. End a subagent or background command that is still running through the tool that started it.
- Keep a session open if it can be reused soon, such as a planner between review rounds or an implementer waiting for code review findings. A reviewer is never reused.
- At the end of every phase, and whenever the cycle stops, list the sessions that are still open for the change and close the ones without a planned next task. Tell the user about any you keep, and why.
- Close only what you opened, or took over when resuming an interrupted cycle. Close by the ID returned at the start or held in the register, never by a label match. If a session holds unfinished work or a question for the user, report it before closing it.

## Session register

Keep one small local file per change, in the git directory of the coordinating repository. It is shared by the repository's worktrees, is never committed, and cannot be mixed up with another repository's change of the same ID:

```sh
dir="$(git rev-parse --path-format=absolute --git-common-dir)/change-flow"; mkdir -p "$dir"
# time, event, task, revision @ commit, tool and model, host, directory, place, process, conversation
printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" start "review 2" "r3 @ 4f2a9c1" "codex <model>" \
  "$(hostname)" "$repo" - - - >> "$dir/CHG-012.tsv"
```

- Only the orchestrator writes it, by appending lines. Its first line is about itself, so that another orchestrator can be recognized, and its task names the agreed limit on review rounds, such as `orchestrator, 4 rounds`. Append a new line when the user changes the limit.
- Append `start` before launching a session, `running` once its IDs are known, and `ended` once it has stopped, with the outcome in place of the IDs. A `start` without a `running` line means that a session may exist: look for it.
- *Host* is the machine that runs the session, not the one that runs the orchestrator. For a remote session, add how to reach it, such as `devbox (rex -S devbox)` or `devbox (herdr --machine devbox)`; for a cloud session, name the service. *Directory* and *process* are the ones on that host.
- *Place* is the Rex block ID, the herdr pane ID, or the subagent or background task ID. *Process* is the PID with its start time (`ps -o lstart= -p <pid>`, run on the session's host), because PIDs are reused. *Conversation* is the agent tool's session name or ID. Write `-` for what is unknown.
- It only helps to find sessions. Status, findings and decisions stay in the change record, and what a tool reports now outranks the register.
- Delete the file when the cycle is over and every session in it has ended.

## Resuming an interrupted cycle

A cycle can be cut off by a crash, a restart, a usage limit or a closed conversation. The change record and git hold what is done; the register, and the tabs and panes, show what was running.

1. **Read the record.** `Status`, `Revision` and `Approved` in `plan.md`, the last round and its dispositions in `review.md`, `implementation.md`, `git log` and `git status`. Uncommitted record files are usually the work of the session that was cut off.
2. **Find the sessions** in the register, then search the labels for any it misses, as shown for each tool below.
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
| Finished | Run the "Checks after every run". Record a round returned as text only if it is not in `review.md` yet ("Recording a round returned as text"). Then keep or close it. |
| Stopped before finishing, with evidence | Planner or implementer: resume its conversation, or brief a new session to continue from the record and the uncommitted work. Reviewer: resume it only to finish the same round; otherwise remove its incomplete, uncommitted round and let the next table decide about a new reviewer. |
| Not found, or no evidence that it stopped | Treat it as still writing. Do not replace it, and do not edit or remove its output. Look for it as below, then ask the user. |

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

To make a conversation easy to resume, give it the same name as its labels where the tool allows it:

| Tool | Name or ID at start | Resume |
| --- | --- | --- |
| Claude Code | `--name "CHG-012 planner"` | `claude --resume "CHG-012 planner"`, with `-p` for a headless run |
| Codex | Assigned by Codex | `codex resume`, or `codex exec resume <id>` for a headless run |
| Mistral Vibe | `--session-id <uuid>` | `vibe --resume <uuid>` |
| Antigravity CLI | Assigned by the tool | `agy --conversation <id>` |

## Rex

```sh
repo=$(git rev-parse --show-toplevel)
brief=/path/to/scratch/chg-012-review-2.md

# One background tab for the change, opened by a planner that is kept across rounds.
created=$(rex window new "$(basename "$repo") CHG-012" -c "$repo" --focus=false --json \
  -- claude --name "CHG-012 planner" --model <planner-model> --effort <level>) || exit
planner=$(printf '%s' "$created" | jq -er '.block_ids[0]')
window=$(printf '%s' "$created" | jq -er '.window_id')
rex block rename "$planner" planner

# A one-shot reviewer in a pane beside it, which stays open after it finishes.
created=$(rex split -b "$planner" --split=right --label "review 2 of r3" -c "$repo" --keep-open --focus=false --json \
  -- sh -c "exec codex exec -m <reviewer-model> -c model_reasoning_effort=high -s workspace-write - < '$brief'") || exit
reviewer=$(printf '%s' "$created" | jq -er '.block_ids[0]')

rex wait "$reviewer" --for 20m --json            # returns the agent's exit status
rex capture -b "$reviewer" --trim | tail -n 80   # read its last output
rex block close "$reviewer"                      # once the round is checked
rex window close "$window"                       # once no session in the tab is needed
```

- Headless runs (`codex exec`, `claude -p`) suit reviewers, which must be fresh every round, and planner rounds that work from the record alone. Pass the permissions the role needs ("Permissions for headless runs").
- A planner that should keep its context across rounds runs interactively, as above. Capture its pane to confirm the agent is waiting for input, then `rex send -b "$planner" "Read and carry out the task in <path>"` and `rex send-key -b "$planner" enter`. When no planner session is kept, the first reviewer opens the tab with `rex window new`.
- A wait that runs out says nothing about the result. Check the process with `rex block call -b "$reviewer" process`, and capture the pane, before deciding anything.
- The example is for this machine. For another host, follow "Running sessions on another machine"; adding `-S <host>` to it is not enough, because its paths are local.
- Register the block ID, and `.child.pid` from `rex block call -b "$block" process`.
- To find a change's sessions after an interruption, use the registered block IDs, then search the labels for others. The search can match another repository: check `.child.cwd` in the `process` result. A finished pane no longer reports its directory, so if it is not registered, its output has to show the repository and revision. Without `SESSION`, `rex session inspect` covers your own Rex session; `rex ls --json` lists the others.

  ```sh
  rex session inspect --json | jq -r '.windows[] | .label as $tab | .layers[].blocks[]
    | select("\($tab) \(.label)" | contains("CHG-012")) | [$tab, .label, .block_id] | @tsv'
  rex block call -b "$block" process          # running program and its cwd, or last_exit
  rex block call -b "$block" program_status   # for agents that report it: idle, working, done
  ```

- Panes and their programs keep running when the Rex app or the orchestrator's conversation closes. After a restart of the Rex server or the machine, Rex restores the tabs, panes and labels. An interactive Claude Code session comes back in its own conversation if `rex skill setup` installed the hook. Most other agents, including Codex, and all headless runs come back as a plain shell: they have stopped. Rex ends a pane's program when the pane is closed, but confirm it with the registered process when a pane is missing.
- A pane opened with `--keep-open` accepts no input after its program exits, so it cannot be reused.
- Closing a tab's last pane closes the tab. To replace the only pane, open the new one first.

## herdr

```sh
brief=/path/to/scratch/chg-012-review-2.md

# One background tab for the change, opened by a planner that is kept across rounds.
created=$(herdr tab create --workspace "$HERDR_WORKSPACE_ID" --label "$(basename "$PWD") CHG-012" --cwd "$PWD" --no-focus) || exit
tab=$(printf '%s' "$created" | jq -er '.result.tab.tab_id')
planner=$(printf '%s' "$created" | jq -er '.result.root_pane.pane_id')
herdr pane rename "$planner" planner
herdr agent start chg012-planner --kind claude --pane "$planner" -- --name "CHG-012 planner" --model <planner-model> --effort <level>

# A reviewer in a pane beside it.
reviewer=$(herdr pane split "$planner" --direction right --cwd "$PWD" --no-focus | jq -er '.result.pane.pane_id')
herdr pane rename "$reviewer" "review 2 of r3"
herdr agent start chg012-review-2 --kind codex --pane "$reviewer" -- -m <reviewer-model> -c model_reasoning_effort=high
herdr agent prompt chg012-review-2 "Read and carry out the task in $brief" --wait --timeout 1200000
herdr agent read chg012-review-2 --source recent-unwrapped --lines 120
herdr pane close "$reviewer"                  # once the round is checked
herdr tab close "$tab"                        # once no session in the tab is needed
```

- Start a new agent for every review round, with a name that includes the round. Do not reuse a reviewer from an earlier round.
- The example is for this machine. For another one, follow "Running sessions on another machine"; adding `--machine <label>` to it is not enough, because its paths, IDs and `--current` are local.
- To find a change's sessions after an interruption, run `herdr tab list`, `herdr pane list` and `herdr agent list`, and start from the registered pane IDs. Matches on the change ID in labels and agent names can come from another repository, so check the pane's `cwd`. `herdr agent get <name>` gives the state, and `herdr pane process-info --pane <id>` the processes to register. After a server restart, herdr resumes supported agents in their conversations by default (`resume_agents_on_restore`), if their herdr integration is installed (`herdr integration status`).
- A `blocked` state means the agent is showing a question or an approval prompt. Read it. Answer only prompts that are clearly inside what the user authorized, and ask the user about anything else.
- `agent_not_ready` at startup usually means an update or folder-trust dialog. Read the pane before prompting.
- A timeout or `agent_prompt_stalled` does not prove that the prompt was lost. Read the pane before sending it again.
- `herdr agent start --kind` accepts only the agent kinds herdr recognizes; `herdr agent` lists them. Mistral Vibe is not among them at the time of writing. Run such a tool as an ordinary command in its own pane, preferably headless (`herdr pane run "$pane" "vibe --prompt-file $brief"`), and follow it with `herdr pane wait-output` and `herdr pane read`. herdr reports no agent state for it.

## Running sessions on another machine

Use another machine only when the user names it or agrees to it in the suggestion, including what is copied there. Its files, tools, logins and paths are its own, so nothing from the local examples carries over:

- **Checkout.** Find the repository on that host and compare its remote URL. Give each session its own worktree at the exact commit, so that the user's checkout there stays as it is. If the commit is missing, it has to be fetched on that host, which may need a push first: section 6 applies. Do not copy uncommitted work instead.
- **Brief.** Write it with the paths of that host, and deliver it: copy the file, or send its text as the prompt. A local path means nothing there.
- **Result of a review.** The reviewer returns its round as text and does not write `review.md`, since a copy on that host is not the change record. The orchestrator fetches the text, checks the revision, commit and model it names, and adds it unchanged to `review.md` in the coordinating repository ("Recording a round returned as text"), before it closes the session or removes any files there.
- **Result of an implementation.** The implementer commits to the change's branch in its worktree. The commits come back through git, by a push the user has authorized or a fetch from that host. Its progress notes come back as text, as for a reviewer. Run the checks after every run on the commits you received.
- **Planner.** Keep it on the machine that holds the coordinating repository.
- **Attempts.** Give every attempt its own new directory for the worktree, brief and result, and never reuse one for a retry. Before launching, register the host and that directory in the `start` line. After an interruption, fetch a finished result before starting anything again.
- **Cleanup.** Remove an attempt's worktree and files once its result is in the record. Keep a failed attempt until there is evidence that it stopped, its output and any changes or commits in its worktree have been checked, and the outcome is in its `ended` line; then remove it too. A retry does not have to wait for the removal, only for the evidence that the earlier attempt stopped.

Rex, with a reviewer on `devbox`:

```sh
host=devbox; rev=4f2a9c1
attempt=shop-chg-012-review-2-$(date -u +%Y%m%dT%H%M%SZ)   # new for every attempt, also a retry
job=.cache/change-flow/$attempt                            # relative to the home directory there
# Register `start` with this host and directory now.
session=$(rex -S "$host" new "shop CHG-012" --json | jq -er '.session_id') || exit

rex -S "$host" run -s "$session" --focus=false --wait -- sh -c "mkdir -p \"\$HOME/$job\"" || exit
rex -S "$host" cp -s "$session" "$brief" ":$job/brief.md" || exit

# Stops with an error if the checkout or the commit is missing there.
created=$(rex -S "$host" run -s "$session" --label "review 2 of r3" --keep-open --focus=false --json -- sh -c "
  job=\"\$HOME/$job\"
  git -C \"\$HOME/code/shop\" worktree add --detach \"\$job/tree\" $rev && cd \"\$job/tree\" &&
  exec codex exec -m <reviewer-model> -c model_reasoning_effort=high -s read-only -o \"\$job/result.md\" - < \"\$job/brief.md\"") || exit
reviewer=$(printf '%s' "$created" | jq -er '.block_ids[0]')

rex -S "$host" wait -s "$session" "$reviewer" --for 20m --json &&
  rex -S "$host" cp -s "$session" ":$job/result.md" "/path/to/scratch/$attempt-result.md"

# Once the round is recorded, or a failed attempt is accounted for:
rex -S "$host" run -s "$session" --focus=false --wait -- sh -c "
  git -C \"\$HOME/code/shop\" worktree remove \"\$HOME/$job/tree\" && rm -r \"\$HOME/$job\""
```

`git worktree remove` refuses when the worktree has uncommitted changes. Look at them before deciding; do not add `--force` by default.

Always pass `-s`, since your own pane does not exist on that host, and change directory inside the command: `-c` with a missing directory starts in the home directory without an error.

herdr has no file copy. Create the tab with `--machine <label>`, `--workspace` and the `--cwd` of a worktree on that machine, using IDs listed there. Send the brief as text (`herdr --machine <label> agent prompt <name> "$(cat "$brief")" --wait`), and read the result with `agent read`. If the output is cut off, ask the agent to write it to a file outside the worktree and copy that with the user's usual tool, such as `scp`.

## Built-in subagents and other tools

- Claude Code: launch the reviewer with the Agent tool, giving the brief as its prompt and a `model` other than the planner's. Do not use a fork for a reviewer, since a fork inherits the planning conversation and the model.
- A headless command in a background shell: send its final message to a file outside the repository, for example `codex exec -o <file>`, and wait for the process to exit rather than polling. Register its host, PID and start time: it can outlive your conversation.
- In the suggestion, tell the user that these agents run out of sight and that you will report each round.

## Checks after every run

Trust the repository, not the agent's last message:

- `git status --short` and `git log -1` show the expected files and commits, and nothing else. A missing file or commit often means that a permission was denied.
- `review.md` holds the new round, naming the right revision, commit and reviewer model.
- The tool, model and effort that actually ran are the intended ones. Some agent tools switch to another model near a usage limit, and the change shows only in their header or status line. Record the model that ran. A round that ran on the planner's model does not count.
- After a failed or partial run, do not launch the next session until the state is understood. Never launch a reviewer on an edit that failed or a revision that is not committed.

## Recording a round returned as text

This applies to every reviewer that returns its round instead of writing it: remote sessions, subagents and headless runs. A round must be recorded only once, also when the orchestrator was interrupted between recording it and cleaning up.

1. Assign the round number before launching, name it in the brief and the register, and have the reviewer use it in its finding IDs (`R2-F1`). A retry of an attempt that left no complete round keeps the number.
2. Before adding a result, look in `review.md`, including uncommitted changes, for a round with that number:
   - **None:** add the result.
   - **Same revision, commit, reviewer and findings:** it is already recorded, even if dispositions were added since. Do not add it again.
   - **Same review, but cut off:** complete it from the result, and keep any dispositions.
   - **A different review:** do not overwrite or renumber anything. Ask the user.
3. Append `ended` to the register with the outcome `recorded as round 2`, then clean up. If that line is missing, repeat step 2 rather than assuming either way.

The same revision and commit alone do not make a duplicate: a revision can be reviewed again on purpose, under a new number. Each round number counts once towards the limit on review rounds.

## Stopping

Whenever the cycle stops, clean up as "Closing sessions" describes.

- The current revision set has a completed review round or a recorded waiver, and no blocking review finding and no blocking open topic remains, or the remaining ones fall outside an explicitly proposed partial scope: the planner sets `Ready for approval`, and the orchestrator presents the approval request (section 6). Blocking user-owned questions go to the user first.
- Not converging, or the agreed round limit reached: stop and ask the user, as section 9 describes.
- A usage limit: report it with the reset time and wait. Do not switch to another model without telling the user.
- The user says stop: start nothing new, and report where each session stands before closing it.
