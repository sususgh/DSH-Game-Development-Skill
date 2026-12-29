import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "UnrealSurvivalPrototype"


class UnrealTemplateTests(unittest.TestCase):
    def test_project_descriptor_is_valid_and_names_existing_module(self):
        descriptor = json.loads(
            (TEMPLATE / "DSHSurvivalPrototype.uproject").read_text(encoding="utf-8")
        )
        self.assertEqual(descriptor["EngineAssociation"], "5.9")
        module_names = {module["Name"] for module in descriptor["Modules"]}
        self.assertIn("DSHSurvivalPrototype", module_names)
        self.assertTrue(
            (TEMPLATE / "Source" / "DSHSurvivalPrototype" / "DSHSurvivalPrototype.Build.cs").is_file()
        )

    def test_survival_vertical_slice_source_is_present(self):
        required = [
            "Source/DSHSurvivalPrototype/Public/DSHSurvivalCharacter.h",
            "Source/DSHSurvivalPrototype/Private/DSHSurvivalCharacter.cpp",
            "Source/DSHSurvivalPrototype/Public/SurvivalStatsComponent.h",
            "Source/DSHSurvivalPrototype/Private/SurvivalStatsComponent.cpp",
            "Source/DSHSurvivalPrototype/Public/ResourcePickup.h",
            "Source/DSHSurvivalPrototype/Private/ResourcePickup.cpp",
            "Source/DSHSurvivalPrototype/Private/DSHSurvivalGameMode.cpp",
        ]
        for relative_path in required:
            with self.subTest(path=relative_path):
                self.assertTrue((TEMPLATE / relative_path).is_file())

    def test_project_documents_unverified_engine_build(self):
        readme = (TEMPLATE / "README.md").read_text(encoding="utf-8")
        self.assertIn("has not yet been compiled", readme)
        self.assertIn("No authored level", readme)


if __name__ == "__main__":
    unittest.main()
