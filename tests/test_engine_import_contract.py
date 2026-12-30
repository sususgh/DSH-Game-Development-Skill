import json
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from asset_pipeline import validate_manifest


class EngineImportContractTests(unittest.TestCase):
    def test_manifest_paths_are_relative_and_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "mesh.glb").write_bytes(b"glTF" + (2).to_bytes(4, "little") + (12).to_bytes(4, "little"))
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"assets":[{"name":"mesh","path":"mesh.glb","format":"glb"}]}))
            self.assertEqual(validate_manifest(manifest)["status"], "passed")

    def test_missing_source_fails_before_editor_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "manifest.json"
            manifest.write_text(json.dumps({"assets":[{"name":"missing","path":"missing.glb","format":"glb"}]}))
            self.assertEqual(validate_manifest(manifest)["status"], "failed")


if __name__ == "__main__":
    unittest.main()
