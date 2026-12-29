# Validation strategy

## Local checks
- Python compilation and unit tests for repository tooling.
- CLI doctor and plan smoke tests.
- Static checks for required docs and workflow files.

## Unreal integration checks
- Confirm exact engine version and project compatibility.
- Open the project in the editor and capture logs.
- Build the target configuration.
- Run gameplay automation tests and a short runtime smoke test.
- Verify imported assets, references, collision and materials.

## Platform checks
- **Windows:** package, launch, input, save/load and crash smoke tests.
- **Android:** install on representative low/mid/high devices; test touch, safe areas, suspend/resume, thermal and memory behavior.
- **iOS:** signing, install, lifecycle, touch and device performance checks.
- **Multiplayer:** latency, packet loss, reconnect, server authority, replication and abuse cases.

A CI pass for the Python helper is not evidence that an Unreal project builds or that a game is playable. Report each test category separately.
