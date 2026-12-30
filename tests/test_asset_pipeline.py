import json
import struct
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from asset_pipeline import validate_asset_file, validate_manifest


class AssetPipelineTests(unittest.TestCase):
    def test_valid_glb_header_and_length(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "asset.glb"
            path.write_bytes(b"glTF" + struct.pack("<II", 2, 12))
            self.assertEqual(validate_asset_file(path, "glb"), [])

    def test_glb_length_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "asset.glb"
            path.write_bytes(b"glTF" + struct.pack("<II", 2, 99))
            self.assertIn("glb_declared_length_mismatch", validate_asset_file(path, "glb"))

    def test_invalid_glb_magic_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "asset.glb"
            path.write_bytes(b"NOPE" + struct.pack("<II", 2, 12))
            self.assertIn("invalid_glb_magic_or_header", validate_asset_file(path, "glb"))

    def test_manifest_reports_missing_asset(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"assets": [{"name": "missing", "path": "missing.glb", "format": "glb"}]}))
            result = validate_manifest(manifest)
            self.assertEqual(result["status"], "failed")
            self.assertEqual(result["failed"], 1)

    def test_manifest_accepts_valid_glb(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "asset.glb").write_bytes(b"glTF" + struct.pack("<II", 2, 12))
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"assets": [{"name": "rock", "path": "asset.glb", "format": "glb"}]}))
            result = validate_manifest(manifest)
            self.assertEqual(result["status"], "passed")
            self.assertEqual(result["passed"], 1)

    def test_unsupported_format_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"assets": [{"name": "x", "path": "x.blend", "format": "blend"}]}))
            result = validate_manifest(manifest)
            self.assertEqual(result["status"], "failed")


if __name__ == "__main__":
    unittest.main()
