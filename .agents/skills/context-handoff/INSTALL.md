# Install globally on your workstation

Requires Python 3.11+ recommended; macOS/Linux tested. No system administrator privilege required.

1. The skill ships with AG Kit at `.agents/skills/context-handoff/`. Global installation is optional.
2. In a terminal, change to that folder and run:

```bash
python3 scripts/install_global.py --targets all
```

Or install only one platform:

```bash
python3 scripts/install_global.py --targets antigravity
python3 scripts/install_global.py --targets claude
python3 scripts/install_global.py --targets codex
```

3. Restart the affected coding agent. Review the files listed below.

## Global changes

| Platform | Global files written |
| --- | --- |
| Antigravity | `~/.gemini/config/skills/context-handoff/`, `~/.gemini/config/rules/context-handoff.md`, `~/.gemini/config/hooks.json` |
| Claude Code | `~/.claude/skills/context-handoff/`, `~/.claude/CLAUDE.md`, `~/.claude/settings.json` |
| Codex | `~/.agents/skills/context-handoff/`, `~/.codex/AGENTS.md`, `~/.codex/config.toml` |

Config files are merged instead of replaced. The installer creates `.bak-...` files for modified configs. Do not run the installer with elevated privileges.

## Exact 95% limitations

- Codex: `model_post_turn_compact_threshold_percent = 95` triggers after a turn; earlier native compaction can still occur during a turn.
- Claude Code: `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=95` is subject to native limits and may compact below 95%.
- Antigravity: native auto-compaction is supported, but no documented exact 95% trigger in its public skills/hooks interface. The rule is best-effort; it cannot call `/compact` by itself.

## Checkpoint behavior

Claude Code's `PostCompact` hook writes a managed `.ai-session/SESSION.md` inside the project using the compact summary; global instructions ask other agents to create or read the same checkpoint when appropriate. Files are kept out of Git by adding `.ai-session/` to that repository's private `.git/info/exclude`, where possible. No project `.gitignore` changes are made. Inspect every checkpoint for private data before sharing; redaction is only best-effort.

For an immediate check, in a new chat with the coding agent ask:

> Apply `context-handoff`. Create a safe project checkpoint, verify it exists, and explain how native compaction works in this application.

For manual compaction, use the application's native `/compact` command when available.

## Rollback

Restore timestamped backup files created by the installer, remove the installed `context-handoff/` skill directories, and remove the managed rule blocks if desired. Preserve any other third-party hook entries. The installer never edits repository `.gitignore`.
