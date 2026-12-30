"""Generate a deterministic survival greybox world in the currently open Unreal level.

Requires Unreal Editor Python support. Only actors tagged DSH_GENERATED_BY_DSH are
replaced; all user-authored actors are left untouched. Run in a disposable level first.
"""
import json
import os
from pathlib import Path
import unreal

TAG = "DSH_GENERATED_BY_DSH"
manifest_path = Path(os.environ.get("DSH_GAME_ASSET_MANIFEST", "pipelines/manifests/survival_asset_manifest.json")).resolve()
project_root = Path(os.environ.get("DSH_GAME_PROJECT_ROOT", unreal.Paths.project_dir())).resolve()
report_path = Path(os.environ.get("DSH_WORLD_BUILD_REPORT", str(project_root / "Generated" / "Reports" / "world-build-report.json"))).resolve()

if not manifest_path.is_file():
    raise RuntimeError("Manifest not found: " + str(manifest_path))
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
layout = manifest.get("world_layout")
if not isinstance(layout, dict) or not isinstance(layout.get("objects"), list):
    raise ValueError("Manifest world_layout.objects must be a list")

# Remove only actors created by this generator; never delete unrelated level content.
for actor in list(unreal.EditorLevelLibrary.get_all_level_actors()):
    tags = [str(tag) for tag in actor.tags]
    if TAG in tags:
        unreal.EditorLevelLibrary.destroy_actor(actor)

mesh_paths = {
    "cube": "/Engine/BasicShapes/Cube.Cube",
    "sphere": "/Engine/BasicShapes/Sphere.Sphere",
    "cylinder": "/Engine/BasicShapes/Cylinder.Cylinder",
    "cone": "/Engine/BasicShapes/Cone.Cone",
}
created = []
errors = []

for spec in layout["objects"]:
    kind = spec.get("kind", "cube")
    name = str(spec.get("name", kind))
    if kind == "player_start":
        actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
            unreal.PlayerStart, unreal.Vector(*map(float, spec.get("location", [0, 0, 100]))),
            unreal.Rotator(*map(float, spec.get("rotation", [0, 0, 0]))))
    else:
        asset_path = mesh_paths.get(kind)
        if not asset_path:
            errors.append({"name": name, "error": "unsupported_kind: " + str(kind)})
            continue
        mesh = unreal.EditorAssetLibrary.load_asset(asset_path)
        if not mesh:
            errors.append({"name": name, "error": "engine_basic_mesh_missing: " + asset_path})
            continue
        actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
            mesh,
            unreal.Vector(*map(float, spec.get("location", [0, 0, 0]))),
            unreal.Rotator(*map(float, spec.get("rotation", [0, 0, 0]))))
        if actor:
            actor.set_actor_scale3d(unreal.Vector(*map(float, spec.get("scale", [1, 1, 1]))))
    if not actor:
        errors.append({"name": name, "error": "spawn_failed"})
        continue
    actor.set_actor_label(name)
    actor.tags = list(actor.tags) + [unreal.Name(TAG)]
    created.append({"name": name, "kind": kind, "actor": actor.get_path_name()})

if errors:
    status = "failed"
else:
    status = "passed"
if status == "passed" and not unreal.EditorLevelLibrary.save_current_level():
    status = "failed"
    errors.append({"error": "save_current_level_failed"})

report = {"status": status, "engine": "unreal",
          "engine_version": unreal.SystemLibrary.get_engine_version(),
          "manifest": str(manifest_path), "generated_actor_count": len(created),
          "actors": created, "errors": errors,
          "note": "Greybox blockout only: placeholder primitives, no production art, navigation bake, gameplay logic or lighting pass."}
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("DSH_WORLD_BUILD_RESULT=" + json.dumps(report, ensure_ascii=False))
if status != "passed":
    raise RuntimeError("World generation failed; inspect " + str(report_path))
