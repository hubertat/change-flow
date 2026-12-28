# Change Flow as a user-installed skill · r9

Design proposal for this repository at 220b900, requested in conversation on 2026-12-28. Scope ends at planning and independent review. This repository distributes the workflow and has no adoption instructions of its own. This is a standalone proposal, with no CHG reservation or implementation approval.

## One installation, one entry point

Ship one portable skill named `change-flow`. Install once per user on each machine that runs agents. Keep discovery narrow. Example frontmatter for `skills/change-flow/SKILL.md`

```yaml
---
name: change-flow
description: Plan, review, implement or resume tracked Change Flow work in Git, including CHG records, cross-repository handoffs and authorized agent cycles. Use for explicit Change Flow requests or repositories that opt in.
---
```

One public interface covers the lifecycle. Infer the operation from the request and record. The current agent normally coordinates and may plan. Preserve separate execution responsibilities from v1.2.0. A fresh different model reviews each committed plan revision set independently, never inheriting planner context. Implementation waits for scoped user approval. Optional code review stays independent of the implementer. No agent launch implied by selecting a role.

Add future operations such as a read-only record audit as another route only when needed. Split into another skill only for a distinct discovery need.

Support software, documentation, research and other versioned deliverables with observable acceptance criteria. For a non-Git task, offer to use an existing Git coordinator for the record. Without one, offer ordinary untracked assistance, with no implied review or approval history. No automatic enrollment of unrelated projects.

## Package and context budget

Keep one source for each rule. Ship only the files below in the skill. Resolve paths from the installed skill directory. Keep installation, README and tests in this repository.

| Path | Responsibility |
| --- | --- |
| SKILL.md | Discovery, tracking thresholds, routing and durable rules |
| references/record.md | §2 and §8 ownership, header syntax, reservation, traceability, concurrency and resume |
| references/{input,plan,review,approval,delivery}.md | §§3–7 respectively, including severity and review coverage in review.md |
| references/offer.md | §9 consent, roles, model limits, layout disclosure and proposed stopping point |
| references/run.md | Briefs, session register, result checks, returned rounds, cleanup and stopping |
| references/{rex,herdr,builtin,headless}.md | Only the selected transport |
| references/agents.md | Agent commands, permissions, model flags and resume support |
| references/{multi-repo,recovery,remote-sessions}.md | Existing conditional companions |
| references/preferences.md | Setup, schema, examples and troubleshooting |
| scripts/resolve.py | Read settings and emit compact JSON without loading source into context |
| assets/templates/ | Keep all five templates. Copy only needed agent-owned files. Offer input template to humans only. |

Replace §10 and numeric cross-references with direct path links and load conditions in SKILL.md. Keep the §1/2/8 common route and exact role map.

Planner adds input, plan, review and approval. Reviewer adds plan and review. Implementer adds approval and delivery.

Optional code_review adds approval and delivery for checking the approved scope and evidence, with a brief built by the coordinator from run. Workers skip run entirely. Research adds input and plan for uncertainty and evidence. Both return text to the coordinator and take only the permitted record context in their briefs. Orchestrator adds input, review, approval and offer, plus run and the selected adapter before execution. Combine routes when roles overlap.

Load offer and agents before recommending a reviewer (including a manual review), selecting agents or suggesting orchestration, remote before proposing a remote session, multi-repo on handoff or multiple repos, recovery with run and relevant adapters before any session action after interruption. Preserve all requirements when moving material, including per-host checks, register privacy, terminal states and round counting.

The AGENTS.md bridge enrolls a repository even without project.json. The latter is optional configuration only. Existing records alone never trigger enrollment. Explicit requests and delegated tracked briefs also activate the skill without a bridge. After compaction reload the entry and relevant routes before continuing.

At entry read applicable instructions, check opt-in and identify the record. For tracked work read actual input if present, relevant plans, decisions, progress and current Git evidence. Keep human-only input, sole coordinating writer, exact revision review or user waiver, approval binding, coding tier cap, authorization limits and recovery stop conditions visible in the entry point even after compaction. Reviewers receive only the scoped brief and permitted sources. Preserve records under changes/ and the existing local session register, separate from preferences.

At 220b900, current selected sections total 8,649 bytes common, 16,016 reviewer and 20,435 planner including headings. Baseline core is 32,250 bytes and orchestration adds 22,011. Today selective reading is already recommended. Measure both full-file and section-selected baselines.

