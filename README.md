# DSH Game Development Skill

An AI-orchestrated hybrid game development skill for planning, building, testing, optimizing and packaging games with Unreal Engine, Unity, Godot, Blender and connected AI development agents.

**Project status:** Foundation and early integration prototypes. Phase 1 tooling, initial asset-pipeline delegation, and first engine import/greybox scripts are present. Target-machine editor execution, build, and runtime acceptance are still pending. It does not claim that unattended AAA production, mobile deployment, multiplayer infrastructure, or editor control is complete until each capability passes its integration tests.

## Game targets

- **AAA / large-scale games:** world design, missions, gameplay systems, cinematic pipelines, streaming levels, performance budgets.
- **Mobile games:** Android and iOS targets, touch controls, UI scaling, device tiers, memory / thermal / battery budgets.
- **FPS / TPS shooters:** player controllers, weapon handling, aiming, recoil, damage, bots, animation, networking-ready architecture.
- **Survival games:** inventory, crafting, gathering, building, needs, weather, day/night, wildlife and world simulation.
- **Multiplayer:** authority, replication, sessions, matchmaking and dedicated-server integration contracts.

## Architecture

- `SKILL.md` — instructions for the AI orchestrator.
- `game-design/` — briefs, game design documents and production templates.
- `systems/` — reusable gameplay-system specifications.
- `engines/` — engine-specific adapter contracts and setup guidance for Unreal, Unity and Godot.
- `docs/ENGINE_SELECTION.md` — automatic engine-selection policy and hybrid workflow.
- `docs/ENGINE_ADAPTER_CONTRACT.md` — common editor/build/test integration contract.
- `pipelines/` — project creation, asset import, validation and packaging workflows.
- `pipelines/ASSET_PIPELINE.md` — Blender-to-engine asset workflow using the separate DSH 3D Skill.
- `pipelines/ENGINE_IMPORT_ADAPTERS.md` — Unreal, Unity and Godot manifest-based import adapters.
- `tools/` — dependency-light local diagnostics and project planning CLI.
- `tests/` — automated tests for the local tooling.
- `docs/` — architecture, validation, security and roadmap.

The skill uses a hybrid engine architecture: Unreal for high-fidelity large-scale 3D, Unity for mobile and broad cross-platform projects, and Godot for lightweight/indie projects. Blender is the shared 3D asset workstation, not a runtime engine. AI specialist agents coordinate design, code, modeling, levels, QA and release. The skill works with the separate `DSH-3D-Engine-Skill` through documented interfaces rather than copying its implementation or bundling engine source code.

## Quick start

Requires Python 3.10+.

```bash
python tools/dsh_game.py doctor
python tools/dsh_game.py plan --genre survival --platform windows --engine unreal --title "Ashfall"
python -m unittest discover -s tests -v
```

On Windows, use `py -3` in place of `python` if needed.

## Engine selection and integration

The orchestrator selects a primary runtime engine from the project requirements and verified local installations. See [ENGINE_SELECTION.md](docs/ENGINE_SELECTION.md) and [ENGINE_ADAPTER_CONTRACT.md](docs/ENGINE_ADAPTER_CONTRACT.md). Engine adapters must report exact versions and real operation results. Detecting an executable does not prove editor automation is connected.

## Unreal Engine integration

Set `DSH_GAME_UNREAL_EDITOR` to the Unreal Editor executable. The current adapter can inspect the configured installation and prepare documented editor workflows. Detecting an executable is **not** proof that editor automation is authorized or operational. Actual control requires a tested bridge (for example, an editor plugin, Python/Editor Utility workflow where supported, or a separately secured local agent).

Do not put engine binaries, proprietary engine source, paid assets, credentials, signing keys, or user data in this repository.

## Production principles

1. Start with a playable vertical slice, not an oversized feature list.
2. Keep game design, engine adapters, generated assets, and runtime code clearly separated.
3. Validate every generated project by opening, building, running, and testing it in the target engine.
4. Treat mobile, multiplayer, and high-end AAA as distinct production constraints.
5. Use licensed assets and respect third-party code, model, music, voice, and marketplace licenses.
6. Never claim a build, test, deployment, or editor action succeeded unless its result was observed.

## Current limitations

This initial foundation does not itself generate a finished commercial game. Unreal Editor automation, AI code generation, asset generation, multiplayer backend integration, mobile signing, and device-lab testing require additional adapters, credentials or local hardware and must be validated independently.

See [ROADMAP.md](docs/ROADMAP.md), [VALIDATION.md](docs/VALIDATION.md), and [ADAPTERS.md](docs/ADAPTERS.md).


## Survival prototype template

