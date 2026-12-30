"""Run inside Unreal Editor with Python Editor Script Plugin enabled.

Usage: execute this script from the editor. Set DSH_GAME_ASSET_MANIFEST and
DSH_GAME_PROJECT_ROOT in the editor process environment, or edit defaults below.
"""
import json
import os
from pathlib import Path
import unreal

manifest_path = Path(os.environ.get("DSH_GAME_ASSET_MANIFEST", "pipelines/manifests/survival_asset_manifest.json")).resolve()
project_root = Path(os.environ.get("DSH_GAME_PROJECT_ROOT", unreal.Paths.project_dir())).resolve()
destination_root = os.environ.get("DSH_UNREAL_ASSET_DESTINATION", "/Game/Imported/DSH")
if not manifest_path.is_file():
    raise RuntimeError("Asset manifest not found: " + str(manifest_path))

manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
tasks = []
for item in manifest.get("assets", []):
    rel = item.get("path")
    if not rel:
        raise ValueError("Manifest asset entry is missing path")
    source = (manifest_path.parent / rel).resolve()
    if not source.is_file():
        raise FileNotFoundError(str(source))
    try:
        source.relative_to(project_root)
    except ValueError:
        # Manifest-relative asset paths may live outside project root; explicitly disallow by default.
        raise ValueError("Asset path escapes project root: " + str(source))
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", str(source))
    task.set_editor_property("destination_path", destination_root)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", False)
    task.set_editor_property("save", True)
    tasks.append(task)

if tasks:
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

results = []
for task in tasks:
    imported = task.get_editor_property("imported_object_paths")
    results.append({"source": task.get_editor_property("filename"), "imported": list(imported)})
if any(not r["imported"] for r in results):
    raise RuntimeError("One or more assets failed to import: " + json.dumps(results))
print("DSH_ASSET_IMPORT_RESULT=" + json.dumps({"status":"passed","engine":"unreal","assets":results}))
