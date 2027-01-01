---
name: context-handoff
description: "Keep long sessions recoverable: summarize verbose output and finished phases, and save a verified .ai-session/SESSION.md checkpoint across compaction or session switches."
when_to_use: "When a session is long or repetitive, context is near full, native compaction is imminent, the user asks to summarize progress, or work moves to another session. NOT for short sessions."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
version: 1.0.0
---

# Context Handoff

## Objective
Keep an accurate, compact, recoverable record of unfinished work across context compaction or fresh sessions. Target a *measured* 95% context threshold where supported by the host. A skill cannot independently inspect token usage or invoke a host-only `/compact` command.

## Workflow
1. **Detect safely.** If the host exposes authoritative context usage, compare used/context capacity against 0.95. If not exposed, explicitly state that the exact threshold is unknown. Rely on the host's native automatic compaction, and checkpoint on major milestones or on explicit user request. Do not estimate percentages from message count or transcript bytes.
2. **Capture the state.** Create or refresh `.ai-session/SESSION.md` in the active project, following `assets/SESSION_TEMPLATE.md`. Keep current goal, approved constraints, significant decisions with evidence, touched file paths, what has been verified, unresolved issues, attempted failures, and one next action. Use exact paths and reproducible test commands. Do not invent verification results.
3. **Keep it safe.** Never record secrets, credentials, tokens, cookies, customer PII, private keys or raw confidential logs. Refer to secret *variable names*, not values. Prefer local-only storage; keep `.ai-session/` out of Git with `.git/info/exclude` where applicable, never edit project `.gitignore` as a workaround.
4. **Verify the checkpoint.** Confirm that critical decisions are supported by real files or observed tool outputs. Check the written file exists and can be read. If the file is inaccessible, disclose that fact before relying on it. Avoid overwriting manually curated files.
5. **Compact using the host.** Do not type `/compact` as ordinary prose and claim it executed. If the environment exposes a native compaction action, use it. Otherwise let auto-compaction run, or tell the user exactly how to invoke `/compact` in the respective app. Don't silently start a new chat or close the user's session.
6. **Resume accurately.** Read `.ai-session/SESSION.md` in a new session; recheck repository status and pertinent files before proceeding. A checkpoint is a partial reconstruction, not perfect memory.

## Reducing context during a session

Summarize finished work before it crowds out current work. This changes what you carry forward; it does not invoke the host's compaction.

- **Large tool output (about 500+ lines):** restate it as match counts, key files with line numbers, and the facts that matter.
- **Completed phase:** replace the transcript with a 100-300 token summary of findings, decisions, and bug locations.
- **Keep:** decisions and why, file paths and line numbers, findings that affect ongoing work, and summarized test results or errors.
- **Drop:** tool-call details, full file contents, dead ends that no longer matter, and long stack traces beyond the message.

Compress at phase transitions, or immediately when you repeat yourself or the user says something was already discussed. Tell the user when you do it.

## Platform integration
- **Antigravity:** Global rule and SessionStart hook may load a checkpoint. Its native automatic compaction cannot be forced to exactly 95% via the currently documented skill/hook API.
- **Claude Code:** Native auto-compaction and PreCompact/PostCompact hooks. The PostCompact hook can persist the completed summary to `.ai-session/SESSION.md`; the 95% environment hint is capped by Claude Code's internal compaction ceiling.
- **Codex CLI:** `model_post_turn_compact_threshold_percent = 95` can trigger compaction after a finished turn; built-in auto-compaction can occur sooner during a turn. This does not cause arbitrary mid-turn execution at exactly 95%.

Read `references/PLATFORMS.md` before installing hooks or claiming platform-specific behavior. See `assets/SESSION_TEMPLATE.md` for the handoff format. Installation is opt-in: `python3 scripts/install_global.py --targets all` from this skill folder; it modifies global agent configuration, so run it only when the user asks.
