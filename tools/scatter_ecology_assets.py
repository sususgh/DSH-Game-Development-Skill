#!/usr/bin/env python3
"""Create deterministic Unreal-ready ecology scatter points from DSH biome masks."""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from generate_terrain_heightmap import generate_height_values
from generate_ecology_maps import erode_height_values, generate_masks


def build_scatter(rows, masks, seed=42, world_size=100000.0, cell_size=18,
                  max_instances=12000):
    if world_size <= 0 or cell_size < 2 or max_instances < 1:
        raise ValueError("world_size, cell_size and max_instances must be positive")
    height, width = len(rows), len(rows[0])
    rng = random.Random(seed)
    assets = []
    counts = {"trees": 0, "shrubs": 0, "flowers": 0, "grass": 0, "resources": 0}
    stride = max(2, cell_size)
    for y0 in range(1, height - 1, stride):
        for x0 in range(1, width - 1, stride):
            x = min(width - 2, x0 + rng.randrange(stride))
            y = min(height - 2, y0 + rng.randrange(stride))
            elevation = rows[y][x] / 65535.0
            is_forest = masks["forest"][y][x] == 255
            is_grass = masks["grassland"][y][x] == 255
            is_rock = masks["rock"][y][x] == 255
            is_wet = masks["wetland"][y][x] == 255
            if not (is_forest or is_grass or is_rock or is_wet):
                continue
            wx = (x / (width - 1) - 0.5) * world_size
            wy = (0.5 - y / (height - 1)) * world_size
            wz = elevation * 12000.0
            roll = rng.random()
            candidates = []
            if is_forest:
                tree = "pine" if elevation > 0.48 else "broadleaf"
                candidates.append(("tree", tree, 0.72))
                candidates.append(("shrub", "forest_shrub", 0.18))
                candidates.append(("resource", "wood_node", 0.10))
            elif is_wet:
                candidates.append(("shrub", "reeds", 0.45))
                candidates.append(("resource", "herb_node", 0.25))
                candidates.append(("flower", "wetland_flower", 0.30))
            elif is_rock:
                candidates.append(("resource", "stone_node", 0.60))
                candidates.append(("resource", "iron_ore_node", 0.18 if elevation > 0.72 else 0.06))
                candidates.append(("shrub", "alpine_shrub", 0.12))
                candidates.append(("flower", "mountain_flower", 0.10))
            else:
                candidates.append(("grass", "grass_tuft", 0.55))
                candidates.append(("flower", "meadow_flower", 0.20))
                candidates.append(("shrub", "berry_bush", 0.15))
                candidates.append(("resource", "herb_node", 0.10))
            total = sum(weight for _, _, weight in candidates)
            pick = roll * total
            chosen = candidates[-1]
            for item in candidates:
                pick -= item[2]
                if pick <= 0:
                    chosen = item
                    break
            category, asset, _ = chosen
            counts[{"tree":"trees","shrub":"shrubs","flower":"flowers","grass":"grass","resource":"resources"}[category]] += 1
            assets.append({
                "id": f"{category}_{len(assets)+1:05d}",
                "category": category,
                "asset_key": asset,
                "transform": {
                    "location": [round(wx, 2), round(wy, 2), round(wz, 2)],
                    "rotation": [0.0, round(rng.uniform(0, 360), 2), 0.0],
                    "scale": [round(rng.uniform(0.82, 1.22), 2)] * 3
                },
                "biome": "forest" if is_forest else "wetland" if is_wet else "rock" if is_rock else "grassland"
            })
            if len(assets) >= max_instances:
                return {"schema_version":1,"coordinate_system":"Unreal-like centimeters; origin centered",
                        "source_dimensions":[width,height],"world_size_cm":world_size,"seed":seed,
                        "counts":counts,"instances":assets,"truncated":True}
    return {"schema_version":1,"coordinate_system":"Unreal-like centimeters; origin centered",
            "source_dimensions":[width,height],"world_size_cm":world_size,"seed":seed,
            "counts":counts,"instances":assets,"truncated":False}


def generate(output: Path, width=257, height=257, seed=42, droplets=1200,
             max_steps=20, world_size=100000.0, cell_size=18, max_instances=12000):
    base = generate_height_values(width, height, seed)
    eroded = erode_height_values(base, seed, droplets, max_steps)
    masks = generate_masks(eroded, seed)
    result = build_scatter(eroded, masks, seed, world_size, cell_size, max_instances)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="Generated/Ecology/survival_ecology_scatter.json")
    parser.add_argument("--width", type=int, default=257)
    parser.add_argument("--height", type=int, default=257)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--droplets", type=int, default=1200)
    parser.add_argument("--max-steps", type=int, default=20)
    parser.add_argument("--world-size", type=float, default=100000.0)
    parser.add_argument("--cell-size", type=int, default=18)
    parser.add_argument("--max-instances", type=int, default=12000)
    args = parser.parse_args()
    result = generate(Path(args.output), args.width, args.height, args.seed,
                      args.droplets, args.max_steps, args.world_size,
                      args.cell_size, args.max_instances)
    print(json.dumps({k:v for k,v in result.items() if k != "instances"}, indent=2))


if __name__ == "__main__":
    main()
