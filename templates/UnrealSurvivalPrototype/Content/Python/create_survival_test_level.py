"""Create a simple greybox test level in Unreal Editor 5.9.

Run from Tools > Execute Python Script after enabling the Editor Scripting Utilities
and Python Editor Script Plugin. This creates a new map and saves it under /Game/Maps.
The colored-free primitive actors are visual placeholders, not final game assets.
"""
import unreal


def require_asset(path):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    if not asset:
        raise RuntimeError("Could not load required engine asset: " + path)
    return asset


def spawn_mesh(mesh, name, location, scale):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.StaticMeshActor,
        unreal.Vector(location[0], location[1], location[2]),
        unreal.Rotator(0.0, 0.0, 0.0),
    )
    if not actor:
        raise RuntimeError("Failed to spawn actor: " + name)
    actor.set_actor_label(name)
    component = actor.get_editor_property("static_mesh_component")
    component.set_static_mesh(mesh)
    actor.set_actor_scale3d(unreal.Vector(scale[0], scale[1], scale[2]))
    return actor


def main():
    level_path = "/Game/Maps/L_Survival_Test"
    if unreal.EditorAssetLibrary.does_asset_exist(level_path):
        raise RuntimeError(
            level_path + " already exists. Rename or move the existing level before rerunning."
        )

    if not unreal.EditorLevelLibrary.new_level(level_path):
        raise RuntimeError("Could not create level: " + level_path)

    cube = require_asset("/Engine/BasicShapes/Cube.Cube")
    sphere = require_asset("/Engine/BasicShapes/Sphere.Sphere")

    spawn_mesh(cube, "Greybox_Ground", (0.0, 0.0, -100.0), (20.0, 20.0, 1.0))
    spawn_mesh(cube, "Greybox_Shelter", (650.0, 0.0, 150.0), (3.0, 3.0, 3.0))
    spawn_mesh(sphere, "Resource_Marker_Wood", (250.0, 0.0, 60.0), (0.6, 0.6, 0.6))
    spawn_mesh(sphere, "Resource_Marker_Stone", (350.0, 180.0, 60.0), (0.6, 0.6, 0.6))

    unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.PlayerStart,
        unreal.Vector(0.0, -300.0, 100.0),
        unreal.Rotator(0.0, 0.0, 0.0),
    )
    unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.DirectionalLight,
        unreal.Vector(0.0, 0.0, 500.0),
        unreal.Rotator(-45.0, -30.0, 0.0),
    )

    if not unreal.EditorLevelLibrary.save_current_level():
        raise RuntimeError("Level was created but could not be saved.")

    unreal.log("DSH survival greybox level created: " + level_path)
    unreal.log_warning(
        "Resource markers are static-mesh placeholders. Replace them with AResourcePickup actors or Blueprint children."
    )


main()
