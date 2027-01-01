# Plan Template

Sections marked (Large) are optional for Medium plans. Remove sections that do not apply.

```markdown
# [Task name]

**Level:** Medium | Large - [one-sentence reason]
**Status:** Draft | Red-teamed | Approved | Done

## Goal
[What changes for the user or system, and why]

## Definition of Done
| # | Criterion | Check | Expected |
|---|-----------|-------|----------|

**Out of scope:** [items]

## Current state
- Verified: [fact] - [file:line or command output]
- Assumed: [assumption] - [how and when it will be checked]

## Approach
[Chosen approach. For Large, the main alternative and why it was not chosen]

## Tasks
- [ ] 1. [Specific action]
  - Files: [paths]
  - Owner: [agent]   Depends on: [task or none]
  - Verify: [command or observation and expected result]
  - Rollback: [how to undo, or "cannot be undone"] (Large)

## Risks (Large)
| Risk | Signal that it is happening | Response |
|------|-----------------------------|----------|

## Red team findings (Large)
Reviewer: [agent or model, independent: yes/no]   Rounds: [n]

| # | Severity | Finding and evidence | Decision | Change or reason |
|---|----------|----------------------|----------|------------------|

## Result
| DoD # | Evidence | Done |
|-------|----------|------|
```
