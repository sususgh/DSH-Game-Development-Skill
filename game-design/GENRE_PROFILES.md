# Genre profiles

## AAA / large-scale
Start with a bounded vertical slice. Define world streaming, content budgets, LODs, animation complexity, cinematic scope, save strategy and profiling gates before expanding the world.

## Mobile
Design touch controls and readable UI first. Establish device tiers, memory/thermal/battery budgets, safe-area rules, network resilience and suspend/resume behavior.

## FPS / TPS
Build movement and camera before weapon variety. Define weapon states, reload, recoil feel, damage model, hit validation, animation, bot behavior and accessibility. For networked play, keep authoritative damage decisions on the server.

## Survival
Prototype the resource loop first: explore → gather → craft/build → survive → progress. Define inventory constraints, needs, world simulation, save/load and difficulty tuning. Avoid adding many survival meters before validating that each creates meaningful decisions.
