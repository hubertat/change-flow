---
name: change-flow
description: Plan, review, implement or resume tracked Change Flow work in Git, including CHG records, cross-repository handoffs and authorized agent cycles. Use for explicit Change Flow requests or repositories that opt in.
---

# Change Flow

Release: 2.0.0

**MUST** is required, **SHOULD** a default with justified exceptions, **MAY** optional. Higher-priority instructions and user authorization bound these rules. Record concise decisions, rationale and evidence, not empty sections, reasoning transcripts or logs.

Infer the operation from request and record; you normally coordinate and may plan. Execution roles stay separate; selecting one launches nothing. Paths are skill-relative.

## Enter

**Opt-in gate first:** check instructions. Proceed only with an `AGENTS.md` Change Flow bridge (enrollment), explicit request or delegated tracked brief. Otherwise read no records and prompt nothing. Never enroll unrelated projects; `.change-flow/project.json` (configuration) and old records do not enroll.

Then identify the change, read [record](references/record.md) and, for tracked work, any `input.md`, relevant plans, decisions, progress and Git evidence. Reload these and routes after compaction or resume. Vendored instructions govern their existing changes until finished or explicitly migrated.

Any versioned deliverable with observable acceptance criteria qualifies. Without Git, offer a Git coordinator, else untracked help implying no review or approval history.

## Whether to track

In opted-in work, track when user or repository requires it. Always propose tracking for a shared-contract or public-interface change, however small; also for work spanning repositories, sessions or agents, hard-to-reverse changes (including data migrations) or open scope or behavior choices. The user decides. Other obvious one-session fixes stay untracked.

## Routes

All roles read [record](references/record.md). Combine overlapping routes.

| Role | Also read |
| --- | --- |
| Planner | [input](references/input.md), [plan](references/plan.md), [review](references/review.md), [approval](references/approval.md) |
| Reviewer | [plan](references/plan.md), [review](references/review.md) |
| Implementer | [approval](references/approval.md), [delivery](references/delivery.md) |
| Code reviewer (optional) | [approval](references/approval.md), [delivery](references/delivery.md) |
| Researcher | [input](references/input.md), [plan](references/plan.md) |
| Orchestrator | [input](references/input.md), [review](references/review.md), [approval](references/approval.md), [offer](references/offer.md); before execution [run](references/run.md) and selected [rex](references/rex.md), [herdr](references/herdr.md), [builtin](references/builtin.md) or [headless](references/headless.md) adapter |

Code reviewers check approved scope and evidence, researchers uncertainty; both return text, using permitted record context. Coordinator briefs from [run](references/run.md); workers skip it.

Also read:

- Recommending a reviewer (even manual), selecting agents or suggesting orchestration: [offer](references/offer.md), [agents](references/agents.md)
- Proposing a remote session: [remote](references/remote-sessions.md)
- Handoff or multiple repositories: [multi-repo](references/multi-repo.md)
- Session action after interruption: [recovery](references/recovery.md), [run](references/run.md), adapters
- Preference setup or trouble: [preferences](references/preferences.md)

Coordinator: get history exclusions with `python3 -I <skill>/scripts/resolve.py project --root <root>`; honor the union from instructions, validated project metadata and brief. Without Python, say so and use explicit instructions and defaults.

Delegates, even remote or restricted, MUST be able to read this release or get matching rules and templates in the brief; else do not delegate.

## Rules that always hold

- `input.md` is optional, human-only: never create, edit, reformat or populate it.
- One coordinating writer maintains records under `changes/`.
- Plan review needs a fresh session on a different model, without planner context. Never review your own plan. Reviewers get only the scoped brief and permitted sources.
- Approval requires completed independent review of the exact committed revisions, or the user's recorded waiver. New revisions inherit neither.
- Implement only user-approved revisions and scope. Never infer approval, acceptance or waiver.
- Start sessions only with clear user consent, in confirmed tools and phases. Preferences authorize nothing. Publishing, pushing, merging and deploying need separate authorization.
- Code at low to medium effort by default, never highest. The highest or most expensive model tier needs an explicit task-specific request.
- Review limit defaults to 3 rounds, never reset. Stop when covered without blockers; pause on stalled blockers (2→2), fix-created blockers or an exhausted limit with blockers or uncovered changes.
- After interruption, never replace a session or remove its output without evidence from its host that it stopped. For `Deferred`, `Cancelled` or `Complete` changes, only clean up.
- Branches, commits and PR titles carry the change ID. Follow scoped handoffs and local instructions.
