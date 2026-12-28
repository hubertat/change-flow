# Plan review and decisions

Approval requests require at least one independent clarity and blind-spot review, unless the user waives it.

## Reviewer and coverage

Use a fresh session on a different model from the planner, given the committed plan, any `input.md`, codebase and this skill, never planner conversation. Self-checks and new sessions of the planner's model are not rounds.

Coverage applies only to named revisions and commit; even nonblocker revisions need a new round or waiver. Only the user MAY waive review, for a specific change and identified revisions; record the decision. A waiver neither clears blockers nor authorizes implementation.

## Check

Unstated assumptions, contradictions, vagueness, guessed choices; user need, required technologies, exclusions, rejected approaches; codebase and documentation compatibility; missing failure, dependency, migration or rollout handling; checkable acceptance criteria, including across repositories.

## Severity

| Level | Evidence required | Action |
| --- | --- | --- |
| P0 | Violated requirement, authorization boundary or workflow invariant | Block |
| P1 | Realistic case likely to give a materially incorrect result | Block |
| P2 | Local ambiguity safely resolvable within approved scope | Assign for implementation or defer |
| P3 | Optional improvement or speculative case | Reject with reason or defer |

For each defect record severity, affected requirement, location, concrete failure, consequence and smallest sufficient fix. Verify findings against source. Justify scope expansion.

## Rounds

Before launch propose limit (default **3**) and scope (`delta` default, or `full`). [Settings](preferences.md) may change both; the user may change the limit or stop anytime. Blocking levels and stop conditions are fixed.

1. Planner commits, reports readiness and recommends reviewer tool, model and effort ([offer](offer.md)). User starts it, asks planner to, or agrees to orchestration.
2. Round 1 reviews the full set.
3. Reviewer adds a round to `review.md` or returns it, never editing plans. Record returned findings unchanged and attributed.
4. Planner dispositions every finding, revises and commits.
5. Review revisions with another fresh independent reviewer, given the new committed set, prior findings and diff. `delta` checks fixes, regressions, affected dependencies and material scope expansion; `full`, everything.
6. The final allowed round focuses on P0/P1. A one-round limit still covers the full set.

## Stopping

- **Done:** covered, no blockers. Stop early; report P2/P3 dispositions without default rewrites. Rounds do not replace evidence.
- **Pause and ask the user** if the last fix introduced blockers, blockers fail to decrease across two successive rounds (2→2 pauses), or the limit leaves blockers or uncovered changes. Start no reviewer until answered. Offer simplification (usually best), authorized extension or review waiver for identified revisions. Fixing without another review needs that waiver: record it and list it in the approval request.

Never reset counts on resume. Completed rounds in `review.md` count, not incomplete ones removed by [recovery](recovery.md). Register the agreed limit. Pre-2.0.0 cycles keep original terms (recorded limit, otherwise 4); new cycles without one use 3.

## Record and dispositions

Using the [template](../assets/templates/review.md), record each round's target revisions and commit, planner and reviewer tool, model and effort actually run, date, scope, findings (`R1-F1`), dispositions and outcome.

Mark every finding fixed (revision or implementation evidence), rejected (reason), deferred (owner and consequence) or awaiting user decision. A P2 assigned for implementation is deferred, owned by a named step; once that step resolves it within approved scope and verifies it, mark it fixed with commit and evidence, without a plan revision. Planner dispositions cannot erase findings. List rejected and deferred findings in the approval request; track still-deferred ones until closure ([delivery](delivery.md)). A blocker stays open until resolved or explicitly accepted by the user within their authority; relabeling does not clear it.

Update the plan. `review.md` is history: append, never erase objections or approvals. `Ready for approval` is not user approval.
