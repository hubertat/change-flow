# User input and decisions

A request may arrive in conversation, `input.md` or both. Free-form notes are valid; no form or file is required before planning. A user who wants to write `input.md` MAY be offered the [input template](../assets/templates/input.md), for them alone to copy or adapt. Agents MUST NOT write it, or anything else, into a change's `input.md`.

Distinguish suggestions from requirements: a tentative idea is not a selected design. User-specified exclusions and required technologies are constraints until the user changes them.

The user MAY append dated notes, answers, approvals and replaced requirements. If later input is ambiguous, or conflicts with earlier input or an approved plan, surface it in the plan and ask for the decision. Never silently pick the easiest reading.

Decisions are valid from conversation or `input.md`. The agent MUST record each in `review.md` as a concise, attributed, numbered decision (`D1`, `D2`, …) naming the plan revision and the source: a stable conversation message reference when available, else date and specific description, or the place in `input.md`. `review.md` is the sole decision index; other files cite IDs. Do not ask the user to repeat a clear decision or copy it into `input.md`. Never invent a reference or approval.
