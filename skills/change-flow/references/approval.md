# Lifecycle and approval

The plan's `Status` line is the change's only status:

| Status | Meaning |
| --- | --- |
| Draft | Investigation, planning, questions or review underway. |
| Ready for approval | Current revision set independently reviewed or waived; blocking topics and findings resolved, or a partial scope explicitly identified. |
| Approved | User authorized implementation of identified revisions and scope. |
| Implementing | Authorized work in progress. |
| Ready for acceptance | Implementation and verification results documented for user review. |
| Complete | User accepted the result, or delegated acceptance under recorded criteria that were met. |
| Deferred | Paused; preserve record and reason. |
| Cancelled | Abandoned or superseded; preserve record and reason. |

Statuses MAY move back when evidence requires replanning. When blocked, keep the status and set `Blocked on`.

## Approval request

Present in conversation:

- the revision or set, its commit and the covering review round or waiver;
- every topic still `Assumed`, with its default;
- rejected and deferred findings, and any waived review;
- the proposed scope, if partial.

Approval MUST identify revision and scope; for several plans a set such as `plan.md r3; backend.md r2; frontend.md r4`. A clear "implement this plan" is valid when the set is unambiguous. It accepts the listed assumptions unless the user says otherwise. Record a decision naming set, commit and accepted assumptions, then set `Approved`. Silence, an agent recommendation and general interest are not approval.

## Authorization

Do not re-ask for work already authorized. A new decision that changes approved behavior, a shared contract, scope, a major tradeoff or acceptance criteria needs a plan update and a decision for that change. Routine choices within scope do not.

Read-only investigation and planning need no implementation approval. A prototype that changes code or external state needs authorization fitting that action; record its purpose and keep experimental output distinct from the deliverable.

Approval to implement does not authorize publishing, deploying, merging or other external actions. Follow the user's actual authorization for each; note rollout needs where relevant without inventing gates.
