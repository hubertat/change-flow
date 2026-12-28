# Change Flow

A workflow for coherent application changes carried out with agents: the user's intent is preserved, a different model reviews every plan, approval is tied to a committed plan revision, and the delivered result is compared with what was approved.

## Files

| File | Read when |
| --- | --- |
| `change-flow.md` | Every tracked change. The core specification. |
| `change-flow/multi-repo.md` | The change spans repositories or arrives as a handoff. |
| `change-flow/orchestration.md` | An agent suggests or runs orchestrated planning, review and implementation cycles. |
| `change-flow/recovery.md` | An orchestrated cycle was interrupted. |
| `change-flow/remote-sessions.md` | A session should run on another machine. |
| `change-flow/templates/` | A change file is created. Copied, not read as rules. |
| `README.md` | Once per repository, to adopt the workflow. Not copied. |

## Adopt in a repository

1. Copy `change-flow.md` and the `change-flow/` folder into the repository's `docs/`.
2. Add the section below to the repository's root `AGENTS.md`, creating the file if needed; do not overwrite unrelated instructions.
3. Make every agent tool in use load that section. Codex reads `AGENTS.md`, and so does Claude Code 2.1.277 or later when the repository has no `CLAUDE.md`. If the repository also has a `CLAUDE.md`, or uses an older Claude Code, add the line `@AGENTS.md` to that `CLAUDE.md` so it imports the same text. Keep one copy of the section; do not maintain it in two files.
4. Check existing global and repository instructions for a competing planning rule, such as a required `IMPLEMENTATION_PLAN.md`, and exempt tracked changes from it where it is defined. The section below also states the precedence, for instructions that cannot be edited.
5. Look for plans or change records that predate this workflow, in any format, and ask the user once where they live and what they are. Then:
   - Leave them as history by default. Do not convert completed plans: that would mean inventing reviews, approvals and commit references that never happened.
   - Add one line to the `AGENTS.md` section naming their location, for example: "Plans under `docs/plans/` predate Change Flow; treat them as history and do not convert them."
   - Let an unfinished old plan finish under its old format, or start a new change that names the old plan as its source.
   - If old records already use `CHG-NNN` IDs or live in `changes/`, continue new IDs after the highest existing number.
6. Optionally, make an orchestration tool available to the agents, so that they can offer to run planning, review and fix cycles for you: Rex (`rex skill setup` installs its skill) or herdr (run the agents inside it). Without either, agents offer the agent tool's built-in subagents. Agents only suggest orchestration; they start it when you say so.
7. Optionally, add a line to the `AGENTS.md` section naming the agent tools you prefer and their model tiers, for example: "Agent tools: Codex and Claude Code. High tier: <model>; mid: <model>; low: <model>." Agents propose from it and still ask you to confirm before starting sessions.

```markdown
## Tracked changes

For work tracked under `changes/`, read and follow
`docs/change-flow.md` before planning, reviewing or implementing.
If the change spans repositories or reaches you as a handoff, also read
`docs/change-flow/multi-repo.md`.
Read the current change record before resuming work.
Before starting untracked work that meets the thresholds in section 1
of that document, propose a tracked change to the user.
For tracked work, `plan.md` and `implementation.md` replace any other
plan file required by general instructions (for example
`IMPLEMENTATION_PLAN.md`); do not create both.
`input.md` is optional and exclusively human-authored; never create,
edit or populate it.
Never review a plan you wrote. Plan review belongs to a fresh session
running a different model from the planner.
Suggest running the planning, review and fix cycles through an
orchestrator (Rex first, then herdr, then built-in subagents), as
`docs/change-flow/orchestration.md` describes. Never start orchestrated
sessions until the user clearly asks for it or confirms the suggestion.
Start sessions only in agent tools the user named or confirmed. Choose
model and effort by task (section 9): low or mid tier for coding, never
the highest tier; mid to high tier for reviews.
Surface unresolved decisions and assumptions in the plan. User decisions
and approval must refer to identifiable plan revisions; never infer them
from agent text.
Include the change ID in branch names, commit messages and PR titles.
For changes coordinated elsewhere, follow the supplied source reference
and scoped plan, together with this repository's local instructions.
```

The `AGENTS.md` section is the entry point and holds the rules that must survive a long session. The specification is the detailed reference; avoid maintaining duplicate copies of it. The files can later be bundled as a skill reference, but using them does not require installing a skill.

## Everyday use

```sh
grep -H "^Status:" changes/*/plan.md                          # every change and its status
grep -H "^Blocked on:" changes/*/plan.md | grep -v "None$"    # what is blocked
git log --grep "CHG-012"                                      # code belonging to a change
```
