# Hybrid Engine Architecture and Automatic Selection

## Decision

DSH Game Development uses a hybrid, adapter-based architecture. The AI orchestrator selects a primary runtime engine from the project brief and verified local capabilities. Blender is the shared 3D asset workstation; it is not a game runtime engine. AI agents coordinate design, implementation, asset production, level construction, QA, profiling and release.

## Engine roles

| Tool | Primary fit | Important constraints |
|---|---|---|
| Unreal Engine | High-fidelity 3D, AAA-style production, large worlds, advanced rendering and complex 3D gameplay | Higher hardware/build complexity; confirm engine version, C++ toolchain, target platform and licensing terms |
| Unity | Mobile-first projects, broad cross-platform delivery, 2D/3D projects and established platform workflows | Confirm Unity version, render pipeline, package compatibility, platform modules and licensing terms |
| Godot | Lightweight projects, 2D, indie games and suitably scoped 3D projects | Validate rendering, console/platform export requirements and required extensions for the target |
| Blender | Modeling, sculpting, UVs, materials, rigging, animation and asset interchange | Produces assets, not the playable game runtime; validate export/import and asset licensing |

The orchestrator must not assume that one engine is universally best. A project may use one primary engine and auxiliary tools, but cross-engine runtime coupling is not the default.

## Selection workflow

1. Parse genre, camera, visual fidelity, world size, simulation complexity, target devices, networking, team constraints and delivery deadline.
2. Inspect locally installed engine versions, export modules, plugins, hardware, available disk space and automation permissions.
3. Score each engine against the project requirements. Treat hard platform constraints as gates, not soft preferences.
4. Select one primary engine and record rejected alternatives with reasons.
5. Produce a reproducible project plan and a small proof-of-capability build before large-scale implementation.
6. Re-evaluate only when requirements or verified environment facts materially change.

## Default routing heuristics

- High-fidelity 3D, large world streaming, complex simulation or AAA-style production: evaluate Unreal first.
- Mobile-first Android/iOS or broad cross-platform requirements: evaluate Unity first; compare Godot for smaller scopes.
- Lightweight 2D, indie and compact projects: evaluate Godot first.
- Shared custom 3D assets, procedural modeling, rigging and batch conversion: use Blender where appropriate, regardless of runtime engine.

These are starting heuristics, not guarantees. Platform support, developer familiarity, licensing, hardware, plugin availability and build validation can change the decision.

## Blender asset pipeline

- Generate or edit assets in Blender through supported Python/API workflows or the separate DSH 3D Engine Skill.
- Preserve editable source files and export engine-ready formats such as glTF/GLB or FBX when suitable.
- Validate scale, transforms, normals, UVs, materials, skeletons, animation clips, collision and texture budgets.
- Keep source asset, exported asset, provenance, license and import settings traceable.
- Do not copy the implementation of the separate DSH 3D Engine Skill into this repository; integrate through documented interfaces.

## AI agent responsibilities

- Producer/orchestrator: scope, engine decision, dependencies, task graph and milestone acceptance.
- Game designer: game brief, core loop, progression, systems and balancing.
- Programmer: gameplay code, tools, integration and code review.
- Technical artist/modeling agent: asset briefs, Blender operations, materials, rigging and import validation.
- Level designer: greyboxing, world layout, encounter and navigation validation.
- QA agent: build/run checks, gameplay test plans, regression reports and reproducible bug reports.
- Performance/release agent: profiling, optimization, packaging, platform checks and release notes.

Agents must use explicit tool permissions and report evidence. A plan or generated script is not proof that an editor action, build, test or package succeeded.

## Required adapter contract

Each engine adapter must expose or document:
- detect_installation and report exact version;
- validate_project and report dependencies;
- create_or_open_project without overwriting existing user data;
- import_assets and report warnings/errors;
- execute_editor_task through an authenticated, permission-scoped bridge;
- build and package for an explicitly selected target;
- run_smoke_tests and collect logs/screenshots where available;
- profile and export machine-readable metrics where supported.

An adapter must declare unsupported operations rather than silently pretending to perform them. Secrets must be stored outside the repository. Destructive operations require explicit approval.

## Evidence and acceptance

Every milestone records engine/version, OS, target device, commands/actions, exit status, test results, logs/artifacts and unresolved issues. Mark a capability complete only after the relevant integration test passes in the target environment.
