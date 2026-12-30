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

Run `engines/unreal/import_assets.py` from Tools → Execute Python Script. The script uses Unreal's AssetImportTask API, refuses source paths outside the configured project root, and fails if an import produces no imported object paths. Manifest entries with `placement.in_level: true` are loaded as StaticMesh assets and spawned into the currently open level at the declared location/rotation; the script then saves the level and writes a JSON report to `Generated/Reports/unreal-import-report.json` (override with `DSH_GAME_IMPORT_REPORT`). Review materials, scale, collisions, actor placement and the saved level in the Editor. The sample survival manifest places the rock at `[0, 0, 100]` Unreal units.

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


## First Unreal scene-placement proof

1. Export the sample GLB to the path declared in the manifest: `Generated/Assets/survival_rock_low.glb`.
2. Open the target Unreal project and a disposable test level.
3. Set `DSH_GAME_PROJECT_ROOT` to that project directory and `DSH_GAME_ASSET_MANIFEST` to the repository manifest's absolute path.
4. Execute `engines/unreal/import_assets.py` from the Unreal Editor Python tool.
5. Confirm the StaticMesh appears under `/Game/Imported/DSH`, a labeled actor appears at the configured location, and the level is saved.
6. Inspect `Generated/Reports/unreal-import-report.json`. A successful report is evidence of import and actor placement, not visual-quality approval or a full playable-game test.

Use a disposable level first. The script saves the currently open level after successful placement; it does not overwrite existing imported assets.
