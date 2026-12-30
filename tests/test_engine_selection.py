import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "dsh_game.py"
sys.path.insert(0, str(ROOT / "tools"))
from engine_selector import recommend_engine, detect_engine


class EngineSelectionTests(unittest.TestCase):
    def test_aaa_large_world_prefers_unreal(self):
        result = recommend_engine("aaa", "windows", "high", "large")
        self.assertEqual(result["recommended_engine"], "unreal")

    def test_mobile_first_prefers_unity(self):
        result = recommend_engine("mobile", "android", "balanced", "small")
        self.assertEqual(result["recommended_engine"], "unity")

    def test_small_2d_indie_prefers_godot(self):
        result = recommend_engine("2d", "windows", "light", "small")
        self.assertEqual(result["recommended_engine"], "godot")

    def test_blender_is_not_runtime_engine(self):
        result = recommend_engine("survival", "windows")
        self.assertIn("not a runtime engine", result["blender_role"])

    def test_missing_recommendation_can_report_installed_fallback(self):
        result = recommend_engine("aaa", "windows", "high", "large",
                                  {"unreal": False, "unity": True, "godot": False})
        self.assertEqual(result["recommended_engine"], "unreal")
        self.assertEqual(result["available_fallback"], "unity")

    def test_discovery_does_not_claim_automation(self):
        result = detect_engine("godot")
        self.assertEqual(result["automation"], "not_configured")
        self.assertIsNone(result["version"])


class GameCliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args],
                              capture_output=True, text=True, check=False)

    def test_survival_plan_contains_core_systems(self):
        result = self.run_cli("plan", "--genre", "survival", "--platform", "windows", "--title", "Ashfall")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["title"], "Ashfall")
        self.assertIn("crafting_building", payload["systems_to_scope"])

    def test_invalid_genre_is_rejected(self):
        result = self.run_cli("plan", "--genre", "racing", "--platform", "windows")
        self.assertNotEqual(result.returncode, 0)

    def test_doctor_reports_all_runtime_engines(self):
        result = self.run_cli("doctor")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(set(payload["engines"]), {"unreal", "unity", "godot"})
        self.assertIn("blender", payload["asset_tools"])

    def test_select_engine_command(self):
        result = self.run_cli("select-engine", "--genre", "mobile", "--platform", "android")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["recommended_engine"], "unity")


if __name__ == "__main__":
    unittest.main()
