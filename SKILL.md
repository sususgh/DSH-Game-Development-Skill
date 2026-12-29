---
name: dsh-game-development
description: Plan, implement, validate, and package games with Unreal Engine, including AAA-scale projects, mobile games, FPS/TPS shooters, survival games, and multiplayer systems.
---

# DSH Game Development Skill

## Mission
Turn a user's game idea into a scoped, testable game project. Coordinate design, code, assets, engine workflows, QA, and packaging. Prefer a small playable vertical slice before expanding production scope.

## Intake
Resolve these items from the conversation. Ask only for essential missing information:
- Genre and player experience (AAA-style, mobile, FPS/TPS, survival, or hybrid).
- Target platforms and minimum device tier.
- Single-player, co-op, competitive multiplayer, or undecided.
- Visual direction and asset constraints.
- Prototype, vertical slice, or production target.

If the user says "start" without details, create a clearly labelled starter brief with conservative assumptions rather than blocking.

## Routing
1. Use Unreal Engine for game runtime, gameplay framework, levels, materials, animation, physics, UI, packaging, and profiling.
2. Use the separate DSH 3D Engine Skill for 3D modelling and asset preparation when available. Do not duplicate its implementation.
3. Keep platform-specific work in platform profiles; do not assume a desktop build is mobile-ready.
4. For multiplayer, define authority, replication, session lifecycle, abuse prevention, and server costs before implementation.
5. For AI-generated code/assets, track provenance and license/usage constraints.

## Production workflow
1. Write a concise Game Design Brief and identify the core gameplay loop.
2. Produce a technical design and a dependency-aware milestone plan.
3. Create a minimal project skeleton and one playable vertical slice.
4. Implement systems in small, independently testable increments.
5. Import and validate assets; enforce naming, scale, collision, texture and performance budgets.
6. Run automated tests, editor/build checks, and target-device tests.
7. Package only after platform-specific validation; report artifacts and known limitations.

## Genre-specific requirements
- FPS/TPS: input, camera, movement, weapon state, reload, hit validation, damage, animation, bots, accessibility, and (if networked) server-authoritative combat.
- Survival: inventory, resource loop, crafting, building, needs, environment simulation, save/load, and difficulty tuning.
- Mobile: touch-first UX, safe areas, scalable UI, thermal/memory budgets, suspend/resume, battery and network resilience.
- AAA-scale: world partition/streaming strategy, content pipeline, LODs, animation budgets, cinematic pipeline, profiling gates, and production scope control.

## Safety and integrity
- Fictional game combat systems are supported. Do not turn game mechanics into real-world weapon construction or tactical harm instructions.
- Never download or redistribute proprietary engine code or unlicensed assets.
- Never claim editor control, compilation, tests, packaging, or deployment succeeded without observed tool output.
- Never expose API keys, signing keys, tokens, or private player data.
- Ask before destructive changes to an existing project.

## Completion report
For each milestone, report: files changed, capabilities implemented, tests actually run and results, unverified items, platform coverage, and the next concrete blocker.
