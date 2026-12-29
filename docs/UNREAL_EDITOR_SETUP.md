# Unreal Editor setup for the survival prototype

## 1. Toolchain

Install the Unreal Engine 5.9 version used by this project and the matching C++ toolchain documented by Epic for that engine release. On Windows this normally includes Visual Studio 2022 and the required C++ desktop/game-development components.

## 2. Open and compile

1. Copy `templates/UnrealSurvivalPrototype` to a writable workspace.
2. Generate IDE project files from `DSHSurvivalPrototype.uproject`.
3. Open the project in Unreal Editor and allow UnrealBuildTool to compile.
4. If compilation fails, capture the complete first compiler error and engine version before changing source.

## 3. Create a greybox level

Enable **Python Editor Script Plugin** and **Editor Scripting Utilities** in Edit → Plugins, then restart the editor. Use Tools → Execute Python Script and select `Content/Python/create_survival_test_level.py`.

The script creates `/Game/Maps/L_Survival_Test` with a floor, shelter block, two resource-marker spheres, a PlayerStart and a directional light. The resource markers are visual placeholders only; they are not interactive pickups.

## 4. Make the character visible

The C++ character intentionally contains no copyrighted or third-party art assets. Create a Blueprint child of `ADSHSurvivalCharacter`, assign a licensed skeletal mesh and animation Blueprint, and set that Blueprint as the default pawn in a child GameMode or project settings.

## 5. Verify the vertical slice

- Confirm the project compiles in the exact UE 5.9 installation.
- Open the greybox level and press Play.
- Verify WASD, mouse look, Space, Left Shift and E.
- Place Blueprint children of `AResourcePickup` in the level, assign a mesh and set their ResourceId / Amount.
- Inspect `SurvivalStats` and `Inventory` in the runtime character.
- Record the editor version, build output, runtime result and any remaining blockers.

Do not mark Unreal integration as validated based only on the Python CLI tests or on detecting the editor executable.
