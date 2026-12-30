import json
import struct
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from generate_terrain_heightmap import generate, generate_height_values


class TerrainHeightmapTests(unittest.TestCase):
    def test_seed_is_deterministic(self):
        self.assertEqual(generate_height_values(33, 33, 7), generate_height_values(33, 33, 7))
        self.assertNotEqual(generate_height_values(33, 33, 7), generate_height_values(33, 33, 8))

    def test_rejects_even_dimensions(self):
        with self.assertRaises(ValueError):
            generate_height_values(32, 33, 1)

    def test_writes_16_bit_grayscale_png_and_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "island.png"
            metadata = generate(output, 33, 33, 42)
            data = output.read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(data[12:16], b"IHDR")
            width, height, depth, color_type = struct.unpack(">IIBB", data[16:26])
            self.assertEqual((width, height, depth, color_type), (33, 33, 16, 0))
            saved = json.loads(output.with_suffix(".json").read_text(encoding="utf-8"))
            self.assertEqual(saved["seed"], 42)
            self.assertEqual(metadata["format"], "PNG grayscale")
            self.assertGreater(metadata["max_value"], metadata["min_value"])


if __name__ == "__main__":
    unittest.main()
