# Running a cycle

Release 2.0.0. Load before any session action, with [offer.md](offer.md) (consent) and only the selected adapter: [rex.md](rex.md), [herdr.md](herdr.md), [builtin.md](builtin.md) or [headless.md](headless.md). Add [remote-sessions.md](remote-sessions.md) for another machine and, after an interruption, [recovery.md](recovery.md). Workers do not read this file.

## Roles

| Role | Session | Writes |
| --- | --- | --- |
| Orchestrator | The session talking to the user | User decisions and approvals in `review.md`; `Approved`, and `Status` from `Approved` onward or `Deferred`/`Cancelled` on the user's decision; returned review rounds, unchanged and attributed; commits for these; briefs outside the repository |
| Planner | Long-lived, or one per round | `plan.md` with `Status` up to `Ready for approval`; dispositions; plan commits |
| Reviewer | New session every round, model differs from planner's | One round in `review.md`, uncommitted, or returned as text |
| Implementer | One per repository or step | Code, tests, progress in `implementation.md` |
| Code reviewer (optional) | New session, model differs from implementer's | Findings as text |
| Research (optional) | As needed | Findings as text |

One coordinating writer: run one session at a time per record file.

## Orchestrator limits

- Relay blocking questions, findings and approval requests. User-owned topics, approval, acceptance and waivers stay with the user; no agent decides them.
- Never review a plan you wrote (you may be the planner). Never let a reviewer continue or inherit the planner's conversation.
- Start a reviewer only on a committed revision you have checked.
- Grant sessions no more authority than you have. Publishing, pushing, merging and deploying need the user's authorization ([approval.md](approval.md)).

After approval, record the decision, set `Approved` and `Status: Approved`, and commit to the default branch before starting an implementer. Set and commit `Implementing` when work starts and `Ready for acceptance` when results are documented and checked. `Complete` follows acceptance ([delivery.md](delivery.md)).

## Briefs

Write each brief outside the repository (for example the scratch directory). Pass it on stdin to a headless run, or prompt "Read and carry out the task in <path>". Include:

- `Change Flow 2.0.0`, the role, and the reference files to read;
- change ID and folder, plan revision set and commit, and for a reviewer the round number and scope (full set, `delta`, or final-round P0/P1 focus);
- the tool, model and effort expected, so the session can report what ran;
- what it writes and where, and what it must not touch: other roles' files, `input.md`, plans (reviewer), pushing, merging, approving;
- how to finish: changed files and a one-line outcome, such as `Round 2: 1 blocking, 3 minor findings`.

| Role | References | Add to the brief |
| --- | --- | --- |
| Planner | `record`, `input`, `plan`, `review`, `approval` | After a round: record a disposition for every finding, revise, commit plan and `review.md` together |
| Reviewer | `record`, `plan`, `review` | Only committed revision, `input.md` if present, codebase and these rules; for a follow-up also prior findings and diff. Never planner conversation. Write the round without committing, or return it |
| Implementer | `record`, `approval`, `delivery` | Approved revisions, commit and scope; acceptance criteria; required checks |
| Code reviewer | `approval`, `delivery` | Approved scope, commit, diff range, acceptance criteria and evidence; return findings, edit nothing |
| Research | `input`, `plan` | The question and only the record context it may see; return findings with evidence and uncertainty |

Add [multi-repo.md](multi-repo.md) for handoffs or multiple repositories. Give workers the assignment and necessary context, never preferences.

Check that the delegate can read this same release, especially when remote or restricted. If not, include the matching rules and templates in the brief. If neither is possible, do not delegate. Changes that follow vendored instructions stay on them until finished or explicitly migrated.

## Layout

Use the user's chosen layout. Otherwise:

