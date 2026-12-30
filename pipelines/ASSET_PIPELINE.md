# Asset pipeline: Blender to game engine

This pipeline delegates 3D production to the separate **DSH-3D-Engine-Skill** and keeps game-specific asset specifications, validation and engine import responsibilities here. It does not duplicate BlenderDA/Blender modeling logic.

## Responsibilities

- Game project: define asset requirements, budgets, target engine, manifest and acceptance checks.
- DSH-3D-Engine-Skill: detect BlenderDA/Blender, run Blender Python workflows, create/edit/export assets.
- Runtime engine adapter: import exported assets and validate scale, materials, collision, skeletons, animation and runtime behavior.

## Configure

Set `DSH_3D_SKILL_ROOT` to the local clone of `DSH-3D-Engine-Skill`, or pass `--dsh-3d-skill` explicitly. Python 3.10+ is required.

Windows PowerShell example:

```powershell
$env:DSH_3D_SKILL_ROOT = "D:\GitHub\DSH-3D-Engine-Skill"
py -3 tools/asset_pipeline.py run-blender --script pipelines/blender/create_survival_rock.py --output Generated/Assets/survival_rock_low.glb
py -3 tools/asset_pipeline.py validate --manifest pipelines/manifests/survival_asset_manifest.json
```

The example script creates a simple low-poly rock resource as a first pipeline proof asset. It is not a production-quality model and does not demonstrate AI text-to-3D generation.

## Manifest

A manifest lists each asset's name, relative output path and interchange format. Supported validation formats are GLB, glTF JSON, FBX and OBJ. GLB validation checks its binary header/version/declared length; glTF validation checks JSON metadata; FBX validation performs a conservative header check. These checks do not prove visual quality or correct engine import.

## Safety and evidence

- Blender is run by the separate DSH 3D Skill CLI using its documented `blender-script` command.
- Existing output files are not overwritten unless `--overwrite` is explicitly supplied.
- The example Blender script operates only in a fresh background Blender process and exports to the requested output path.
- Do not point the exporter at a production asset path without review.
- A validated file is not proof of successful import into Unreal/Unity/Godot. Engine import remains a separate acceptance step.
