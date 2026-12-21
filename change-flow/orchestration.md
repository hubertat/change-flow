# Change Flow — Orchestrated cycles

Companion to `change-flow.md`, which still applies in full; its section 9 holds the rules for orchestration. Read this file before suggesting orchestration and before running it. The commands below are examples: the installed tool's help and its agent skill take precedence over them.

## Roles

| Role | Session | Writes |
| --- | --- | --- |
| Orchestrator | The session the user is talking to | User decisions and approvals in `review.md`, and the `Approved` header line (sections 3 and 6); briefs outside the repository. Never reviews; plans only when it is also the planner. |
| Planner | Long-lived, or one run per round | `plan.md`, dispositions in `review.md`, plan commits. |
| Reviewer | A new session for every round, on a different model from the planner | One review round in `review.md`, left uncommitted, or returned as text. |
| Implementer | One per repository or step | Code, tests, progress in `implementation.md`. |
| Code reviewer (optional) | A new session, on a different model from the implementer | Findings returned as text. |

The orchestrator MAY act as planner itself. It then never reviews, and every reviewer runs a different model from it. The loop runs one session at a time per record file, so two sessions never write the same file at once (section 8).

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

## Suggesting it

Suggest orchestration in one short message. Name what will run, where, with which tools, models and effort, for how long, and when it stops. For example:

> CHG-012 r1 is committed as 4f2a9c1 and ready for review. I can run the review loop in Rex. I found Codex, Claude Code, Vibe and agy installed and propose:
> - Reviewer: Codex, <mid-to-high model>, high effort; a new session in a background tab each round.
> - Planner: Claude Code, <mid-to-high model>, medium effort; records dispositions and commits each revision.
> - Implementation, after approval: Claude Code, <mid model>, medium effort.
>
> I'll stop when no blocking finding remains, after four rounds, or if the findings stop decreasing, and come back to you with the approval request. A round takes about 5 to 10 minutes. Shall I start with these tools, or would you change them or launch the reviewer yourself?

Start only after the user clearly says so, then repeat the agreed scope and tools in one line as you start. A reply that only discusses the plan is not consent.

## Briefs

Write each brief to a file outside the repository, for example the agent tool's scratch directory. Pass it on standard input to a headless run, or prompt an interactive agent with "Read and carry out the task in <path>". A brief names:

- the role, and the sections of `change-flow.md` to read for it ("How to read this");
- the change ID, its folder, the plan revision and the commit that holds it;
- the agent tool, model and effort the session should be running, so it can report what actually ran;
- what it writes and where, and what it must not touch: other roles' files, `input.md`, the plans (for a reviewer), pushing, merging, approving;
- how to finish: a last message that lists changed files and gives a one-line outcome, such as "Round 2: 1 blocking, 3 minor findings".

Per role:

- **Reviewer:** work only from the committed revision, `input.md` when present, the codebase and the specification. Report defects that would cause wrong behavior, a guessed decision or an acceptance criterion that cannot be checked; mark each finding blocking or not. Write the round into `review.md` and do not commit it.
- **Planner, after a round:** record a disposition for every finding of the round, revise the plan, and commit the plan and `review.md` together as the next revision. Fix findings by simplifying or deleting wording before adding mechanism; a finding caused by wording added in the last revision is usually fixed by removing that wording.
- **Implementer:** the approved revision set, its commit and scope, the acceptance criteria to verify, and the repository's required checks.

## Rex

```sh
repo=$(git rev-parse --show-toplevel)
brief=/path/to/scratch/chg-012-review-r2.md

# A one-shot reviewer in a background tab that stays open after it finishes.
created=$(rex window new "CHG-012 review r2" -c "$repo" --keep-open --focus=false --json \
  -- sh -c "exec codex exec -m <reviewer-model> -c model_reasoning_effort=high -s workspace-write - < '$brief'") || exit
block=$(printf '%s' "$created" | jq -er '.block_ids[0]')
window=$(printf '%s' "$created" | jq -er '.window_id')

rex wait "$block" --for 20m --json            # returns the agent's exit status
rex capture -b "$block" --trim | tail -n 80   # read its last output
rex window close "$window"                    # once the round is checked
```

- Headless runs (`codex exec`, `claude -p --model <planner-model> --effort <level>`) suit reviewers, which must be fresh every round, and planner rounds that work from the record alone.
- A planner that should keep its context across rounds runs interactively in its own tab: `rex window new "CHG-012 planner" -c "$repo" --focus=false --json -- claude --model <planner-model> --effort <level>`. Capture the tab to confirm the agent is waiting for input, then `rex send -b "$block" "Read and carry out the task in $brief"` and `rex send-key -b "$block" enter`.
- A wait that runs out says nothing about the result. Check the process with `rex block call -b "$block" process`, and capture the tab, before deciding anything.
- Closing a tab's last pane closes the tab. Close only the tabs you opened.

## herdr

```sh
pane=$(herdr pane split --current --direction right --cwd "$PWD" --no-focus | jq -er '.result.pane.pane_id')
herdr agent start chg012-review-r2 --kind codex --pane "$pane" -- -m <reviewer-model> -c model_reasoning_effort=high
herdr agent prompt chg012-review-r2 "Read and carry out the task in $brief" --wait --timeout 1200000
herdr agent read chg012-review-r2 --source recent-unwrapped --lines 120
herdr pane close "$pane"                      # once the round is checked
```

- Start a new agent for every review round, with a name that includes the round. Do not reuse a reviewer from an earlier round.
- A `blocked` state means the agent is showing a question or an approval prompt. Read it. Answer only prompts that are clearly inside what the user authorized, and ask the user about anything else.
- `agent_not_ready` at startup usually means an update or folder-trust dialog. Read the pane before prompting.
- A timeout or `agent_prompt_stalled` does not prove that the prompt was lost. Read the pane before sending it again.
- `herdr agent start --kind` accepts only the agent kinds herdr recognizes; `herdr agent` lists them. Mistral Vibe is not among them at the time of writing. Run such a tool as an ordinary command in its own pane, preferably headless (`herdr pane run "$pane" "vibe --prompt-file $brief"`), and follow it with `herdr pane wait-output` and `herdr pane read`. herdr reports no agent state for it.

## Built-in subagents and other tools

- Claude Code: launch the reviewer with the Agent tool, giving the brief as its prompt and a `model` other than the planner's. Do not use a fork for a reviewer, since a fork inherits the planning conversation and the model.
- A headless command in a background shell: send its final message to a file outside the repository, for example `codex exec -o <file>`, and wait for the process to exit rather than polling.
- In the suggestion, tell the user that these agents run out of sight and that you will report each round.

## Checks after every run

Trust the repository, not the agent's last message:

- `git status --short` and `git log -1` show only the expected files and commits.
- `review.md` holds the new round, naming the right revision, commit and reviewer model.
- The tool, model and effort that actually ran are the intended ones. Some agent tools switch to another model near a usage limit, and the change shows only in their header or status line. Record the model that ran. A round that ran on the planner's model does not count.
- After a failed or partial run, do not launch the next session until the state is understood. Never launch a reviewer on an edit that failed or a revision that is not committed.

## Stopping

- No blocking review finding and no blocking open topic remains, or the remaining ones fall outside an explicitly proposed partial scope: the planner sets `Ready for approval`, and the orchestrator presents the approval request (section 6). Blocking user-owned questions go to the user first.
- Not converging, or the agreed round limit reached: stop and ask the user, as section 9 describes.
- A usage limit: report it with the reset time and wait. Do not switch to another model without telling the user.
- The user says stop: start nothing new, report where each session stands, and close what you opened once its output has been read.
