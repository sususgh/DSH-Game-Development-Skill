"""Create a simple low-poly survival resource rock and export it as GLB.

Run through DSH-3D-Engine-Skill:
  python tools/asset_pipeline.py run-blender --script pipelines/blender/create_survival_rock.py --output Generated/Assets/rock.glb
"""
import os
from pathlib import Path
import bpy

output = os.environ.get("DSH_GAME_ASSET_OUTPUT")
if not output:
    raise RuntimeError("DSH_GAME_ASSET_OUTPUT is required")
output_path = Path(output).expanduser().resolve()
output_path.parent.mkdir(parents=True, exist_ok=True)

# Work only in this Blender process; no user project file is opened or overwritten.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.65, location=(0, 0, 0.65))
rock = bpy.context.object
rock.name = "DSH_Survival_Rock_Low"
rock.scale = (1.0, 0.82, 0.72)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
for polygon in rock.data.polygons:
    polygon.use_smooth = False

material = bpy.data.materials.new(name="MAT_Survival_Rock_Gray")
material.diffuse_color = (0.24, 0.27, 0.30, 1.0)
rock.data.materials.append(material)

rock["dsh_asset_type"] = "survival_resource"
rock["dsh_asset_version"] = "1.0"
rock["dsh_origin"] = "generated_by_DSH_game_asset_pipeline"

bpy.ops.object.select_all(action="DESELECT")
rock.select_set(True)
bpy.context.view_layer.objects.active = rock
bpy.ops.export_scene.gltf(
    filepath=str(output_path),
    export_format="GLB",
    use_selection=True,
    export_apply=True,
)
print("DSH_GAME_ASSET_EXPORTED:", str(output_path), output_path.stat().st_size)
