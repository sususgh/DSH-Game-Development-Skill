import json
import struct
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from generate_terrain_heightmap import generate_height_values
from generate_ecology_maps import erode_height_values, generate_masks, generate


class EcologyGenerationTests(unittest.TestCase):
    def test_erosion_is_deterministic_and_preserves_dimensions(self):
        source = generate_height_values(33, 33, 5)
        a = erode_height_values(source, seed=9, droplets=80, max_steps=12)
        b = erode_height_values(source, seed=9, droplets=80, max_steps=12)
        self.assertEqual(a, b)
        self.assertEqual((len(a), len(a[0])), (33, 33))
        self.assertTrue(all(0 <= v <= 65535 for row in a for v in row))

    def test_masks_have_expected_names_and_dimensions(self):
        masks = generate_masks(generate_height_values(33, 33, 5), seed=5)
        self.assertEqual(set(masks), {"forest", "grassland", "rock", "wetland"})
        for rows in masks.values():
            self.assertEqual((len(rows), len(rows[0])), (33, 33))
            self.assertTrue(all(v in (0, 255) for row in rows for v in row))

    def test_generate_writes_heightmap_masks_and_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "island_eroded.png"
            metadata = generate(output, 33, 33, seed=11, droplets=50, max_steps=8)
            self.assertEqual(output.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(struct.unpack(">IIBB", output.read_bytes()[16:26]), (33, 33, 16, 0))
            for filename in metadata["masks"].values():
                data = (Path(tmp) / filename).read_bytes()
                self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual(struct.unpack(">IIBB", data[16:26]), (33, 33, 8, 0))
            saved = json.loads(output.with_name("island_eroded_ecology.json").read_text())
            self.assertEqual(saved["seed"], 11)
            self.assertEqual(set(saved["coverage_fraction"]), {"forest", "grassland", "rock", "wetland"})

    def test_invalid_erosion_settings_fail(self):
        with self.assertRaises(ValueError):
            erode_height_values([[1, 2, 3], [2, 3, 4], [3, 4, 5]], seed=1, droplets=-1)


if __name__ == "__main__":
    unittest.main()
