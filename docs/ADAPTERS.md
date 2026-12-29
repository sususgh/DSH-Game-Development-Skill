# Adapter contracts

## Unreal Engine adapter

Expected capabilities (each must be implemented and integration-tested before being advertised as available):
- discover editor installation and version;
- validate project path and project descriptor;
- create/open project through an approved local bridge;
- execute editor tasks and collect structured logs;
- import assets and validate references;
- run build, automation tests and packaging;
- return artifact paths and exit status.

Preferred bridge order: dedicated Unreal Editor plugin or authenticated local agent; supported editor scripting interfaces; command-line build/cook operations. Do not assume arbitrary GUI control is reliable.

## DSH 3D Engine Skill

Delegate modelling, retopology, UV, materials, rigging and animation asset work through its published Skill interface. Exchange files through explicit project paths and manifests. Do not vendor its repository.

## Platform adapters

Android and iOS adapters must report SDK/toolchain versions, signing prerequisites, device availability and packaging status. Multiplayer adapters must define hosting provider, server authority, session flow, telemetry, privacy and operating cost.

## Capability states

Use only: `planned`, `detected`, `configured`, `connected`, `validated`. A capability may be called operational only after a representative integration test passes.
