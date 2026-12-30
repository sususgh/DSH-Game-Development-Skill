# Procedural survival terrain heightmaps

Generate a deterministic 16-bit grayscale PNG island heightmap using only Python's standard library:

```bash
python tools/generate_terrain_heightmap.py --output Generated/Terrain/survival_island_heightmap.png --width 1009 --height 1009 --seed 42
```

The command also writes a JSON sidecar containing dimensions, seed, value range and suggested import starting points. Use odd dimensions; the generator currently accepts 33–4097 pixels per side. Reusing the same seed and dimensions reproduces the same heightmap.

## Terrain features

The first generator combines broad island falloff, smooth multi-scale noise, a raised mountain belt, a winding river valley and a shallow inland lake depression. This is a heightmap prototype, not a hydrology simulation or a production biome generator.

## Import into Unreal Engine 5.9

1. Generate the PNG and inspect the JSON sidecar.
2. Open Unreal Editor and create/open a disposable level.
3. In Landscape Mode, choose **Import from File** and select the generated 16-bit PNG.
4. Choose a Landscape component layout accepted by the editor for the chosen image dimensions. Unreal validates supported sizes; if 1009 is not accepted by the selected layout, regenerate at a supported odd dimension and update the command.
5. Adjust XY and Z scale after inspecting the result. The sidecar's scale values are starting points, not guaranteed world dimensions.
6. Set a water plane/mesh at the desired sea level; the heightmap itself does not create a water body.
7. Save the level and visually inspect mountain slopes, river continuity and lake basin.

The generator creates a portable heightmap and metadata only. It does not call undocumented Unreal APIs or claim to import/create a Landscape automatically. Landscape import is an explicit Editor operation in this milestone.

## Known limitations

No erosion simulation, real river hydrology, biome masks, foliage placement, water-body actors, collision/navmesh build or runtime streaming is generated yet. Those are follow-up milestones.
