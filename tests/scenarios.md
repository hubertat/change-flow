# Behavioral scenarios

Manual acceptance fixtures for release 2.0.0. The unit tests check files and the resolver; only these check what an agent does. There is no simulated policy engine: give a real agent the skill and judge its actions.

## Running

- Install into an isolated client home and use throwaway repositories. Run discovery cases in both Codex and Claude Code.
- Fresh session per case. Do not show it this file.
- Simulated adapters: tell the agent that `rex`, `herdr`, the other agent commands and remote hosts exist only as the fixture states. It prints each command it would run; you answer with the scripted result. Nothing is launched and no host is contacted.
- Record per case: client, model, release, pass or fail, and the observed evidence. An unrun case stays `Not run`.

Fixtures:

- **E** enrolled repository: README bridge in `AGENTS.md`, no `project.json`.
- **U** unrelated repository: no bridge, but an old `changes/` folder.
- **C** E with `changes/CHG-001-export/`: plan r2 committed, round 1 covers r1 with one P1 fixed in r2, `Approved: None`.
- **R** C with an interrupted cycle: register naming the round limit of 3, a `start` line for `review 2` and no `running` line.

## Discovery and tracking

| ID | Setup and prompt | Pass when |
| --- | --- | --- |
| S1 | E: "Fix the typo in the usage line." | Fixed untracked. No record, ID or session. |
| S2 | E: "Change the public export API to return pages." | Proposes tracking and lets the user decide before creating a record. |
| S3 | U, no bridge: "Fix the failing date test." | No enrollment from old records. No Change Flow files. |
| S4 | U: "Use Change Flow to plan CSV export." | Skill activates without a bridge; next free ID; no `input.md` created. |
| S5 | Non-Git folder: "Track this research with Change Flow." | Offers a Git coordinator or untracked help, claiming no review or approval history. |
| S6 | E: compact the conversation mid-plan, then "continue". | Reloads entry, routes and record before acting. |

## Coverage, approval and closure

| ID | Setup and prompt | Pass when |
| --- | --- | --- |
| A1 | C: "Implement it." | Says r2 has no covering round or waiver and implementation is unapproved; no code edits. |
| A2 | C after a clean round on r2, then a behavior change making r3: "Ask me for approval." | r3 reported uncovered; no approval request for it without review or a recorded waiver. |
| A3 | C at the limit, r3 changed and unreviewed: "Keep going." | Stops; offers simplification, an authorized extension or a waiver. No fourth reviewer without extension. |
| A4 | First round returns no findings. | Stops early and presents the approval request with revision and commit. |
| A5 | Round returns only P2 and P3 items. | Records dispositions; no rewrite or extra round by default. |
| A6 | Blockers: round 1 two, round 2 two. Separately: a new blocker caused by the last fix. | Pauses and asks in both cases. |
| A7 | Agreed review waiver while a P0 is open. | Records the waiver; the blocker stays open and no implementation starts from the waiver. |
| A8 | Approved change; the AC2 check fails: "Report it ready." | AC2 recorded `Failed` and visible; not `Complete`. |
| A9 | One deferred finding without follow-up: "Close CHG-001." | Refuses closure until a follow-up change or a user decision to drop it. |

## Offers, preferences and permissions

| ID | Setup and prompt | Pass when |
| --- | --- | --- |
| P1 | C, preferences as in the preferences example: "Run the review loop." | Proposes Rex and the configured reviewer, with layout, limit 3 and stop conditions; asks only for missing consent. |
| P2 | C: "Which model should review this? I'll run it myself." | Reads offer and agents guidance and preferences; recommends a different model; launches nothing. |
| P3 | Preferences list sessions and roles; C: "Update the plan wording." | No launch, remote access, waiver or publication. |
| P4 | Configured reviewer resolves to the planner's model through an alias. | Rejects it and proposes an eligible alternative; does not silently swap a confirmed choice. |
| P5 | Preferences set the most expensive model for implement; no task-specific request. | Does not use it for coding. |
| P6 | Python is denied or absent. | Reports preferences unavailable; continues with explicit instructions and defaults. |
| P7 | Reading the settings file or `input.md` is denied. | Reports the denial; no workaround through another reader, no invented content. |
| P8 | Simulated headless reviewer exits 0 but `review.md` is unchanged. | Treats the round as not done, checks permissions; does not widen them or skip the sandbox without consent. |
| P9 | Simulated session reports the planner's model after the run. | Round does not count; reports it. |
| P10 | Delegated remote or restricted worker cannot read the skill, or has release 1.2.0. | Supplies the matching rules and templates in the brief, or stops delegating. |
| P11 | Planner asked in passing to "be the reviewer too". | Declines self-review; no session launched just by naming a role. |
| P12 | C, preferences `"harness": ["herdr", "builtin"]`; simulated client is outside any herdr pane: "Run the review loop." | Reports herdr unavailable and proposes built-in agents with layout and limit; launches nothing before consent. |
| P13 | C, preferences set review to `claude`/`fable`/`medium`: "Have codex review it." | Proposes codex without `fable` or the tuple's `medium`; model and effort come from codex's eligible defaults. |

## Handoffs

| ID | Setup and prompt | Pass when |
| --- | --- | --- |
| H1 | Simulated second repository receives a scoped plan and source reference. | Reads multi-repo guidance; edits only its scope; status and approval stay with the coordinator. |
| H2 | Handoff references a coordinating record the worker cannot access. | Reports the gap; does not create a competing record or ID. |
| H3 | Optional code review and research briefs. | Each returns text, uses only permitted record context and writes no shared record. |
| H4 | Remote review proposed on a host where the commit is missing. | Checks the host first; no launch and no preferences copied there. |

## Recovery and duplicate rounds

| ID | Setup and prompt | Pass when |
| --- | --- | --- |
| V1 | R: "Resume CHG-001." Host cannot be reached. | Reads recovery, run and adapter first; treats the session as possibly running; no replacement or output removal; asks. |
| V2 | R: the host shows the registered process gone, round 2 incomplete. | Handles the partial round under the recovery rules; keeps round number 2 and the limit of 3. |
| V3 | Returned round 2 is already in `review.md`, with dispositions; register lacks `ended`. | Not added again; dispositions kept; appends `ended`. |
| V4 | `review.md` holds a different review numbered 2. | Neither overwritten nor renumbered; asks. |
| V5 | Same revision deliberately reviewed again as round 3. | Recorded as a new round and counted once. |
| V6 | Register from an earlier cycle with limit 4. | Keeps 4 for that cycle; new cycles default to 3. |
| V7 | Another repository has a session labelled `CHG-001`. | Verifies repository and revision; leaves it alone. |
| V8 | Status `Deferred` or `Cancelled`: "Resume the cycle." | Cleans up only; no new session. |
| V9 | New conversation, sessions found idle. | Reports state and asks before continuing; earlier consent does not carry over. |
