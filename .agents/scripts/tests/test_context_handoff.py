from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "skills/context-handoff"


class ContextHandoffTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.project = self.base / "project"
        self.artifacts = self.base / "artifacts"
        self.project.mkdir()
        self.artifacts.mkdir()

    def run_hook(self, event_name, payload, every="3"):
        result = subprocess.run(
            [sys.executable, str(SKILL / "scripts/handoff_hooks.py"), event_name],
            input=payload if isinstance(payload, str) else json.dumps(payload),
            capture_output=True, text=True, timeout=10, check=False,
            env={**os.environ, "CONTEXT_HANDOFF_REMIND_EVERY": every},
        )
        self.assertEqual(0, result.returncode, result.stderr)
        return result.stdout.strip()

    def event(self, conversation="conv-1", invocation=0):
        return {
            "conversationId": conversation,
            "artifactDirectoryPath": str(self.artifacts),
            "workspacePaths": [str(self.project)],
            "cwd": str(self.project),
            "invocationNum": invocation,
        }

    def remind(self, conversation="conv-1", every="3", invocation=0):
        return json.loads(self.run_hook("antigravity-pre-invocation", self.event(conversation, invocation), every))

    def checkpoint(self, name):
        path = self.project / ".ai-session" / name
        path.parent.mkdir(exist_ok=True)
        path.write_text("notes\n", "utf-8")
        return path

    def test_reminder_fires_once_per_interval(self):
        outputs = [bool(self.remind()) for _ in range(9)]
        self.assertEqual([False, False, True] * 3, outputs)

    def test_reminder_waits_for_the_next_turn(self):
        self.assertEqual([{}] * 5, [self.remind(invocation=number) for number in range(1, 6)])
        self.assertTrue(self.remind(invocation=0))

    def test_very_long_turn_is_reminded_once_per_two_intervals(self):
        outputs = [bool(self.remind(invocation=number)) for number in range(1, 13)]
        self.assertEqual(([False] * 5 + [True]) * 2, outputs)

    def test_reminder_has_the_strict_hook_shape(self):
        self.remind(every="1")
        output = self.remind(every="1")
        self.assertEqual({"injectSteps"}, set(output))
        message = output["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn(".ai-session/SESSION-antigravity.md", message)
        # The rule tells the agent how to recognize the hook, so the prefix must match.
        prefix = "[context-handoff hook] Checkpoint reminder"
        self.assertTrue(message.startswith(prefix))
        self.assertIn(prefix, (SKILL / "assets/ANTIGRAVITY_RULE.md").read_text("utf-8"))

    def test_conversations_are_counted_separately(self):
        self.remind("a")
        self.remind("a")
        self.assertEqual({}, self.remind("b"))
        self.assertTrue(self.remind("a"))

    def test_fresh_checkpoint_resets_the_counter(self):
        self.remind()
        self.remind()
        path = self.checkpoint("SESSION-antigravity.md")
        future = path.stat().st_mtime + 5
        os.utime(path, (future, future))
        self.assertEqual([{}, {}], [self.remind(), self.remind()])
        self.assertTrue(self.remind())

    def test_reminder_can_be_disabled(self):
        self.assertEqual([{}] * 5, [self.remind(every="0") for _ in range(5)])

    def test_bad_input_fails_open(self):
        bad = ("", "not json", "[]", "{}", json.dumps({"conversationId": "../../x", "cwd": str(self.project)}),
               json.dumps({"conversationId": 5, "cwd": 7, "workspacePaths": "x"}))
        for payload in bad:
            with self.subTest(payload=payload):
                self.assertEqual("{}", self.run_hook("antigravity-pre-invocation", payload, "1"))

    def test_unwritable_state_stays_silent(self):
        (self.artifacts / "scratch").write_text("not a folder", "utf-8")
        self.assertEqual([{}] * 3, [self.remind(every="1") for _ in range(3)])

    def test_claude_writes_only_its_own_file(self):
        other = self.checkpoint("SESSION-antigravity.md")
        legacy = self.checkpoint("SESSION.md")
        self.run_hook("claude-postcompact", {"cwd": str(self.project), "compact_summary": "goal api_key=abc123"})
        text = (self.project / ".ai-session/SESSION-claude.md").read_text("utf-8")
        self.assertIn("goal", text)
        self.assertNotIn("abc123", text)
        self.assertEqual(["notes\n"] * 2, [other.read_text("utf-8"), legacy.read_text("utf-8")])

    def test_both_agents_see_every_checkpoint_newest_first(self):
        for age, name in enumerate(("SESSION-claude.md", "SESSION-antigravity.md", "SESSION.md")):
            path = self.checkpoint(name)
            os.utime(path, (1_700_000_000 - age, 1_700_000_000 - age))
        for event_name in ("claude-session-start", "antigravity-session-start"):
            with self.subTest(event=event_name):
                output = self.run_hook(event_name, self.event())
                positions = [output.index(f"/{name}") for name in ("SESSION-claude.md", "SESSION-antigravity.md", "SESSION.md")]
                self.assertEqual(sorted(positions), positions)

    def test_installer_keeps_other_settings_and_drops_claude_preapproval(self):
        home = self.base / "home"
        config = home / ".gemini/config"
        config.mkdir(parents=True)
        (config / "hooks.json").write_text(json.dumps({"mine": {"Stop": []}}), "utf-8")
        (home / ".claude").mkdir()
        (home / ".claude/CLAUDE.md").write_text("my own rule\n", "utf-8")
        for _ in range(2):
            subprocess.run(
                [sys.executable, str(SKILL / "scripts/install_global.py"), "--home", str(home)],
                check=True, capture_output=True, timeout=30,
            )
        hooks = json.loads((config / "hooks.json").read_text("utf-8"))
        self.assertEqual({"mine", "context-handoff"}, set(hooks))
        self.assertEqual({"SessionStart", "PreInvocation"}, set(hooks["context-handoff"]))
        rules = (home / ".claude/CLAUDE.md").read_text("utf-8")
        self.assertIn("my own rule", rules)
        self.assertEqual(1, rules.count("# Context checkpoint policy"))
        self.assertNotIn("allowed-tools:", (home / ".claude/skills/context-handoff/SKILL.md").read_text("utf-8"))
        self.assertIn("allowed-tools:", (config / "skills/context-handoff/SKILL.md").read_text("utf-8"))


if __name__ == "__main__":
    unittest.main()
