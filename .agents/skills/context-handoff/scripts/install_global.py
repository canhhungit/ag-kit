#!/usr/bin/env python3
"""Opt-in, idempotent global installation for Antigravity, Claude Code, Codex."""
import argparse
import datetime
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import sys

NAME = 'context-handoff'
START = '<!-- context-handoff global managed start -->'
END = '<!-- context-handoff global managed end -->'
ROOT = Path(__file__).resolve().parents[1]


def backup(path):
    if path.exists():
        stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        dest = path.with_name(path.name + '.bak-' + stamp)
        shutil.copy2(path, dest)
        return dest
    return None


def write_text(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    old = path.read_text(encoding='utf8') if path.exists() else None
    if old == content:
        return False
    backup(path)
    path.write_text(content, encoding='utf8')
    return True


def write_json(path, doc):
    write_text(path, json.dumps(doc, ensure_ascii=False, indent=2) + '\n')


def load_json(path):
    if not path.exists():
        return {}
    doc = json.loads(path.read_text(encoding='utf8'))
    if not isinstance(doc, dict):
        raise ValueError(f'{path} is not a JSON object; refusing to modify')
    return doc


def write_managed_block(path, text):
    old = path.read_text(encoding='utf8') if path.exists() else ''
    block = START + '\n' + text.rstrip() + '\n' + END
    if START in old and END in old:
        new = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: block, old, count=1, flags=re.S)
    elif START in old or END in old:
        raise ValueError(f'Unpaired managed marker in {path}; refusing to edit')
    else:
        new = old.rstrip() + ('\n\n' if old.strip() else '') + block + '\n'
    write_text(path, new)


def install_skill(where):
    dst = where / NAME
    if ROOT == dst.resolve():
        print(f'Already running from installed skill: {dst}')
        return dst
    if dst.exists():
        if not dst.is_dir() or not (dst / '.context-handoff-installed').is_file():
            raise ValueError(f'{dst} already exists and is not installer-managed; refusing to overwrite')
        shutil.rmtree(dst)
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    (dst / '.context-handoff-installed').write_text('Installer managed.\n', encoding='utf8')
    print(f'Installed skill: {dst}')
    return dst


def hook_cmd(dst, event):
    if os.name == 'nt':
        # Use cmd-friendly quoting without shell metacharacters.
        return f'"{sys.executable}" "{dst / "scripts" / "handoff_hooks.py"}" {event}'
    return ' '.join([shlex.quote(sys.executable),
                     shlex.quote(str(dst / 'scripts' / 'handoff_hooks.py')), event])


def install_antigravity(home):
    dst = install_skill(home / '.gemini' / 'config' / 'skills')
    write_text(home / '.gemini' / 'config' / 'rules' / 'context-handoff.md',
               (ROOT / 'assets' / 'ANTIGRAVITY_RULE.md').read_text(encoding='utf8'))
    path = home / '.gemini' / 'config' / 'hooks.json'
    doc = load_json(path)
    if NAME in doc and not isinstance(doc[NAME], dict):
        raise ValueError('Existing Antigravity hook name collision')
    doc[NAME] = {'SessionStart': [{'type': 'command',
                                  'command': hook_cmd(dst, 'antigravity-session-start'),
                                  'timeout': 5}],
                 'PreInvocation': [{'type': 'command',
                                   'command': hook_cmd(dst, 'antigravity-pre-invocation'),
                                   'timeout': 5}]}
    write_json(path, doc)
    print('Antigravity: global skill, always-on rule, SessionStart hook, and periodic checkpoint reminder installed.')
    print('Antigravity: the reminder counts model calls; hooks do not receive the context percentage.')


def drop_allowed_tools(skill_file):
    """Claude Code treats allowed-tools as pre-approval, so never install it there."""
    text = skill_file.read_text(encoding='utf8')
    head, sep, body = text.partition('\n---\n')
    lines = [line for line in head.split('\n') if not line.startswith('allowed-tools:')]
    skill_file.write_text('\n'.join(lines) + sep + body, encoding='utf8')


