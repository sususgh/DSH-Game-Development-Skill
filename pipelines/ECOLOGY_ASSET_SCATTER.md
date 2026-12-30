# Ecology asset scatter manifest

Generate a deterministic, engine-neutral scatter manifest from the procedural island and ecology masks:

```bash
python tools/scatter_ecology_assets.py --output Generated/Ecology/survival_ecology_scatter.json --width 257 --height 257 --seed 42 --droplets 1200 --max-steps 20 --world-size 100000 --cell-size 18 --max-instances 12000
```

The JSON contains Unreal-centimeter-style centered coordinates and asset keys for pine/broadleaf trees, shrubs, reeds, flowers, grass tufts, berry bushes, wood/stone/iron/herb resource nodes. Every instance has a stable ID, category, asset key, transform and source biome.

## Unreal integration contract

The manifest intentionally refers to logical asset keys, not hard-coded project asset paths. The consuming Unreal Editor integration must map each key to a project-authored Static Mesh or Blueprint, validate that the asset exists, then place instances using Instanced Static Mesh / Hierarchical Instanced Static Mesh components where appropriate. Missing assets must be reported and skipped, not silently replaced with guessed paths.

Coordinates are centered in XY and elevation is a normalized prototype conversion. Match the Landscape transform and vertical scale before import. This milestone produces a placement manifest only; it does not yet spawn actors in Unreal.

## Controls and limits

- `--seed`: reproducible layout.
- `--cell-size`: placement sampling interval in source pixels.
- `--max-instances`: hard safety cap.
- `--world-size`: horizontal map width in Unreal-style centimeters.

The current biome masks are heuristic and the placement probabilities are prototype defaults, not ecology simulation or balanced gameplay data.
