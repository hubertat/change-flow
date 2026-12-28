# Multiple repositories and handoffs

All other rules still apply.

```text
changes/CHG-001-short-title/
  input.md            (optional, human only)
  plan.md
  plans/
    backend.md
    frontend.md
  review.md
  implementation.md
```

In the overall `plan.md` add `Coordinating repository: ...` directly after the header. Start each scoped plan from [the template](../assets/templates/scoped-plan.md).

## Coordinating repository

One repository, an application or dedicated coordination repo, owns the whole record: input, shared rationale and decisions, all authoritative plans, review history and consolidated outcomes. Others MUST NOT keep independently editable copies. Record stable repository identifiers or URLs, plus branches and base commits where needed; do not rely only on machine-specific paths.

## Overall and scoped plans

The overall plan MUST identify:

- participating repositories, scoped plan paths and revisions, and each local state: `Pending`, `Implementing` or `Done`;
- shared contracts and consequential cross-repository decisions;
- dependencies and sequencing, including compatibility or rollout order;
- integration acceptance criteria, their verifier and open integration questions;
- the revision set proposed or approved.

Each scoped plan MUST identify target repository, objective, local changes, relevant shared contracts, dependencies, acceptance criteria and verification, with enough shared context to implement correctly and no unrelated history. Reference shared decisions instead of redefining them. On contradiction, stop affected work and reconcile in the authoritative record.

Scoped plans have no status or approval line: the overall plan holds status, approved set and per-repository state.

## Access and handoffs

If the agent can read the coordinating record, point it to its scoped plan and needed overall context; no copy required.

Otherwise supply a scoped handoff in the target repository or task context, as a file e.g. `changes/CHG-001-short-title/handoff.md`. It is a derived copy, not another authoritative document. It MUST include:

- change ID, target repository and coordinating source location;
- source plan paths and revisions, and commit reference when available;
- approval reference and authorized scope;
- relevant shared decisions, contracts, dependencies and acceptance criteria;
- a statement that changes go back to the coordinating record, not into local amendments of the approved plan.

By default omit `input.md` and the full review history. The coordinating agent refreshes handoffs after material changes and MUST NOT issue one known to be stale. A recipient MUST flag a known revision mismatch before affected work continues; offline, it states which revision it follows and requests an update when new information conflicts.

Local agents report evidence, blockers, proposed amendments and commit or PR references to the coordinator or user. Without write access to the coordinating repo they give a concise result handoff and do not claim the record was updated. The coordinator records results in the canonical `review.md` and `implementation.md`.

A shared contract change needs impact assessment across all affected plans and revision sets; repositories never choose conflicting contracts independently. Local completion is not overall completion: integration criteria stay pending until verified or removed from scope by the user.
