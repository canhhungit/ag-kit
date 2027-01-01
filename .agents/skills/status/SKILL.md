---
name: status
description: "Show project, task, agent, and preview status in one short board."
when_to_use: "When the user asks for progress, current status, or what remains, or when /status is invoked."
allowed-tools: Read, Bash, Glob, Grep
version: 1.0.0
requires_agents: orchestrator
requires_skills: context-handoff, remember, preview
artifact_outputs: status-report
---

# Status — Project and Agent Board

Collect real data first:

- `python .agents/scripts/session_manager.py status`
- `python .agents/scripts/auto_preview.py status`
- the active `{task-slug}.md`, if one exists
- Antigravity `/agents` and `/tasks` for running work

Then report only what the data supports:

```
=== Project Status ===
Project: [name]   Type: [type]   Stack: [stack]
Done:      [completed items]
Pending:   [remaining items]

=== Agents ===
[agent] -> [completed | running | waiting]: [task]

=== Preview ===
[URL and health, or "not running"]
```

Write "unknown" for anything you could not determine. Do not estimate progress percentages.
