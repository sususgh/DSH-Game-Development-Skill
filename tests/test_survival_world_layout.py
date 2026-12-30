import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SurvivalWorldLayoutTests(unittest.TestCase):
    def test_manifest_has_supported_world_layout_objects(self):
        path = ROOT / "pipelines" / "manifests" / "survival_asset_manifest.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        layout = data.get("world_layout")
        self.assertIsInstance(layout, dict)
        objects = layout.get("objects")
        self.assertIsInstance(objects, list)
        self.assertGreaterEqual(len(objects), 10)
        supported = {"cube", "sphere", "cylinder", "cone", "player_start"}
        for item in objects:
            self.assertIn(item.get("kind"), supported)
            self.assertEqual(len(item.get("location", [0, 0, 0])), 3)
            if item.get("kind") != "player_start":
                self.assertEqual(len(item.get("scale", [1, 1, 1])), 3)

    def test_world_layout_contains_player_start_and_shelter(self):
        data = json.loads((ROOT / "pipelines" / "manifests" / "survival_asset_manifest.json").read_text(encoding="utf-8"))
        names = {item.get("name") for item in data["world_layout"]["objects"]}
        self.assertIn("Player_Start", names)
        self.assertIn("Shelter_Roof", names)
        self.assertIn("Ground_Main", names)


if __name__ == "__main__":
    unittest.main()
