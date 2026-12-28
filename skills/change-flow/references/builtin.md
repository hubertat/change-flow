# Built-in subagent adapter

Use when the agent tool can start a subagent on a chosen model without the current conversation. Its documentation outranks this note. Briefs, register and checks: [run.md](run.md).

- Claude Code: use the Agent tool with the brief as prompt and an explicit `model`. Never a fork for a reviewer: it inherits the planning conversation and model.
- If the model cannot be chosen or confirmed different from the planner's, it cannot review. Disclose an effort that cannot be set.
- Tell the user these agents run out of sight and report each round.
- Returned rounds go through "Recording a round returned as text" in [run.md](run.md).
- Register the subagent or task ID. Stop a running one through the tool that started it. A tool report of completion is evidence it stopped; a lost conversation is not.
