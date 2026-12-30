"""Build the manifest's survival greybox in the currently open Unreal level.

Run inside Unreal Editor 5.9 with Python Editor Script Plugin enabled.
Uses built-in engine primitive meshes; does not delete existing level actors.
Set DSH_GAME_ASSET_MANIFEST and DSH_GAME_IMPORT_REPORT as needed.
"""
import json
import os
from pathlib import Path
import unreal

manifest_path = Path(os.environ.get(
    "DSH_GAME_ASSET_MANIFEST",
    "pipelines/manifests/survival_asset_manifest.json"
)).resolve()
if not manifest_path.is_file():
    raise RuntimeError("Manifest not found: " + str(manifest_path))
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
layout = manifest.get("world_layout")
if not isinstance(layout, dict) or not isinstance(layout.get("objects"), list):
    raise ValueError("Manifest must contain world_layout.objects")

mesh_paths = {
    "cube": "/Engine/BasicShapes/Cube.Cube",
    "sphere": "/Engine/BasicShapes/Sphere.Sphere",
    "cylinder": "/Engine/BasicShapes/Cylinder.Cylinder",
}
created = []
errors = []
for item in layout["objects"]:
    kind = item.get("kind")
    location = item.get("location", [0, 0, 0])
    scale = item.get("scale", [1, 1, 1])
    if len(location) != 3 or len(scale) != 3:
        errors.append("Invalid transform for " + str(item.get("name")))
        continue

    if kind == "player_start":
        actor_class = unreal.PlayerStart
        actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
            actor_class,
            unreal.Vector(*(float(v) for v in location)),
            unreal.Rotator(0, 0, 0),
        )
    elif kind in mesh_paths:
        mesh = unreal.EditorAssetLibrary.load_asset(mesh_paths[kind])
        if not mesh:
            errors.append("Built-in mesh unavailable: " + mesh_paths[kind])
            continue
        actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
            unreal.StaticMeshActor,
            unreal.Vector(*(float(v) for v in location)),
            unreal.Rotator(0, 0, 0),
        )
        if actor:
            component = actor.get_editor_property("static_mesh_component")
            component.set_static_mesh(mesh)
            component.set_mobility(unreal.ComponentMobility.STATIC)
    else:
        errors.append("Unsupported greybox object kind: " + str(kind))
        continue

    if not actor:
        errors.append("Failed to spawn " + str(item.get("name")))
        continue
    actor.set_actor_label(str(item.get("name") or kind))
    actor.set_actor_scale3d(unreal.Vector(*(float(v) for v in scale)))
    created.append({"name": actor.get_actor_label(), "path": actor.get_path_name(), "kind": kind})

saved = unreal.EditorLevelLibrary.save_current_level()
report = {
    "status": "passed" if not errors and saved and len(created) == len(layout["objects"]) else "failed",
    "engine": "unreal",
    "engine_version": unreal.SystemLibrary.get_engine_version(),
    "level": unreal.EditorLevelLibrary.get_editor_world().get_path_name(),
    "created_count": len(created),
    "expected_count": len(layout["objects"]),
    "created": created,
    "errors": errors,
    "level_saved": bool(saved),
    "note": "Greybox uses built-in primitive meshes and is a blockout, not final art."
}
report_path = Path(os.environ.get(
    "DSH_GAME_IMPORT_REPORT",
    str(manifest_path.parent.parent.parent / "Generated" / "Reports" / "unreal-greybox-report.json")
)).resolve()
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("DSH_GREYBOX_RESULT=" + json.dumps(report, ensure_ascii=False))
if report["status"] != "passed":
    raise RuntimeError("Greybox generation failed; see " + str(report_path))
