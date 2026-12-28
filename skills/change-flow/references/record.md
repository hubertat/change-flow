# Record, traceability and resume

## Folder and ownership

Each coherent change has a stable ID and one authoritative folder in its coordinating repository: by default `changes/CHG-001-short-title/`; existing project prefixes and numbering take precedence. IDs identify changes, not commits. Never reuse an ID or overwrite another change.

- `input.md` (optional, human only): intent, later notes, human decisions.
- `plan.md`, optional `plans/*.md`: current solution, uncertainty, scope, acceptance criteria. Keep each coherent.
- `review.md`: rounds, findings, dispositions, numbered decisions. Preserve history.
- `implementation.md`: handoff progress, outcome, evidence. Separate progress from final results.

Humans may edit the last three. Multiple repositories use several plan files ([multi-repo](multi-repo.md)). Add linked research or examples only when useful; no extra status or decision files by default. Without `input.md`, name the request source in `plan.md` (e.g. conversation and date), never attributing generated text to the user. Make no placeholder or wait for one.

Copy needed templates: [plan](../assets/templates/plan.md), [review](../assets/templates/review.md), [implementation](../assets/templates/implementation.md), [scoped plan](../assets/templates/scoped-plan.md). Replace comment hints; keep useful content and the exact header; omit inapplicable sections. Version control keeps old revisions.

## Default branch and reservation

Records live on the coordinating repository's default branch (`main` or `master`). Reserve the next free ID from an up-to-date checkout by committing its new folder there before other work. Commit plans, reviews, decisions and status there too. Only `implementation.md` progress MAY stay on the working branch until merge. If the default branch requires PRs, merge records promptly through one. These record commits are part of the workflow; pushing needs authorization.

## Plan header

Every `plan.md` MUST start with its title, then these exact labels in order, at line start and undecorated:

```text
# CHG-012 — Export archive
Status: Implementing
Revision: r4
Approved: r3 @ 4f2a9c1 (D2)
Related: depends on CHG-009; follow-up of CHG-007
Blocked on: None
Planner: <agent tool, model and effort that wrote the plan>
```

- `Status`: one [approval](approval.md) value alone on its line; the change's only status.
- `Approved`: revision or set, its commit and decision ID; `None` until user approval.
- `Related`: `depends on`, `supersedes`, `superseded by` or `follow-up of` plus change IDs, or `None`.
- `Blocked on`: `None`, or the question ID or external dependency and affected work.

## Traceability and splitting

Local IDs: `Q1` topic, `R1-F1` finding, `D1` decision, `AC1` acceptance criterion; elsewhere prefix the change ID (`CHG-012-D1`). Every participating repository's branches, commits and PR titles MUST include the change ID by local convention (`chg-012-export-archive`, `CHG-012: add archive endpoint`).

Split parts that can be approved, delivered and accepted independently, or when one awaits a decision the rest does not need. Keep parts together if they share a contract and only work as a whole. Link splits with `Related`. A replaced change becomes `Cancelled`, `Related: superseded by CHG-NNN`.

## Starting or resuming

After entry checks:

1. Locate the record or handoff; ask if several are plausible. Pre-workflow plans named by instructions or project metadata are history: read for context; track, convert or update only if the user asks.
2. Establish approved revisions, open questions and next authorized step.
3. Compare with working tree, code, commits and test evidence. Preserve unrelated work; old verification may not cover changed code.
4. Before session actions on an interrupted cycle, follow [recovery](recovery.md).
5. Continue within authorization. If blocked, ask only for the missing decision and continue independent authorized work.

## Concurrency and communication

If another actor may have changed a mixed-authorship file, re-read and reconcile before writing; never replace human or concurrent edits. With several agents, assign plan-file owners. Subagents are not required.

Files are the durable record. Updates SHOULD state changes, needed decisions and next steps with stable IDs. Ask blocking questions in conversation, not only in files.
