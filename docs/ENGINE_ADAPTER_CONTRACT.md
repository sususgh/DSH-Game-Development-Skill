# Engine Adapter Contract

This document defines the integration boundary between the DSH AI orchestrator and each supported runtime/editor.

## Required metadata

Every adapter reports:
- engine identifier and exact version;
- executable/project path (never credentials);
- host OS and supported target platforms;
- installed modules/plugins and missing dependencies;
- automation bridge type, connection state and granted permissions.

## Required operations

| Operation | Expected behavior |
|---|---|
| detect | Discover installation and exact version; no claim of control |
| validate | Check project structure, dependencies and target compatibility |
| create/open | Create a new project or open an existing one without destructive overwrite |
| import assets | Import selected assets and return per-asset diagnostics |
| editor task | Execute an explicitly scoped editor operation through an authenticated bridge |
| build/package | Build only the requested target and return logs, exit status and artifact paths |
| test | Run available smoke/automation tests and report actual results |
| profile | Capture supported performance metrics and identify sampling conditions |

## Engine-specific adapters

- Unreal: editor Python/Editor Utility workflows or a secured local editor plugin/agent; UnrealBuildTool for builds.
- Unity: Editor scripting/package workflows and Unity batch mode where supported.
- Godot: editor scripting/command-line project workflows and export templates.
- Blender: Python scripting and background mode for asset operations.

These are integration targets, not claims that all adapters are already implemented.

## Security and reliability

- Use local authenticated IPC or another permission-scoped bridge; never expose an unauthenticated editor-control port.
- Keep tokens, signing keys and credentials outside source control.
- Require explicit approval before deleting, overwriting, publishing or spending money.
- Capture logs and return structured status; do not infer success from process launch alone.
- Make operations idempotent where possible and support cancellation/timeouts.
