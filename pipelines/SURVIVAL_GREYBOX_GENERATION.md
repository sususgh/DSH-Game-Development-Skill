# Phase 4 — Survival greybox world generation

The first level-generation milestone is a deterministic Unreal Editor greybox blockout driven by `world_layout.objects` in the shared survival manifest.

## Run in Unreal Editor 5.9

1. Open a disposable Unreal project and a test level.
2. Enable the Python Editor Script Plugin.
3. Set `DSH_GAME_ASSET_MANIFEST` to the absolute path of `pipelines/manifests/survival_asset_manifest.json`.
4. Set `DSH_GAME_PROJECT_ROOT` to the Unreal project directory.
5. Execute `engines/unreal/generate_survival_greybox.py` from Tools → Execute Python Script.
6. Inspect the generated blockout and `Generated/Reports/world-build-report.json`.

The generator creates a ground platform, player start, simple shelter, road, resource rocks and stylized placeholder trees from Unreal's Engine BasicShapes. It saves the current level after a successful run.

## Safe reruns

Only actors tagged `DSH_GENERATED_BY_DSH` are removed before regeneration. User-authored actors are not intentionally touched. Still use a disposable level and source control: editor scripts can fail partway through execution.

## Current limits

This is a greybox blockout, not procedural terrain sculpting or a finished environment. It does not create landscape heightmaps, foliage painting, navmesh, lighting, gameplay interactions, survival crafting logic or production art. The report proves actor creation/save only; inspect the level visually and run a gameplay test before accepting it.
