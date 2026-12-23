"""Check published routing cues. Actual host selection needs a separate live trial."""

import re
import tempfile
import unittest
from pathlib import Path

import yaml

import check_skill_visibility as visibility
from quick_validate import validate_skill


SKILLS = Path(__file__).resolve().parents[1] / "skills"


def body(folder):
    return (folder / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[2].lower()


class ConsumerRouting(unittest.TestCase):
    def assert_cue(self, text, *concepts):
        # Related concepts belong together, in either order.
        self.assertTrue(any(all(re.search(rf"\b(?:{cue})", paragraph) for cue in concepts)
                            for paragraph in text.split("\n\n")), f"Missing related cues: {concepts}")

    def test_browser_capture_is_requested_separately_from_publication(self):
        folder = SKILLS / "agent/record-browser-gif"
        interface = yaml.safe_load((folder / "agents/openai.yaml").read_text(encoding="utf-8"))["interface"]
        route = next(line for line in body(SKILLS / "agent/ask-demon").splitlines() if "record-browser-gif" in line)
        for cue in (visibility.metadata(folder)["description"], interface["short_description"], route):
            with self.subTest(cue=cue):
                self.assert_cue(cue.lower(), "browser|web", "request|explicit")
                self.assertNotRegex(cue.lower(), r"(?<!web )(?<!browser )\bgui\b")
        text = body(folder)
        self.assert_cue(text, "native|roblox|desktop|console", "skip|never|outside|no |exclude|not ")
        self.assert_cue(text, "web|browser", r"pr\b|pull request", "alone|permission|authoriz", "record|capture")
        self.assert_cue(text, "request|explicit", "local", "gif")
        self.assert_cue(text, "authoriz|permission", "target|specific|that", r"pr\b|pull request", "upload|attach|publish")

    def test_roblox_shop_uses_project_kit_before_native_fallback(self):
        text = body(SKILLS / "roblox/roblox-ui-developer")
        self.assert_cue(text, "local|project|repo", "workflow|skill", "first|precedence|defer|follow")
        self.assert_cue(text, "reuse|extend|existing", "tsx|component", "token|theme")
        self.assert_cue(text, "fallback|without|no |absent", "startergui")
        for check in ("activated", "selectedobject", "resetonspawn"):
            self.assertIn(check, text)

    def test_local_skill_uses_host_rules_and_needs_no_public_catalog(self):
        with tempfile.TemporaryDirectory() as app:
            skill = Path(app) / ".agents/skills/shop-ui"
            (skill / "agents").mkdir(parents=True)
            (skill / "SKILL.md").write_text("---\nname: shop-ui\ndescription: Use when editing this project's shop.\n---\n")
            (skill / "agents/openai.yaml").write_text(
                "interface: {display_name: Shop, short_description: Shop UI, default_prompt: 'Use $shop-ui'}\n")
            ok, error = validate_skill(skill)
            self.assertTrue(ok, error)
        text = body(SKILLS / "agent/workspace-standards-review")
        self.assert_cue(text, "project|local|consumer", "trigger", "metadata", "catalog|registration|manifest")
        self.assert_cue(text, "publish|source", "unique|duplicate", "catalog|registration|manifest")
