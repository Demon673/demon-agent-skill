import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import check_skill_visibility as visibility


class VisibilityTests(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.source = Path(sandbox.name) / "source"
        self.project = Path(sandbox.name) / "project"
        self.skill = self.source / "agent/example"
        (self.skill / "agents").mkdir(parents=True)
        (self.skill / "agents/openai.yaml").write_text("interface: {}\n")
        (self.skill / "SKILL.md").write_text("---\nname: example\n---\n")
        self.agents = self.project / ".agents/skills/example"
        self.claude = self.project / ".claude/skills/example"

    def test_source_only_cli(self):
        result = subprocess.run([sys.executable, "-B", visibility.__file__, "--json"],
                                cwd=self.source, capture_output=True, check=True, text=True)
        report = json.loads(result.stdout)
        self.assertEqual(len(report["skills"]), len(list(visibility.SOURCE.glob("*/*/SKILL.md"))))
        self.assertIn("unknown", report["notice"])
        self.assertEqual(report["shared_project_names"], [])
        self.assertEqual(report["issues"], [])

    def test_catalog_matches_both_guides(self):
        rows = visibility.inspect()["skills"]
        modes = {row["name"]: "M" if row["Codex"] == "manual-only" else "A" for row in rows}
        for row in rows:
            self.assertEqual(row["Claude"], row["Codex"])
            self.assertEqual(row["Antigravity"], "slash+unknown")
        for suffix in (".md", ".zh.md"):
            guide = visibility.SOURCE.parent / "docs" / ("skill-invocation" + suffix)
            entries = [line.split("|") for line in guide.read_text(encoding="utf-8").splitlines()
                       if line.startswith("| `")]
            self.assertEqual(len(entries), len(rows))
            self.assertEqual({entry[1].strip(" `"): entry[2].strip() for entry in entries}, modes)

    def test_project_examples_select_only_the_intended_skills(self):
        import fnmatch
        import shlex
        catalog = {row["name"] for row in visibility.inspect()["skills"]}
        for filename in ("README.md", "README.zh.md"):
            examples = (visibility.SOURCE.parent / filename).read_text(encoding="utf-8")
            groups = []
            for line in examples.splitlines():
                if line.startswith("npx skills@latest add ") and " --skill " in line:
                    args = shlex.split(line)
                    self.assertIn("--project", args)
                    patterns = args[args.index("--skill") + 1:]
                    groups.append({name for pattern in patterns for name in fnmatch.filter(catalog, pattern)})
            self.assertEqual(groups, [
                {"roblox-ui-developer", "roblox-luau-developer", "roblox-typescript-developer"},
                {"audit-implicit-state-machines", "pre-push-checks"},
                {"compare-visuals"}, {"record-browser-gif"},
            ])

    def test_visibility_flags_are_independent(self):
        row = visibility.inspect(self.source)["skills"][0]
        self.assertEqual((row["Codex"], row["Claude"], row["Antigravity"]),
                         ("user+auto", "user+auto", "slash+unknown"))
        (self.skill / "SKILL.md").write_text(
            "---\nname: example\nuser-invocable: false\ndisable-slash-command: true\n---\n")
        (self.skill / "agents/openai.yaml").write_text("policy: {allow_implicit_invocation: false}\n")
        report = visibility.inspect(self.source)
        row = report["skills"][0]
        self.assertEqual((row["Codex"], row["Claude"], row["Antigravity"]),
                         ("manual-only", "model-only", "hidden+unknown"))
        self.assertIn("model policy mismatch", report["issues"][0])

    def test_partial_project_checks_only_explicit_expectations_across_both_roots(self):
        self.project.mkdir()
        empty = visibility.inspect(self.source, self.project)
        self.assertEqual(empty["issues"], [])
        self.assertIn("No matching", empty["project_summary"])
        self.assertEqual(visibility.inspect(self.source, self.project, ["example"])["issues"],
                         ["missing expected skill example"])
        shutil.copytree(self.skill, self.claude)
        partial = visibility.inspect(self.source, self.project, ["example"])
        self.assertEqual(partial["project_skills"], ["example"])
        self.assertEqual(partial["issues"], [])
        self.assertFalse(self.agents.exists())

    def test_cli_repeat_expect_and_empty_project(self):
        self.project.mkdir()
        result = subprocess.run([sys.executable, "-B", visibility.__file__, "--json",
                                 "--project", str(self.project), "--expect", "ask-demon", "--expect", "show-me"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["issues"],
                         ["missing expected skill ask-demon", "missing expected skill show-me"])

    def test_project_reports_drift_and_duplicate_names_without_repair(self):
        shutil.copytree(self.skill, self.agents)
        shutil.copytree(self.skill, self.claude)
        report = visibility.inspect(self.source, self.project)
        self.assertEqual(report["issues"], [])
        self.assertEqual(report["shared_project_names"], ["example"])
        self.claude.rename(self.claude.with_name("other"))
        shutil.copytree(self.skill, self.claude)
        (self.claude / "extra.py").write_text("pass")
        self.agents.rename(self.project / "unrelated")
        issues = "\n".join(visibility.inspect(self.source, self.project)["issues"])
        self.assertNotIn("missing", issues)
        for problem in ("content drift", "duplicate name", "possible override"):
            self.assertIn(problem, issues)
        self.assertFalse(self.agents.exists())
        self.assertTrue((self.claude / "extra.py").exists())

    def test_project_links_only_allow_known_source_or_project(self):
        self.agents.parent.mkdir(parents=True)
        self.claude.parent.mkdir(parents=True)
        try:
            self.agents.symlink_to(self.skill, target_is_directory=True)
            self.claude.symlink_to(self.source, target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        issues = visibility.inspect(self.source.resolve(), self.project)["issues"]
        self.assertEqual(issues, [".claude/skills/example: external link skipped"])
