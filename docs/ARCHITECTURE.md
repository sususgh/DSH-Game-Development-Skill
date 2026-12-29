# Architecture

## Separation of concerns

- **Game design layer:** brief, pillars, core loop, feature scope, progression, UX and acceptance criteria.
- **Orchestration layer:** interprets requests, creates work plans, chooses adapters and records validation evidence.
- **Engine layer:** Unreal Engine project, gameplay framework, editor automation and packaging.
- **Asset layer:** separate DSH 3D Engine Skill and licensed external assets.
- **QA layer:** automated tests, editor validation, performance profiling and device checks.

## Adapter boundary

Adapters must expose explicit capabilities and report their version, prerequisites, supported operations and errors. A detected executable is not an available automation capability. Every mutating editor operation must have a clear target project and should be logged.

## Project profiles

A project profile records genre, platforms, rendering target, input model, networking model, minimum hardware, performance budgets and required test gates. Profiles are starting points, not a substitute for project-specific engineering.