def add_claude_hook(hooks, name, command):
    group = hooks.setdefault(name, [])
    if not isinstance(group, list):
        raise ValueError(f'Claude hook {name} has unexpected type')
    # Preserve third-party hooks, replace only our own hook with an identified command.
    kept = []
    for item in group:
        h = item.get('hooks', []) if isinstance(item, dict) else []
        if not any(isinstance(x, dict) and 'handoff_hooks.py' in x.get('command', '') for x in h):
            kept.append(item)
    kept.append({'hooks': [{'type': 'command', 'command': command, 'timeout': 10}]})
    hooks[name] = kept


def install_claude(home):
    dst = install_skill(home / '.claude' / 'skills')
    drop_allowed_tools(dst / 'SKILL.md')
    write_managed_block(home / '.claude' / 'CLAUDE.md',
                        (ROOT / 'assets' / 'GLOBAL_RULE.md').read_text(encoding='utf8'))
    path = home / '.claude' / 'settings.json'
    doc = load_json(path)
    env = doc.setdefault('env', {})
    if not isinstance(env, dict):
        raise ValueError('Claude env is not an object')
    env['CLAUDE_AUTOCOMPACT_PCT_OVERRIDE'] = '95'
    hooks = doc.setdefault('hooks', {})
    if not isinstance(hooks, dict):
        raise ValueError('Claude hooks is not an object')
    add_claude_hook(hooks, 'PreCompact', hook_cmd(dst, 'claude-precompact'))
    add_claude_hook(hooks, 'PostCompact', hook_cmd(dst, 'claude-postcompact'))
    add_claude_hook(hooks, 'SessionStart', hook_cmd(dst, 'claude-session-start'))
    write_json(path, doc)
    print('Claude Code: global skill, instructions, and lifecycle hooks installed.')
    print('Claude Code: 95 is a preference capped by the internal auto-compact window.')


def install_codex(home):
    install_skill(home / '.agents' / 'skills')
    write_managed_block(home / '.codex' / 'AGENTS.md',
                        (ROOT / 'assets' / 'GLOBAL_RULE.md').read_text(encoding='utf8'))
    path = home / '.codex' / 'config.toml'
    old = path.read_text(encoding='utf8') if path.exists() else ''
    # Prevent malformed config edits. Use stdlib TOML parser where available.
    try:
        import tomllib
        tomllib.loads(old)
    except ImportError:
        pass
    line = 'model_post_turn_compact_threshold_percent = 95'
    top = re.match(r'(?s)\A(.*?)(?=^\s*\[|\Z)', old, flags=re.M).group(1)
    pattern = r'(?m)^\s*model_post_turn_compact_threshold_percent\s*=\s*[^\n]*(?:\n|$)'
    if re.search(pattern, top):
        edited = re.sub(pattern, line + '\n', top, count=1) + old[len(top):]
    else:
        # Top-level key must be before the first table header.
        edited = line + '\n' + old
    try:
        import tomllib
        tomllib.loads(edited)
    except ImportError:
        pass
    write_text(path, edited)
    print('Codex: global skill and rule installed; post-turn auto-compact at 95% configured.')
    print('Codex: mid-turn compaction may happen earlier.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--targets', choices=['all', 'antigravity', 'claude', 'codex'], default='all')
    p.add_argument('--home', type=Path, default=Path.home(), help='Testing override: target user home')
    args = p.parse_args()
    home = args.home.expanduser().resolve()
    home.mkdir(parents=True, exist_ok=True)
    tasks = ([args.targets] if args.targets != 'all' else ['antigravity', 'claude', 'codex'])
    for name in tasks:
        if name == 'antigravity':
            install_antigravity(home)
        if name == 'claude':
            install_claude(home)
        if name == 'codex':
            install_codex(home)
    print('Installed configurations apply to future sessions; restart your agent if necessary.')


if __name__ == '__main__':
    main()
