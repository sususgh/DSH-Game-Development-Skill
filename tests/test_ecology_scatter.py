import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from generate_terrain_heightmap import generate_height_values
from generate_ecology_maps import erode_height_values, generate_masks
from scatter_ecology_assets import build_scatter, generate


class EcologyScatterTests(unittest.TestCase):
    def _data(self):
        rows=erode_height_values(generate_height_values(65,65,21),21,droplets=120,max_steps=12)
        return rows,generate_masks(rows,21)

    def test_scatter_is_deterministic(self):
        rows,masks=self._data()
        a=build_scatter(rows,masks,seed=8,cell_size=5)
        b=build_scatter(rows,masks,seed=8,cell_size=5)
        self.assertEqual(a,b)
        self.assertTrue(a["instances"])

    def test_instance_schema_and_categories(self):
        rows,masks=self._data()
        result=build_scatter(rows,masks,seed=8,cell_size=5)
        allowed={"tree","shrub","flower","grass","resource"}
        for item in result["instances"]:
            self.assertIn(item["category"],allowed)
            self.assertEqual(len(item["transform"]["location"]),3)
            self.assertEqual(len(item["transform"]["scale"]),3)
            self.assertTrue(item["asset_key"])

    def test_instance_cap_is_respected(self):
        rows,masks=self._data()
        result=build_scatter(rows,masks,seed=8,cell_size=3,max_instances=12)
        self.assertLessEqual(len(result["instances"]),12)
        self.assertTrue(result["truncated"])

    def test_generate_writes_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"scatter.json"
            result=generate(out,65,65,seed=3,droplets=50,max_steps=8,cell_size=5)
            self.assertEqual(len(result["instances"]),len(__import__("json").loads(out.read_text())["instances"]))


if __name__=="__main__":
    unittest.main()
