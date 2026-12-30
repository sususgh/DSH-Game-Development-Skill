# Unreal survival greybox generation

The survival manifest includes a `world_layout` block describing a small island blockout: ground, player start, shelter, road, resource nodes and placeholder trees.

## Run in Unreal Editor 5.9

1. Create/open a disposable Unreal project level. Do not run first against a production map.
2. Enable **Python Editor Script Plugin** and **Editor Scripting Utilities**.
3. Set `DSH_GAME_ASSET_MANIFEST` to the absolute path of `pipelines/manifests/survival_asset_manifest.json`.
4. In Unreal Editor choose **Tools → Execute Python Script** and run `engines/unreal/build_survival_greybox.py`.
5. Inspect the Outliner: the script creates named primitive actors and a PlayerStart. It does not delete existing actors.
6. Inspect `Generated/Reports/unreal-greybox-report.json`. Confirm `status: passed`, created count equals expected count, and `level_saved: true`.

The script uses Unreal's built-in Cube, Sphere and Cylinder meshes. This is intentionally a greybox layout, not production art. Re-running creates another set of actors; use a fresh disposable level for repeatable tests. The script saves the currently open level, so verify the active level before execution.
