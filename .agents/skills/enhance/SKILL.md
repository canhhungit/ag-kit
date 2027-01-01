---
name: enhance
description: "Add or update features in an existing application: understand current state, plan the change, apply it with the right specialists, and verify."
when_to_use: "When adding a feature to, updating, or iterating on an existing codebase, or when /enhance is invoked. NOT for new applications; use create."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash, Agent
version: 1.1.0
requires_agents: code-archaeologist
requires_skills: plan-writing, sonar-code-quality, clean-code, verify, create
artifact_outputs: change-plan, changed-files, verification-report
---

# Enhance — Iterative Development

Treat any text typed after `/enhance` as the requested change.

1. **Understand the current state.** Run `python .agents/scripts/session_manager.py info`, then read the affected features and stack.
2. **Choose the level and plan.** Use the levels in the `plan-writing` skill. Small changes need only a 1-3 line Definition of Done. Otherwise list new and changed files, dependencies, and scope. Follow [feature building](../create/feature-building.md) for larger features.
3. **Get approval for Medium and Large changes.** Large changes also need an independent red team and a revised plan first. Small changes proceed directly.
4. **Apply** with the matching specialists, following existing patterns. If the UI changes, stay within `DESIGN.md`.
5. **Verify** each Definition of Done item with the `verify` skill, compare the changed files and commands with the high-risk list, and refresh the preview if it is running.

Example plan summary:

```
To add the admin panel:
- New files: admin routes, components, and access control
- Updates: navigation, auth middleware
- Scope: moderate (touches auth and routing)

Should I start?
```

## Cautions

- Point out requests that conflict with the project, such as adding Firebase to a PostgreSQL app, before changing anything.
- Commit only when the user asks.
