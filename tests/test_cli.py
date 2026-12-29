import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "dsh_game.py"


class GameCliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_survival_plan_contains_core_systems(self):
        result = self.run_cli(
            "plan", "--genre", "survival", "--platform", "windows", "--title", "Ashfall"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["title"], "Ashfall")
        self.assertIn("crafting_building", payload["systems_to_scope"])
        self.assertEqual(payload["recommended_first_milestone"], "playable_vertical_slice")

    def test_mobile_plan_contains_device_constraints(self):
        result = self.run_cli("plan", "--genre", "mobile", "--platform", "android")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("thermal_memory_budgets", payload["systems_to_scope"])

    def test_invalid_genre_is_rejected(self):
        result = self.run_cli("plan", "--genre", "racing", "--platform", "windows")
        self.assertNotEqual(result.returncode, 0)

    def test_doctor_returns_structured_status(self):
        result = self.run_cli("doctor")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("automation_status", payload)
        self.assertFalse(payload["automation_status"] == "connected")


if __name__ == "__main__":
    unittest.main()