A first Unreal Engine 5.9 C++ survival-game starter project is available at [templates/UnrealSurvivalPrototype](templates/UnrealSurvivalPrototype/README.md). It includes a third-person character, movement and interaction input, hunger/thirst/health stats, resource pickups, and a prototype inventory map. It is source scaffolding only: it still needs a level, art, animation, HUD, editor compilation and runtime validation in the target Unreal installation.


## First hybrid engine discovery and selection CLI

Run the dependency-free helper with Python 3.10+:

```bash
python tools/dsh_game.py doctor
python tools/dsh_game.py select-engine --genre aaa --platform windows --visual-fidelity high --world-scale large
python tools/dsh_game.py select-engine --genre mobile --platform android
python tools/dsh_game.py select-engine --genre 2d --platform windows --visual-fidelity light --world-scale small
```

The `doctor` command searches common executable locations and PATH for Unreal Editor, Unity Editor, Godot and Blender. Set `DSH_GAME_UNREAL_EDITOR`, `UNITY_EDITOR`, or `GODOT4` to point to a specific executable when automatic discovery cannot find it. The selector emits an explainable heuristic recommendation and reports whether the recommended engine was detected.

This first milestone does **not** create projects, install engines, verify export SDKs, or control editors. It reports automation as `not_configured` until a secure adapter is implemented and tested. A recommended engine that is not installed is not silently replaced; any detected fallback is shown separately.


## Blender-to-engine asset pipeline

The game Skill delegates Blender execution to the separate DSH-3D-Engine-Skill rather than duplicating its modeling code. Configure `DSH_3D_SKILL_ROOT`, then run:

```powershell
py -3 tools/asset_pipeline.py run-blender --script pipelines/blender/create_survival_rock.py --output Generated/Assets/survival_rock_low.glb
py -3 tools/asset_pipeline.py validate --manifest pipelines/manifests/survival_asset_manifest.json
```

See [Asset Pipeline](pipelines/ASSET_PIPELINE.md). The sample creates a simple low-poly resource rock; actual BlenderDA execution and target-engine import still require machine-side verification.


## Phase 4: survival greybox world generation

A manifest-driven Unreal Editor Python script can create a first survival level blockout (ground, player start, shelter, road, resource nodes and placeholder trees) from `world_layout.objects`:

- [Survival greybox generation guide](pipelines/SURVIVAL_GREYBOX_GENERATION.md)
- [Unreal generator](engines/unreal/generate_survival_greybox.py)

Run it in a disposable Unreal project/level with the Python Editor Script Plugin enabled. It removes only actors tagged as generated by this tool, then saves the level and writes a JSON report. It is still awaiting execution and visual acceptance in the target Unreal 5.9 installation.


## Procedural survival terrain

Generate a deterministic 16-bit island heightmap with a mountain belt, river valley and lake basin:

```bash
python tools/generate_terrain_heightmap.py --output Generated/Terrain/survival_island_heightmap.png --width 1009 --height 1009 --seed 42
```

See [Procedural Terrain Guide](pipelines/PROCEDURAL_TERRAIN.md). The PNG and JSON sidecar are ready for review/import; the Landscape must still be imported and visually accepted in Unreal Editor.


## Unreal survival greybox prototype

The shared survival manifest describes a small island blockout. With a disposable level open in Unreal Editor 5.9 and the Python Editor Script Plugin enabled, run `engines/unreal/build_survival_greybox.py` via Tools → Execute Python Script. It creates named primitive placeholders, a PlayerStart, saves the current level and writes `Generated/Reports/unreal-greybox-report.json`. Read [UNREAL_SURVIVAL_GREYBOX.md](pipelines/UNREAL_SURVIVAL_GREYBOX.md) before running: the script does not delete existing actors and should first be used in a disposable level.


## Terrain erosion and ecology masks

Generate an eroded survival island heightmap plus forest, grassland, rock and wetland masks:

```bash
python tools/generate_ecology_maps.py --output Generated/Terrain/survival_island_eroded.png --width 1009 --height 1009 --seed 42 --droplets 2500 --max-steps 24
```

See [Terrain Ecology Guide](pipelines/TERRAIN_ECOLOGY.md). Outputs are portable PNG data assets; in-editor Landscape material and foliage integration still requires Unreal acceptance testing.


## Ecology asset scatter manifest

Generate a deterministic placement manifest for trees, shrubs, flowers, grass and survival resource nodes:

```bash
python tools/scatter_ecology_assets.py --output Generated/Ecology/survival_ecology_scatter.json --width 257 --height 257 --seed 42 --droplets 1200 --max-steps 20 --world-size 100000 --cell-size 18 --max-instances 12000
```

See [Ecology Asset Scatter Guide](pipelines/ECOLOGY_ASSET_SCATTER.md). The output uses logical asset keys and Unreal-style transforms; actual mesh/Blueprint placement requires the next Unreal Editor integration milestone.
