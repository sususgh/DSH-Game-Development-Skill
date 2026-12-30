# Phase 3 — Engine asset import adapters

The shared manifest is the handoff contract between the game pipeline and the independent DSH-3D-Engine-Skill. Modeling stays in the 3D Skill; each game runtime owns its import behavior.

## Shared manifest

Each entry includes a name, manifest-relative path, format and optional metadata. Validate files first with:

```bash
python tools/asset_pipeline.py validate --manifest pipelines/manifests/survival_asset_manifest.json
```

## Unreal Engine 5.9

Enable Python Editor Script Plugin and Editor Scripting Utilities. Open the target project, set:
- `DSH_GAME_ASSET_MANIFEST`: absolute manifest path
- `DSH_GAME_PROJECT_ROOT`: absolute project root
- optional `DSH_UNREAL_ASSET_DESTINATION`: content destination (default `/Game/Imported/DSH`)

Run `engines/unreal/import_assets.py` from Tools → Execute Python Script. The script uses Unreal's AssetImportTask API, refuses source paths outside the configured project root, and fails if an import produces no imported object paths. Review materials, scale, collisions and generated assets in the Content Browser.

## Unity

Copy `engines/unity/Editor/DSHAssetManifestImporter.cs` into the project's `Assets/Editor/` folder. Set `DSH_GAME_ASSET_MANIFEST` to an absolute manifest path, then run DSH → Import Assets From Manifest. The importer copies files into `Assets/Imported/DSH`, refuses overwrite and asks Unity's AssetDatabase to synchronously refresh. This is a staging importer; verify model importer settings and scene placement in the Editor.

## Godot

Copy `engines/godot/DSHAssetManifestImporter.gd` into the project. Set `DSH_GAME_ASSET_MANIFEST` or edit the default manifest path, then run the EditorScript. It copies resources into `res://Assets/Imported/DSH`, refuses overwrite and scans the filesystem. This stages assets; verify import options and instantiate resources in a scene separately.

## Safety and acceptance

- Never overwrite an existing asset automatically.
- Use a project-local manifest and review each source path.
- Import success means the editor accepted/staged the files, not that the asset is production-ready.
- Acceptance requires editor logs, visible imported assets, correct materials/scale, and a playable scene test.
- These adapters are initial implementations; test them against the exact engine versions installed on the target machine before treating the integration as complete.
