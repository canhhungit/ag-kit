# Platform behavior and installation reference

Verified against vendor documentation available December 2026. Version differences can change behavior.

## Google Antigravity
- Global skills: `~/.gemini/config/skills/context-handoff/`.
- Global always-on rule: `~/.gemini/config/rules/context-handoff.md` with `trigger: always_on`.
- Global hooks: `~/.gemini/config/hooks.json`; SessionStart points to existing checkpoints; PreInvocation injects a periodic reminder. PreInvocation runs before every model call, so the hook keeps a counter per conversation in `artifactDirectoryPath/scratch/` and always fails open.
- Antigravity auto-compacts when nearing its context limit; `/compact` is a native user command. Its public hook input does not advertise an authoritative context percentage or an API for invoking `/compact` at exactly 95%. Do not claim strict 95% automation.
- CLI users can inspect `/context`, but running that slash command within a script is not documented as a token counter API.
- The CLI supports `AGY_CLI_AUTO_COMPACT_OVERRIDE` as a token count or percentage (agy changelog). Whether the desktop or mobile app honors it is not verified.
- Docs: https://antigravity.google/docs/commands/compact/ ; https://antigravity.google/docs/hooks/ ; https://antigravity.google/docs/rules/

## Claude Code
- Global skills: `~/.claude/skills/context-handoff/`.
- Global instructions: `~/.claude/CLAUDE.md` (a scoped managed block appended by installer).
- Global settings: `~/.claude/settings.json`. Installer merges PreCompact, PostCompact, and SessionStart hooks.
- PreCompact provides additional summary guidance; PostCompact receives `compact_summary` and saves it locally in `.ai-session/SESSION-claude.md` (managed files only).
- `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=95` expresses a preference, but official docs say higher numbers stop at the default auto-compact threshold. It is NOT an exact 95% trigger. Native compaction may happen sooner.
- Docs: https://code.claude.com/docs/en/hooks ; https://code.claude.com/docs/en/env-vars ; https://code.claude.com/docs/en/how-claude-code-works

## Codex CLI
- Global skill: `~/.agents/skills/context-handoff/`.
- Global instructions: `~/.codex/AGENTS.md`.
- `~/.codex/config.toml` supports `model_post_turn_compact_threshold_percent = 95`, which compacts AFTER a final response when a threshold is reached (the setting 0 disables it).
- Built-in auto-compaction may occur during a turn based on separate token limits. Do not claim exact 95% protection mid-turn.
- Docs: https://learn.chatgpt.com/docs/config-file/config-sample ; https://learn.chatgpt.com/docs/config-file/config-reference

## Safe file handling
- The installed Claude Code PostCompact hook writes only the provided compact summary, never the raw transcript. It applies best-effort regex redaction, not exhaustive DLP.
- `.ai-session/` stays inside the project and is excluded via the local `.git/info/exclude` when Git is available. Never commit a sensitive checkpoint.
- Installer preserves other config keys and makes timestamped backups before changes; inspect the diffs after installation.