- Open new tabs in the background; do not split the user's tab or take focus. The accepted suggestion covers this, even where a tool's skill wants an explicit request for a tab.
- Keep tabs few: several panes per tab, a new tab when panes get unreadable or work differs. Usually one tab per change, or per phase or repository.
- Name the tab with repository and change ID; label panes with role, round or step and revision (`review 2 of r3`). Shared tabs need repository and change in pane labels. Labels aid search; they do not prove ownership.
- Always target the IDs returned at creation, never focus, "current" or a label.

## Session register

One local file per change in the coordinating repository's git directory, shared by its worktrees and never committed:

```sh
dir="$(git rev-parse --path-format=absolute --git-common-dir)/change-flow"; mkdir -p "$dir"
# time, event, task, revision @ commit, tool and model, host, directory, place, process, conversation
printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" start "review 2" "r3 @ 4f2a9c1" "codex <model>" \
  "$(hostname)" "$repo" - - - >> "$dir/CHG-012.tsv"
```

- Only the orchestrator writes it, by appending. The first line is about itself, naming the agreed limit and release: `orchestrator, 3 rounds, release 2.0.0`. Append a line when the user changes the limit.
- Append `start` before launching, `running` once IDs are known, `ended` once stopped, with the outcome in place of the IDs. A `start` without `running` means a session may exist.
- *Host* runs the session, with how to reach it when remote (`devbox (rex -S devbox)`, `devbox (herdr --machine devbox)`, or the cloud service). *Directory* and *process* are on that host.
- *Place* is the Rex block, herdr pane, or subagent or task ID. *Process* is PID plus start time (`ps -o lstart= -p <pid>` on that host), since PIDs are reused. *Conversation* is the tool's session name or ID ([agents.md](agents.md)). Unknown is `-`.
- It only helps find sessions. Status, findings and decisions stay in the record; what a tool reports now outranks it.
- Delete it when the cycle is over and every session has ended.

## Checks after every run

Trust the repository, not the agent's report:

- `git status --short` and `git log -1` show the expected files and commits and nothing else. Something missing often means a denied permission.
- `review.md` holds the new round with the right revision set, commit and reviewer model.
- The tool, model and effort that actually ran are as intended; check the header or status line, since tools can switch models near a limit. Record what ran. A round on the planner's model does not count.
- After a failed or partial run, launch nothing until the state is understood. Never review a failed edit or an uncommitted revision.

## Recording a round returned as text

For remote sessions, subagents and headless runs. Record each round once, even if interrupted between recording and cleanup.

1. Assign the round number before launch, name it in brief and register, and use it in finding IDs (`R2-F1`). A retry after no complete round keeps the number.
2. Look in `review.md`, including uncommitted changes, for that number:
   - **none:** add the result;
   - **same revision, commit, reviewer and findings:** already recorded, even if dispositions were added;
   - **same review, cut off:** complete it, keeping dispositions;
   - **a different review:** overwrite and renumber nothing; ask the user.
3. Append `ended` with `recorded as round 2`, then clean up. Without that line repeat step 2.

A revision may be reviewed again on purpose under a new number. Each number counts once toward the limit.

## Closing sessions

- Close a session, and its pane or tab, once its result is checked and read and no work is planned. Stop background tasks through the tool that started them.
- Keep one that will be reused soon (planner between rounds, implementer awaiting findings). Never reuse a reviewer.
- At every phase end and whenever the cycle stops, list open sessions, close idle ones, and say which you keep and why.
- Close only what you opened or took over on resume, by returned or registered ID, never by label. Report unfinished work or a pending question before closing.

## Stopping

[review.md](review.md) defines severity, coverage, the round limit and the convergence pauses; apply them, never reset the count on resume, and ask the user when one triggers.

- Current revision set covered or waived, no blocking finding or topic (or only outside an explicit partial scope): the planner sets `Ready for approval` and you present the approval request ([approval.md](approval.md)). Put blocking user-owned questions first.
- Usage limit: report the reset time and wait; do not switch models without telling the user.
- User says stop: start nothing new and report each session's state before closing it.
