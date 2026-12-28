# Plans and uncertainty

`plan.md` MUST include:

- The title and header ([record.md](record.md)).
- Problem and intended outcome, separating interpretation from explicit requirements.
- Open topics and uncertainty, near the top.
- Proposed solution, scope, exclusions, consequential alternatives and tradeoffs.
- Implementation steps and dependencies.
- Observable acceptance criteria and planned verification.

A first draft SHOULD be useful even when incomplete. Investigate code and documentation before asking what you can answer yourself. Label unverified claims as assumptions. Do not hide unresolved choices behind confident prose or vague steps such as "handle edge cases."

## Open topics

Each topic MUST have a stable ID, the uncertainty, a recommendation or next action, a resolution owner and the work it blocks. States are `Open`, `Investigating`, `Assumed`, `Resolved`. On closing, record a brief resolution and decision or evidence reference.

| ID | Topic | Recommendation or next action | Owner | Blocks | State |
| --- | --- | --- | --- | --- | --- |
| Q1 | Export archived records? | Exclude by default; user to confirm | User | Export behavior and acceptance | Open |
| Q2 | Library supports streaming? | Inspect version and API | Agent | Export implementation | Investigating |

User-owned topics concern intent, scope, preferences or consequential tradeoffs. Agent-owned topics are discoverable facts or choices within delegated authority. A recommendation is not a user decision.

`Assumed` is a default chosen so planning can continue, not a decision. Every standing assumption MUST appear in the approval request; approval records them in the decision and resolves their topics with its ID.

Ask blocking user questions in conversation as well as the plan, with the consequence and, where possible, a recommended answer. Independent investigation and planning MAY continue meanwhile. MUST NOT implement a choice that depends on unresolved user authorization. Block only the affected work.

## Revisions

Number revisions `r1`, `r2`, …. Increment for changes to behavior, scope, contracts, acceptance criteria, consequential design or implementation strategy, not for typos, meaning-preserving clarification or header updates.

Track approved and current revisions separately. A new revision MUST NOT inherit approval: keep the earlier approval reference and identify the changed scope awaiting approval. Never silently rewrite an approved plan to match the implementation.

Commit each revision before asking for review or approval. `Approved` records that commit, so `git show <commit>:changes/CHG-NNN-title/plan.md` returns exactly what was approved.
