# DSH Survival Prototype (Unreal Engine 5.9)

This is a C++ starter project for the first playable survival-game vertical slice. It is intentionally small and Blueprint-extensible.

## Included

- Third-person character, spring-arm camera and movement.
- WASD movement, mouse look, Space jump, Left Shift sprint.
- E interaction using a camera line trace.
- Basic resource pickup actor and in-memory inventory map.
- Hunger, thirst and health component with configurable drain rates.
- Game mode that spawns the C++ character.

## Requirements

- Unreal Engine 5.9 compatible installation.
- Visual Studio 2022 with the Desktop development with C++ workload and the components required by Epic's UE version.
- Windows is the initial build target. Other platforms require separate toolchain and packaging validation.

## Open and build

1. Copy this folder to a writable development location.
2. Right-click `DSHSurvivalPrototype.uproject` and generate IDE project files (or use the Unreal project browser).
3. Open the project and allow UnrealBuildTool to compile the module.
4. Enable Python Editor Script Plugin and Editor Scripting Utilities, restart the editor, then run `Content/Python/create_survival_test_level.py` from Tools → Execute Python Script. This creates a greybox floor, shelter, PlayerStart, light and two visual resource markers.
5. Replace the visual markers with Blueprint children of `AResourcePickup`, assign meshes, then press Play. Use WASD, mouse, Space, Left Shift and E.

The C++ character has no art assets by design. Assign a skeletal mesh and animation Blueprint in a Blueprint child class for a production-ready character presentation. Add a HUD/UMG widget to display `SurvivalStats` and inventory values.

## Current limitations

- No authored level is included in the C++ starter project itself; use the documented Unreal Editor Python greybox scripts to create a disposable test level. The generated blockout is not a finished art level.

- No finished art level, character mesh, animations, weapon system, enemy AI, crafting UI, save/load, networking, or mobile input is included yet. A Python editor script can generate a basic greybox test level; its resource markers are not interactive pickups.
- Inventory is an in-memory prototype map, not a persistent item/equipment framework.
- This template has not yet been compiled in an Unreal 5.9 editor in the target user's environment. Treat it as source scaffolding until that build is verified.
