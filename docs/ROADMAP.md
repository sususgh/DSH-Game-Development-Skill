# Roadmap

## Phase 1 — Foundation
- [x] Repository structure and AI Skill instructions
- [x] Game brief / technical planning conventions
- [x] Local diagnostic and plan CLI
- [x] Unit tests and CI workflow

## Phase 2 — Survival vertical-slice source
- [x] Unreal C++ starter project descriptor and module
- [x] Third-person character movement, camera and interaction
- [x] Basic hunger, thirst and health component
- [x] Resource pickup and prototype inventory
- [x] Unreal Python greybox-level generation script
- [ ] Compile and run in the target Unreal 5.9 installation
- [ ] Add playable level, HUD, meshes and animations
- [ ] Add automated editor/runtime smoke test

## Phase 3 — Hybrid engine foundation
- [x] Initial explainable engine-selection rules and CLI
- [x] Local executable discovery for Unreal, Unity and Godot
- [x] Conservative automation status reporting (discovery is not editor control)
- [ ] Common adapter contract implementation and capability reporting
- [ ] Validate discovery/version probes on Windows, Linux and macOS
- [ ] Unity adapter: detect, validate, create/open, build and smoke-test
- [ ] Godot adapter: detect, validate, create/open, export and smoke-test
- [x] Game-side Blender delegation through the separate DSH-3D-Engine-Skill CLI
- [x] Initial survival resource GLB generation example
- [x] Asset manifest and conservative GLB/glTF/FBX validation
- [ ] Real BlenderDA execution and exported asset validation on Windows
- [x] Initial Unreal Editor Python manifest importer
- [x] Initial Unity Editor manifest staging importer
- [x] Initial Godot EditorScript manifest staging importer
- [x] Unreal importer can place manifest-configured StaticMesh assets into the open level and save a JSON report
- [x] Sample survival manifest path aligned with Blender export location
- [x] Add manifest-driven Unreal survival greybox generator (ground, shelter, road, resource placeholders, trees and PlayerStart)
- [ ] Execute Unreal import/placement and greybox generation in the target UE 5.9 project and inspect report/level
- [ ] In-editor acceptance test on the target machine for Unity and Godot
- [ ] AI specialist-agent task orchestration and evidence tracking

## Phase 4 — Genre kits
- [ ] FPS/TPS weapon and combat kit
- [ ] Survival crafting/building and save/load
- [ ] Mobile touch/UI/performance profile
- [ ] NPC behavior and navigation

## Phase 5 — Production capabilities
- [ ] Secure local editor bridge
- [ ] Multiplayer replication and dedicated-server testbed
- [ ] Large-world streaming and content validation
- [ ] Android/iOS device matrix and signing pipeline

## Phase 6 — Release readiness
- [ ] Reproducible builds
- [ ] License and asset provenance audit
- [ ] Security/privacy review
- [ ] Release checklist and artifact verification