Measure discovery, common, reviewer, planner and orchestration routes during implementation. Compare bytes and tokens using the same named tokenizer for both versions. Include the bridge, loaded templates and mandatory recommendation guidance. Report variable record, resolver and external skill costs separately. Keep repeated examples and reporting commands out of the common route, retain the populated header example, and investigate regressions before release.

## Review convergence

Apply these rules to tracked plan reviews. The coordinator proposes the effective limit and scope before launch. The user can set a different limit or stop at any time.

| Level | Evidence required | Action |
| --- | --- | --- |
| P0 | A violated requirement, authorization boundary or workflow invariant | Block |
| P1 | A realistic case likely to produce a materially incorrect result | Block |
| P2 | A local ambiguity safely resolvable within approved scope | Assign for implementation or defer |
| P3 | Optional improvement or speculative case | Reject with reason or defer |

Record the affected requirement, location, concrete failure, consequence and smallest sufficient fix for each defect. Verify findings against the source. Keep every disposition under §5. Preserve deferred items through §7 closure. Require explicit justification for scope expansion. A blocker stays open until resolved or explicitly accepted by the user within their authority.

1. Review the full committed revision set in a fresh session on a different model from the planner.
2. If revised, give another independent reviewer the new committed set, prior findings and diff. Check fixes, regressions and affected dependencies. Include any material scope expansion in the review.
3. For the final allowed round focus on P0/P1 only. A one-round limit still covers the full set. Each round names the exact revision set. Never pass planner conversation to reviewers.

Stop early when the current set is covered and no blockers remain. Report P2/P3 dispositions without rewriting the plan by default. Keep the existing §9 stop for new blockers introduced by the previous fix. Pause when blockers fail to decrease across two successive rounds or the agreed limit is reached with blockers or uncovered changes. Offer simplification, an explicitly authorized extension or a user waiver of review for identified revisions. A waiver alone cannot clear a blocker or authorize implementation. Never reset the count on resume. Other approval conditions in §6 still apply.

Replace the four-round default with three in all references, examples and recovery logic for new cycles. Retain the agreed limit in the register. Recover earlier cycles under their original terms. Test clean first pass, P2-only, changed revision at the limit, stagnation and interrupted rounds.

## Settings contract

Use strict UTF-8 JSON for a small declarative file with a standard library parser. No comments, command strings, prompt fragments, secrets, hooks or launch permissions. Read user settings only when recommending a reviewer, offering or running sessions or explicitly checking configuration. Resolve on the coordinating host. Do not copy preferences into briefs, repositories or remote homes.

```json
{
  "version": 1,
  "review": {"max_rounds": 3, "follow_up_scope": "delta"},
  "harness": ["rex", "herdr", "builtin"],
  "agents": ["codex", "claude"],
  "roles": {
    "plan": {"agent":"codex","model":"gpt-6.3","effort":"high"},
    "review": {"agent":"claude","model":"fable","effort":"medium"}
  }
}
```

Illustrative values only. Location is `$XDG_CONFIG_HOME/change-flow/preferences.json` for absolute nonempty XDG_CONFIG_HOME, otherwise `~/.config/change-flow/preferences.json`. Never create on read. Document explicit setup with private permissions. Optional project configuration lives at `<git-toplevel>/.change-flow/project.json`, tracked, e.g.

```json
{"version":1,"history":["docs/plans/"],"agents":["claude","codex"]}
```

Use the selected worktree root only. Each participant reads local instructions and checks legacy exclusions. Keep the history line in the bridge as a durable fallback even when project.json mirrors it. Honor the union of exclusions from instructions, validated project metadata and brief. Never infer enrollment or convert historical plans from their location. Coordinator settings select launches.

Both layers accept the following fields. Require integer version 1. Everything else is optional. Only the project may set history, a list of safe repository-relative directories.

- `review` accepts a positive integer `max_rounds` and `follow_up_scope` of `delta` (default) or `full`. Resolve each independently. Keep the blocking threshold and stagnation stop fixed so project settings cannot weaken them.
- `harness` and `agents` are ordered, unique, nonempty lists. Harness IDs are rex, herdr, builtin and headless. Configured agent IDs throughout v1 are codex, claude, vibe and agy. Other explicitly requested tools require manual capability checks.
- `roles` maps plan, review, implement, code_review or research to a complete agent, model and effort tuple. Model and effort accept null for a disclosed provider default. Validate model identifiers against installed tools. Map low, medium and high within role limits. Allow xhigh or max only for supported hard plan reviews.
- Optional `tiers` maps agent IDs to model-to-tier hints (low, mid, high). Merge per agent/model. Confirm actual tiers against provider evidence. Ask if unclear. Preferences cannot reclassify the highest or most expensive model to bypass coding restrictions.

