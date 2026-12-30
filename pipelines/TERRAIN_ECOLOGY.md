# Terrain erosion and ecology masks

Generate a deterministic eroded island heightmap and four ecology masks:

```bash
python tools/generate_ecology_maps.py --output Generated/Terrain/survival_island_eroded.png --width 1009 --height 1009 --seed 42 --droplets 2500 --max-steps 24
```

Outputs:
- `survival_island_eroded.png`: 16-bit grayscale heightmap.
- `survival_island_eroded_forest_mask.png`: forest placement mask.
- `survival_island_eroded_grassland_mask.png`: grassland placement mask.
- `survival_island_eroded_rock_mask.png`: exposed rock/highland mask.
- `survival_island_eroded_wetland_mask.png`: wetland placement mask.
- `survival_island_eroded_ecology.json`: seed, settings, filenames and coverage fractions.

The erosion pass uses deterministic downhill droplets that remove material along slopes and deposit some sediment in local basins. It is a lightweight visual prototype, not a physically calibrated erosion or watershed solver.

## Unreal use

Import the 16-bit heightmap through Landscape Mode. Use the 8-bit masks as inputs to Landscape material layers, procedural foliage placement filters or editor-side scatter tools. White means eligible; black means excluded. Verify orientation and alignment after import because the masks must use exactly the same dimensions and Landscape transform as the heightmap.

This milestone produces data assets only. It does not automatically spawn foliage actors, create water-body actors, bake navigation or validate gameplay in Unreal. Those require a later editor integration and in-engine acceptance pass.
