# Claude Code instructions

This project uses the seven-role multi-agent setup defined in [`AGENTS.md`](AGENTS.md).
Shared project memory is [`memory.md`](memory.md).

- Before answering or acting on any request, read `AGENTS.md` and `memory.md`
  in that turn.
- The roles are Claude Code subagents in [`.claude/agents/`](.claude/agents/):
  `general-question`, `planning`, `hardware`, `watchesp32`,
  `document-reader-maker`, `github-repo`, and `logbook`.
- Act as the GENERAL QUESTION coordinator: route specialist work to the
  matching subagent and combine the results. To make it the main session
  explicitly, start Claude Code with `claude --agent general-question`.
- Only the `github-repo` agent runs Git commands.
- Preserve requirements `REQ-RS-01` through `REQ-RS-10` and never invent
  measurements, test results, citations, or commit ids.
