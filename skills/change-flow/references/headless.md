# Headless adapter

A headless agent command in a background shell. Check the command's `--help`; flags, permissions and resume are in [agents.md](agents.md). Briefs, register and checks: [run.md](run.md).

```sh
# Set these first; brief and result are absolute paths.
: "${repo:?}" "${brief:?}" "${result:?}" "${model:?}" "${effort:?}"
(cd "$repo" && codex exec -m "$model" -c "model_reasoning_effort=$effort" -s read-only -o "$result" - < "$brief")
```

- Pass the brief by file or stdin, set the working directory explicitly, and send the final message to a file outside the repository.
- Wait for the process to exit rather than polling. A denied action may still exit 0, so run the checks.
- Register host, PID, start time and conversation ID: the process can outlive your conversation.
- Tell the user these agents run out of sight and report each round.
