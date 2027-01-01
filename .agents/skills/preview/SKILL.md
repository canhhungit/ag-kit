---
name: preview
description: "Start, stop, and check the local development preview server."
when_to_use: "When the user wants to run, stop, restart, or check the local app preview, or when /preview is invoked. NOT for deployments; use deploy."
allowed-tools: Read, Bash
version: 1.0.0
requires_agents: frontend-specialist
requires_skills: verify
artifact_outputs: preview-status, runtime-findings
---

# Preview — Local Development Server

| Input | Command |
|-------|---------|
| `/preview` | `python .agents/scripts/auto_preview.py status` |
| `/preview start [port]` | `python .agents/scripts/auto_preview.py start [port]` (default 3000) |
| `/preview stop` | `python .agents/scripts/auto_preview.py stop` |
| `/preview restart` | Run `stop`, then `start` |
| `/preview check` | Run `status`, then request the URL and report the real response |

- Report the URL, project type, and health. Say ready only after the server responds.
- If the port is in use, offer another port. Do not stop a process this skill did not start unless the user agrees.
