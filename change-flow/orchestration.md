# Change Flow — Orchestrated cycles

Companion to `change-flow.md`, which still applies in full; its section 9 holds the rules for orchestration. Read this file before suggesting orchestration and before running it. Two further files are read only when needed: `recovery.md` when a cycle was interrupted, and `remote-sessions.md` before proposing or running a session on another machine. The commands below are examples: the installed tool's help and its agent skill take precedence over them.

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
- The example is for this machine. For another host, follow `remote-sessions.md`; adding `-S <host>` to it is not enough, because its paths are local.
- Register the block ID, and `.child.pid` from `rex block call -b "$block" process`.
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
- The example is for this machine. For another one, follow `remote-sessions.md`; adding `--machine <label>` to it is not enough, because its paths, IDs and `--current` are local.
- A `blocked` state means the agent is showing a question or an approval prompt. Read it. Answer only prompts that are clearly inside what the user authorized, and ask the user about anything else.
- `agent_not_ready` at startup usually means an update or folder-trust dialog. Read the pane before prompting.
- A timeout or `agent_prompt_stalled` does not prove that the prompt was lost. Read the pane before sending it again.
- `herdr agent start --kind` accepts only the agent kinds herdr recognizes; `herdr agent` lists them. Mistral Vibe is not among them at the time of writing. Run such a tool as an ordinary command in its own pane, preferably headless (`herdr pane run "$pane" "vibe --prompt-file $brief"`), and follow it with `herdr pane wait-output` and `herdr pane read`. herdr reports no agent state for it.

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
