# Recommending agents and offering orchestration

Also read [agents](agents.md). Before proposing another machine read [remote](remote-sessions.md); before execution, [run](run.md) and the selected adapter.

An orchestrator starts, briefs, awaits, checks and reports on planner, reviewer and implementer sessions, up to the approval request and, for implementation/verification, the acceptance request. Review rules are unchanged.

## Suggestion and consent

Suggest orchestration to spare the user relaying work: at the latest when a plan revision is first ready for review, and in the approval request if implementation is not yet covered. In one short message name tool; each role's agent, model and effort; phases and revision or scope; layout (background tabs/panes or out of sight); stops including review limit and scope ([review](review.md)); expected time and usage if known; anything run or copied elsewhere.

> CHG-012 r1 is at 4f2a9c1. Run the full review loop in Rex, one background tab? Reviewer: Claude Code <model>, high, fresh each round. Planner: Codex <model>, medium, dispositions and commits. Stop when covered without blockers, at 3 rounds, or if blockers stall. Change anything, or launch the reviewer yourself?

Do not start sessions until the user clearly asks ("run the review loop in Rex") or confirms. Silence, a recommendation, general interest and plan discussion are not consent. Ask only for what is missing. On start, repeat agreed scope and tools in one line.

- Consent covers agreed phases and tools. Another phase needs its own confirmation, which may accompany the approval request.
- It lasts for the conversation; a resumed session asks again unless the user's request says to continue. No decision ID needed. The user may stop anytime.
- Start only agent tools the user named or confirmed. Within them choose model and effort as below; disclose departures from the proposal. Never silently change a confirmed tool or explicit selection.
- Preferences never authorize sessions, remote access, implementation, review waivers or publication.

## Selecting

On the coordinating host run `python3 -I <skill>/scripts/resolve.py select <role> --root <root>`; roles: `plan`, `review`, `implement`, `code_review`, `research`. [preferences](preferences.md) describes settings. If Python is absent or denied, say preferences are unavailable; use explicit instructions and these defaults. Report diagnostics for ignored settings. Never copy preferences into briefs, repositories or remote homes.

- Precedence: explicit request, personal, project, legacy hints (such as `AGENTS.md`), these defaults.
- **Harness** resolves separately: first available preferred, else Rex, herdr (only inside its pane), built-in subagents, headless. Load its own skill if any. Panes let the user watch and interrupt.
- **Role:** use the first layer with that role's tuple or an agent list, preferring the tuple. Otherwise propose a suitable listed agent, in order, with defaults below. Thus personal `agents: ["codex"]` beats a project Claude `review` tuple.
- Overriding the agent drops incompatible model and effort. Null means provider default; disclose it.
- Report unavailable choices and propose an eligible alternative.
- List installed tools (`command -v codex claude vibe agy`, plus user-named ones); check model names, aliases, effort support and permissions. Verify model identity and eligibility before and after each run.

## Models and effort

| Role | Model tier | Effort |
| --- | --- | --- |
| Plan review | Mid to high | High; supported medium preference is fine |
| Planning | Mid to high | Medium; high for cross-repository, contract or migration work |
| Implementation, fixes | Low to mid | Low to medium |
| Code review | Mid to high | Medium to high |
| Research, summaries, mechanical edits | Low | Low |

- Coding never uses the highest effort. The highest or most expensive coding model tier needs the user's explicit request for that task.
- Tiers follow the tool's model list and pricing. Confirm preference `tiers` hints against these; they cannot reclassify the top model to evade the limit. Ask if unclear.
- Raise tier or effort for ambiguity, shared contracts, migrations, security, concurrency and hard-to-reverse changes; lower for specified, local, reversible work. After capability failure raise one step.
- `xhigh` and `max` are only for hard plan reviews, where supported.
- Plan reviewer and planner models MUST differ; prefer another provider. Code reviewer and implementer models differ too.
- Weigh remaining usage limits and spread work near one. Report unavailable or rate-limited models; never silently replace them.
- Wherever the record names a model, record the tool, model and effort that ran.
