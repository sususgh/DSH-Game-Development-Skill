import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SurvivalGreyboxContractTests(unittest.TestCase):
    def test_manifest_declares_supported_greybox_objects(self):
        manifest = json.loads((ROOT / "pipelines/manifests/survival_asset_manifest.json").read_text())
        layout = manifest["world_layout"]
        self.assertGreaterEqual(len(layout["objects"]), 10)
        allowed = {"cube", "sphere", "cylinder", "player_start"}
        self.assertTrue(all(item["kind"] in allowed for item in layout["objects"]))

    def test_all_greybox_objects_have_named_three_axis_transforms(self):
        manifest = json.loads((ROOT / "pipelines/manifests/survival_asset_manifest.json").read_text())
        for item in manifest["world_layout"]["objects"]:
            self.assertTrue(item.get("name"))
            self.assertEqual(len(item.get("location", [])), 3)
            if item["kind"] != "player_start":
                self.assertEqual(len(item.get("scale", [])), 3)

    def test_unreal_greybox_script_is_present(self):
        script = ROOT / "engines/unreal/build_survival_greybox.py"
        self.assertTrue(script.is_file())
        source = script.read_text()
        self.assertIn("spawn_actor_from_class", source)
        self.assertIn("save_current_level", source)


if __name__ == "__main__":
    unittest.main()
