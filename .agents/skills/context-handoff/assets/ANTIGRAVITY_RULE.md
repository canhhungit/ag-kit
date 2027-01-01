---
trigger: always_on
description: Maintain safe project continuity when context is near its limit.
---

# Context checkpoint policy

When context pressure is visible or compaction is imminent, apply `context-handoff`. If reliable context usage is available and >=95%, first save a concise `.ai-session/SESSION.md` with decisions, changed files, verified results, failed approaches, and exact next step. When an exact percentage isn't exposed, never claim it is 95%; rely on native Antigravity auto-compaction and make checkpoints at major milestones. Do not pretend executing `/compact` as ordinary text invokes the native command. On a new session, read the checkpoint and verify repository state. Never store secrets or customer PII.
