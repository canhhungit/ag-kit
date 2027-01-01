---
name: context-handoff
description: "Keep long sessions recoverable: summarize verbose output and finished phases, and save a verified .ai-session checkpoint across compaction or session switches."
when_to_use: "When a milestone is finished in long work, a checkpoint reminder appears, a session is long or repetitive, context is near full, native compaction is imminent, the user asks to summarize progress, or work moves to another session. NOT for short sessions."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
version: 2.0.0
---

# Context Handoff

## Objective
Keep an accurate, compact, recoverable record of unfinished work across context compaction or fresh sessions. Checkpoint at milestones instead of waiting for a percentage: hosts can compact early and without warning. A skill cannot independently inspect token usage or invoke a host-only `/compact` command.

## Checkpoint files
Each agent writes only its own file, so parallel sessions in different agents do not overwrite each other:

| Agent | File |
|-------|------|
| Claude Code | `.ai-session/SESSION-claude.md` |
| Antigravity | `.ai-session/SESSION-antigravity.md` |
| Codex | `.ai-session/SESSION-codex.md` |

Any agent may read all of them, including the older shared `.ai-session/SESSION.md`. Never edit another agent's file. If your file describes different unfinished work from another conversation, keep that part under its own heading instead of replacing it.

## Workflow
1. **Checkpoint at the right time.** Save after a finished milestone, after a commit, before a risky or long step, when a checkpoint reminder appears, and when the user asks. If the host exposes authoritative context usage, also save at 80%. Otherwise say the usage is unknown. Do not estimate percentages from message count or transcript bytes, and do not save after every small step.
2. **Capture the state.** Create or refresh your own checkpoint file in the active project, following `assets/SESSION_TEMPLATE.md`. Keep current goal, approved constraints, significant decisions with evidence, touched file paths, what has been verified, unresolved issues, attempted failures, and one next action. Use exact paths and reproducible test commands. Do not invent verification results.
3. **Keep it safe.** Never record secrets, credentials, tokens, cookies, customer PII, private keys or raw confidential logs. Refer to secret *variable names*, not values. Prefer local-only storage; keep `.ai-session/` out of Git with `.git/info/exclude` where applicable, never edit project `.gitignore` as a workaround.
4. **Verify the checkpoint.** Confirm that critical decisions are supported by real files or observed tool outputs. Check the written file exists and can be read. If the file is inaccessible, disclose that fact before relying on it. Avoid overwriting manually curated files.
5. **Compact using the host.** Do not type `/compact` as ordinary prose and claim it executed. If the environment exposes a native compaction action, use it. Otherwise let auto-compaction run, or tell the user exactly how to invoke `/compact` in the respective app. Don't silently start a new chat or close the user's session.
6. **Resume accurately.** Read the newest relevant checkpoint in `.ai-session/` in a new session; recheck repository status and pertinent files before proceeding. A checkpoint is a partial reconstruction, not perfect memory.

## Reducing context during a session

Summarize finished work before it crowds out current work. This changes what you carry forward; it does not invoke the host's compaction.

- **Large tool output (about 500+ lines):** restate it as match counts, key files with line numbers, and the facts that matter.
- **Completed phase:** replace the transcript with a 100-300 token summary of findings, decisions, and bug locations.
- **Keep:** decisions and why, file paths and line numbers, findings that affect ongoing work, and summarized test results or errors.
- **Drop:** tool-call details, full file contents, dead ends that no longer matter, and long stack traces beyond the message.

Compress at phase transitions, or immediately when you repeat yourself or the user says something was already discussed. Tell the user when you do it.

## Platform integration
- **Antigravity:** A SessionStart hook points to existing checkpoints. A PreInvocation hook reminds the agent at the start of the next turn after 40 model calls without a fresh checkpoint, or mid-turn after 80 (`CONTEXT_HANDOFF_REMIND_EVERY` changes this; `0` turns it off). Hooks do not receive the context percentage.
- **Claude Code:** Native auto-compaction and PreCompact/PostCompact hooks. The PostCompact hook persists the completed summary to `.ai-session/SESSION-claude.md`; the 95% environment hint is capped by Claude Code's internal compaction ceiling.
- **Codex CLI:** `model_post_turn_compact_threshold_percent = 95` can trigger compaction after a finished turn; built-in auto-compaction can occur sooner during a turn. This does not cause arbitrary mid-turn execution at exactly 95%.

Read `references/PLATFORMS.md` before installing hooks or claiming platform-specific behavior. See `assets/SESSION_TEMPLATE.md` for the handoff format. Installation is opt-in: `python3 scripts/install_global.py --targets all` from this skill folder; it modifies global agent configuration, so run it only when the user asks.
