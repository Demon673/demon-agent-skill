import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path


class TrialTests(unittest.TestCase):
    def test_offline_matrix(self):
        script = Path(__file__).with_name("skill_trials.py")
        plan = subprocess.check_output([sys.executable, script], text=True)
        rows = [json.loads(line) for line in plan.splitlines()]
        expected = {(host, pack, task): 3 for host in ("codex", "claude", "agy")
                    for pack in ("none", "roblox", "full") for task in ("routine", "domain")}
        self.assertEqual(Counter((r["host"], r["pack"], r["task"]) for r in rows), expected)
        for row in rows:
            self.assertEqual(row["status"], "planned")
            self.assertEqual(len(row["entries"]), {"none": 0, "roblox": 3, "full": 24}[row["pack"]])

    def test_evidence_requires_answer_marker(self):
        from skill_trials import evidence
        data = [{"item": {"type": "command_execution", "command": "cat roblox-ui-developer/SKILL.md",
                          "aggregated_output": "TAG_123"}},
                {"item": {"type": "agent_message", "text": "SelectedObject"}},
                {"type": "turn.completed", "usage": {"input_tokens": 42, "cached_input_tokens": 8}}]
        observed = evidence("codex", data, {"roblox-ui-developer": "TAG_123"}, "SelectedObject")
        self.assertTrue(observed["success"])
        self.assertEqual(observed["loaded"], [])
        self.assertEqual(observed["attempts"], ["roblox-ui-developer"])
        self.assertEqual(observed["cache_read"], 8)
        self.assertIsNone(observed["visible"])

    def test_claude_reports_visibility_and_load_separately(self):
        from skill_trials import evidence
        markers = {"roblox-ui-developer": "TAG_7", "show-me": "TAG_9"}
        events = [{"type": "system", "skills": ["roblox-ui-developer", "unrelated"], "model": "test"},
                  {"type": "assistant", "message": {"content": [
                      {"type": "tool_use", "name": "Skill", "input": {"skill": "roblox-ui-developer"}}]}},
                  {"type": "result", "result": "SelectedObject TAG_7", "usage": {"cache_read_input_tokens": 0}}]
        result = evidence("claude", events, markers, "SelectedObject")
        for field in ("visible", "attempts", "loaded"):
            self.assertEqual(result[field], ["roblox-ui-developer"])
        self.assertTrue(result["success"])
        self.assertEqual(result["cache_read"], 0)
        self.assertIsNone(result["input_tokens"])

    def test_missing_or_incomplete_responses_are_blocked(self):
        from skill_trials import evidence
        for host, events in (("codex", [{"type": "turn.failed"}]),
                             ("claude", [{"type": "result", "is_error": True, "result": "blocked"}]),
                             ("agy", [{"status": "SUCCESS", "response": ""}])):
            with self.subTest(host=host):
                self.assertEqual(evidence(host, events, {}, "3")["status"], "blocked")
