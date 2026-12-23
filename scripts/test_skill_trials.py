import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path


class TrialTests(unittest.TestCase):
    def test_offline_matrix(self):
        script = Path(__file__).with_name("skill_trials.py")
        from skill_trials import safe_env
        plan = subprocess.check_output([sys.executable, script], text=True, env=safe_env())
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

    def test_unstaged_selection_and_partial_usage_survive_failure(self):
        from skill_trials import evidence
        name = "roblox-ui-developer"
        events = [{"skills": [name]}, {"item": None},
                  {"type": "assistant", "message": {"content": [
                      {"name": "Skill", "input": {"skill": name}}]}},
                  {"type": "result", "is_error": True, "usage": {"input_tokens": 5}}]
        result = evidence("claude", events, {}, "3")
        for field in ("visible", "attempts", "unexpected"):
            self.assertEqual(result[field], [name])
        self.assertEqual(result["input_tokens"], 5)
        self.assertEqual(result["status"], "blocked")
        self.assertNotIn("success", result)

    def test_trial_subprocess_environment(self):
        from skill_trials import safe_env
        self.assertEqual(safe_env(dict(PATH="bin", ApiKey="a", GITHUB_TOKEN="t",
                                       cli_password="p", SECRET="s", GIT_DIR="repo",
                                       GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="a", GIT_CONFIG_VALUE_0="b")), {"PATH": "bin"})

    def test_namespaced_catalog_calls_and_unavailable_telemetry(self):
        from skill_trials import evidence
        name = "pack:roblox-ui-developer"
        result = evidence("claude", [{"skills": [name]}, {"type": "assistant", "message": {
            "content": [{"name": "Skill", "input": {"skill": name}}]}},
            {"type": "result", "result": "3"}], {"roblox-ui-developer": "TAG_1"}, "3")
        self.assertEqual(result["unexpected"], [name])
        result = evidence("agy", [{"response": "3", "status": "SUCCESS",
                                    "usage": {"cache_read_tokens": 42}}], {}, "3")
        self.assertIsNone(result["unexpected"])
        self.assertEqual(result["cache_read"], 42)
        self.assertTrue(result["success"])
