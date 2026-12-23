"""Exercise Dota project detection and Unreal string extraction through their CLIs."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILLS = Path(__file__).resolve().parents[1] / "skills"
DOTA = SKILLS / "dota2/dota2-custom-game-dev/scripts"
TSTL = DOTA / "detect_tstl_project.py"
SOLID = DOTA / "detect_solid_panorama_project.py"
UNREAL = SKILLS / "unreal/unreal-blueprint-analyzer/scripts/extract_uasset_strings.py"


def run_json(script, *args):
    return json.loads(subprocess.check_output([sys.executable, "-B", str(script), *args], timeout=15))


class EngineHelperTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_missing_and_invalid_packages_are_distinct(self):
        package = self.root / "package.json"
        for detector in (TSTL, SOLID):
            self.assertFalse(run_json(detector, self.root)["package"]["found"])
        for content in ('{"name":', '[]', '{"scripts":{"build":42}}'):
            package.write_text(content, encoding="utf-8")
            for detector in (TSTL, SOLID):
                with self.subTest(detector=detector.name, content=content):
                    result = run_json(detector, self.root)["package"]
                    self.assertTrue(result["error"])
                    self.assertEqual(Path(result["path"]), package.resolve())

    def test_jsonc_preserves_string_literals_and_false_or_empty_overrides(self):
        (self.root / "package.json").write_text(
            '{"name":"https://example.org/,}", /* scripts */ "scripts":{"build":"tstl","solid":"rollup"},}',
            encoding="utf-8-sig",
        )
        (self.root / "tsconfig.json").write_text(
            '{"noImplicitSelf":true,"luaPlugins":["outer"],// overrides\n'
            '"tstl":{"noImplicitSelf":false,"luaPlugins":[],},}',
            encoding="utf-8",
        )
        tstl = run_json(TSTL, self.root)
        config, = tstl["tsconfig"]
        self.assertIs(config["noImplicitSelf"], False)
        self.assertEqual(config["luaPlugins"], [])
        self.assertEqual(tstl["package"]["tstlScripts"], {"build": "tstl"})
        solid = run_json(SOLID, self.root)
        self.assertEqual(solid["package"]["solidScripts"], {"solid": "rollup"})
        for result in (solid, tstl):
            self.assertEqual(result["package"]["name"], "https://example.org/,}")

    def test_unreal_minimum_and_per_category_json_limits(self):
        asset = self.root / "fixture.uasset"
        data = b"abc\x00ABCD\x00LongName1\x00LongName2\x00\x00" + "XYZ\0WideName3\0BeginPlay".encode("utf-16le")
        asset.write_bytes(data)
        full = run_json(UNREAL, asset, "--json", "--min", "3")
        self.assertEqual(full["categories"]["identifiers"], ["abc", "ABCD", "LongName1", "LongName2", "XYZ", "WideName3"])
        limited = run_json(UNREAL, asset, "--json", "--min", "8", "--limit", "1")
        self.assertEqual(limited["string_count"], 4)
        self.assertEqual(limited["category_counts"]["identifiers"], 3)
        self.assertEqual(limited["categories"]["identifiers"], ["LongName1"])
        self.assertEqual(limited["categories"]["blueprint_clues"], ["BeginPlay"])
        self.assertEqual(asset.read_bytes(), data)

    def test_unreal_paths_take_priority_over_events_and_generic_resource_names(self):
        asset = self.root / "clues.uasset"
        paths = ["/Game/InputAction_Jump", "WidgetAnimation.uasset", "BP_InputAction_C"]
        events = ["InputAction_Jump", "WidgetAnimation_Roll", "BlackboardKey_Melee", "AnimGraph"]
        resources = ["Material_Stone", "Texture_Stone"]
        asset.write_bytes("\0".join(paths + events + resources).encode("ascii"))
        categories = run_json(UNREAL, asset, "--json")["categories"]
        self.assertEqual(categories["blueprint_clues"], events)
        self.assertEqual(categories["asset_paths"], paths + resources)


if __name__ == "__main__":
    unittest.main()