### Selection

Use the explicit request, then personal settings, project settings, legacy hints and workflow defaults in that order. Resolve the harness separately. Use the first available preferred harness, falling back to Rex, herdr inside its own pane, built-in agents and headless in that order. Automatically load the selected harness skill when applicable. Verify explicit Rex session and pane targets.

For each role take the first layer containing that tuple or an agent list. Prefer the tuple within that layer. Otherwise propose a suitable listed agent in order with §9 defaults. For example, personal agents [codex] wins over a project Claude review tuple. A specific agent override drops incompatible model and effort. Report unavailable choices and propose an eligible alternative under §9. Never silently change confirmed tools or explicit selections.

Verify model identity including aliases, effort, permissions and role eligibility before and after each run. Prefer another provider for plan review and require a different model. Use low to medium coding effort by default and never the highest. The highest or most expensive coding model tier requires an explicit task-specific request. A supported medium review preference can override the ordinary high effort default.

With the example above, “run the review loop” proposes Rex and Claude Fable medium without needing a Rex reminder. Name agents, scope, layout, limit and stop conditions. Ask only for missing consent. Preferences never authorize sessions, remote access, implementation, review waivers or publication.

### Resolver

The coordinator runs `python3 -I <skill>/scripts/resolve.py project --root <root>` for project history and `select <role> --root <root>` for recommendations, including manual reviewer selection. Return only relevant JSON preferences, review settings, harness and sources. The coordinator applies explicit requests, eligibility checks and defaults. Workers receive only the resulting assignment and necessary context.

Use the Python standard library. Limit each file to 8 KiB. Reject duplicate or unknown keys and IDs, invalid types, unsupported versions, unsafe paths and option-like model names. Treat values as data and never evaluate them as shell commands. Missing files are normal. Ignore malformed layers with a diagnostic identifying the file and field without echoing values. If Python is absent or denied, report unavailable preferences and use explicit instructions and workflow defaults.

## Delivery sequence and checks

1. Map existing rules and templates to the package. Update paths, briefs, review template and stopping rules. Preserve v1.2.0 requirements except the documented review changes, preference precedence and user-selected layout. Test links, header parsing and role-specific reading.
2. Implement the resolver. Test missing and invalid files, XDG fallback, precedence, unavailable harnesses, provider changes, same-model aliases, coding limits, untrusted settings and missing Python. Verify no configuration can initiate a launch.
3. Add repository `scripts/install.sh --target codex|claude`. Install a tagged bundle at `${CODEX_HOME:-$HOME/.codex}/skills/change-flow` or `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/change-flow`. Support dry run and explicit replacement of managed copies only. Test discovery, upgrade and removal in isolated homes without touching records or preferences.
4. Identify the release in SKILL.md and briefs. Check that delegated clients can read the same release, including remote and restricted workers. Supply the matching rules and templates in the brief if needed. Stop delegation if unavailable. Defer release pinning, archives and automatic recovery. Keep existing vendored changes on their original instructions until finished or explicitly migrated.
5. Update README with configuration, adoption, removal and a short AGENTS.md bridge imported by CLAUDE.md where needed. Keep unrelated rules and identify historical paths and active vendored IDs explicitly. Suggested bridge for new work follows.

   > Use change-flow for tracked work and check its thresholds before substantial untracked work. Reload the skill and record on resume or compaction. Preserve human-only input.md. Use the change records instead of duplicate plans. Require independent different-model review of committed plans unless the user waives it. Bind approval to exact revisions. Launch only authorized phases in confirmed tools. Respect coding tier limits. Include the change ID in branches, commits and PR titles. Follow scoped handoffs and local instructions. Report a missing skill before tracked work.

6. Exercise discovery in both clients from enrolled and unrelated projects. Verify a tiny fix stays untracked, a shared contract prompts, an explicit standalone task works, revised plans lose coverage, failed evidence stays visible and unresolved follow-ups prevent closure. Use simulated adapters for multi-repo, remote and interrupted cycles. Test denied reads, mismatched versions, unauthorized launches and duplicate rounds.

Out of scope for this release are automated historical release management, exhaustive provider ranking and extra workflow roles. Revisit only with a demonstrated need.

## Review outcome

Seven Claude Fable reviews informed r1–r8. The user requested simplification and a final blocking-only check, adding an independent Mistral review. This r9 is the shared review target.
