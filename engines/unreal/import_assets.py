"""Import manifest assets and place configured meshes into the open Unreal level.

Run inside Unreal Editor 5.9 with Python Editor Script Plugin enabled.
Set DSH_GAME_ASSET_MANIFEST and DSH_GAME_PROJECT_ROOT in the editor process.
"""
import json
import os
from pathlib import Path
import unreal

manifest_path = Path(os.environ.get("DSH_GAME_ASSET_MANIFEST", "pipelines/manifests/survival_asset_manifest.json")).resolve()
project_root = Path(os.environ.get("DSH_GAME_PROJECT_ROOT", unreal.Paths.project_dir())).resolve()
destination_root = os.environ.get("DSH_UNREAL_ASSET_DESTINATION", "/Game/Imported/DSH")
report_path = Path(os.environ.get("DSH_GAME_IMPORT_REPORT", str(project_root / "Generated" / "Reports" / "unreal-import-report.json"))).resolve()

if not manifest_path.is_file():
    raise RuntimeError("Asset manifest not found: " + str(manifest_path))
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
assets = manifest.get("assets")
if not isinstance(assets, list):
    raise ValueError("Manifest must contain an assets array")

tasks = []
for item in assets:
    rel = item.get("path")
    if not isinstance(rel, str) or not rel:
        raise ValueError("Manifest asset entry is missing path")
    source = (manifest_path.parent / rel).resolve()
    if not source.is_file():
        raise FileNotFoundError(str(source))
    try:
        source.relative_to(project_root)
    except ValueError:
        raise ValueError("Asset path escapes project root: " + str(source))
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", str(source))
    task.set_editor_property("destination_path", destination_root)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", False)
    task.set_editor_property("save", True)
    tasks.append((item, task))

if tasks:
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task for _, task in tasks])

results = []
placement_errors = []
for item, task in tasks:
    imported_paths = list(task.get_editor_property("imported_object_paths"))
    entry = {"name": item.get("name"), "source": task.get_editor_property("filename"),
             "imported": imported_paths, "placed": []}
    if not imported_paths:
        entry["status"] = "failed"
        results.append(entry)
        continue

    placement = item.get("placement", {})
    if placement.get("in_level", False):
        for object_path in imported_paths:
            asset = unreal.EditorAssetLibrary.load_asset(object_path)
            if not isinstance(asset, unreal.StaticMesh):
                continue
            location_data = placement.get("location", [0.0, 0.0, 0.0])
            rotation_data = placement.get("rotation", [0.0, 0.0, 0.0])
            if len(location_data) != 3 or len(rotation_data) != 3:
                raise ValueError("Placement location and rotation must each contain three numbers")
            actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
                asset,
                unreal.Vector(float(location_data[0]), float(location_data[1]), float(location_data[2])),
                unreal.Rotator(float(rotation_data[0]), float(rotation_data[1]), float(rotation_data[2])),
            )
            if actor:
                actor.set_actor_label(str(item.get("name") or asset.get_name()))
                entry["placed"].append(actor.get_path_name())
            else:
                placement_errors.append("Failed to spawn " + object_path)
    entry["status"] = "passed" if (not placement.get("in_level") or entry["placed"]) else "failed"
    results.append(entry)

if any(result["status"] != "passed" for result in results) or placement_errors:
    overall = "failed"
else:
    overall = "passed"

if overall == "passed" and any(item.get("placement", {}).get("in_level", False) for item in assets):
    if not unreal.EditorLevelLibrary.save_current_level():
        overall = "failed"
        placement_errors.append("Unreal Editor failed to save the current level")

report = {"status": overall, "engine": "unreal", "engine_version": unreal.SystemLibrary.get_engine_version(),
          "project_root": str(project_root), "manifest": str(manifest_path),
          "destination": destination_root, "assets": results, "errors": placement_errors}
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("DSH_ASSET_IMPORT_RESULT=" + json.dumps(report, ensure_ascii=False))
if overall != "passed":
    raise RuntimeError("DSH asset import/placement failed; see report: " + str(report_path))
