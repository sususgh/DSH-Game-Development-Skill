#!/usr/bin/env python3
"""Apply deterministic droplet erosion and generate ecology mask PNGs.

Inputs are generated from the existing DSH island heightmap function. Outputs:
- eroded 16-bit grayscale heightmap
- forest, grassland, rock and wetland 8-bit grayscale masks
- JSON metadata with seed, erosion settings and mask coverage

Standard-library only; no Unreal installation is required.
"""
from __future__ import annotations

import argparse
import json
import random
import struct
import zlib
from pathlib import Path

from generate_terrain_heightmap import generate_height_values, encode_grayscale16_png


def erode_height_values(rows: list[list[int]], seed: int, droplets: int = 2500,
                        max_steps: int = 24, erosion_rate: float = 0.0009) -> list[list[int]]:
    if droplets < 0 or max_steps < 1 or not 0.0 <= erosion_rate <= 0.02:
        raise ValueError("invalid erosion settings")
    height = len(rows)
    width = len(rows[0])
    grid = [[v / 65535.0 for v in row] for row in rows]
    rng = random.Random(seed)
    for _ in range(droplets):
        x = rng.randrange(1, width - 1)
        y = rng.randrange(1, height - 1)
        water = 1.0
        sediment = 0.0
        for _step in range(max_steps):
            # Keep the 3x3 neighborhood inside the grid; droplets reaching
            # the boundary deposit their remaining sediment and terminate.
            if x <= 1 or y <= 1 or x >= width - 2 or y >= height - 2:
                grid[y][x] = min(1.0, grid[y][x] + sediment * 0.35)
                break
            current = grid[y][x]
            lowest_x, lowest_y, lowest = x, y, current
            for oy in (-1, 0, 1):
                for ox in (-1, 0, 1):
                    if ox == 0 and oy == 0:
                        continue
                    candidate = grid[y + oy][x + ox]
                    if candidate < lowest:
                        lowest_x, lowest_y, lowest = x + ox, y + oy, candidate
            slope = current - lowest
            if slope <= 1e-8:
                # Deposit carried sediment when the droplet reaches a local basin.
                grid[y][x] = min(1.0, current + sediment * 0.35)
                break
            capacity = max(0.00002, slope * water * 3.0)
            if sediment > capacity:
                deposited = min(sediment - capacity, 0.002)
                grid[y][x] = min(1.0, current + deposited)
                sediment -= deposited
            else:
                removed = min((capacity - sediment) * erosion_rate, 0.003, current * 0.2)
                grid[y][x] = max(0.0, current - removed)
                sediment += removed
            x, y = lowest_x, lowest_y
            water *= 0.94
            if water < 0.12:
                grid[y][x] = min(1.0, grid[y][x] + sediment * 0.2)
                break
    return [[int(round(max(0.0, min(1.0, v)) * 65535)) for v in row] for row in grid]


def _png_chunk(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)


def encode_grayscale8_png(rows: list[list[int]]) -> bytes:
    height, width = len(rows), len(rows[0])
    raw = bytearray()
    for row in rows:
        raw.append(0)
        raw.extend(max(0, min(255, int(v))) for v in row)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr)
            + _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _png_chunk(b"IEND", b""))


def generate_masks(rows: list[list[int]], seed: int) -> dict[str, list[list[int]]]:
    height, width = len(rows), len(rows[0])
    masks = {name: [] for name in ("forest", "grassland", "rock", "wetland")}
    for y, row in enumerate(rows):
        forest_row, grass_row, rock_row, wet_row = [], [], [], []
        for x, raw in enumerate(row):
            elevation = raw / 65535.0
            # Stable low-frequency-looking hash moisture field.
            n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
            n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
            moisture = (n ^ (n >> 16)) / 0xFFFFFFFF
            # Estimate local slope from neighboring height samples.
            left, right = row[max(0, x - 1)], row[min(width - 1, x + 1)]
            up = rows[max(0, y - 1)][x]
            down = rows[min(height - 1, y + 1)][x]
            slope = (abs(right - left) + abs(down - up)) / (4.0 * 65535.0)
            is_land = elevation > 0.12
            forest = is_land and 0.23 < elevation < 0.67 and moisture > 0.48 and slope < 0.11
            grass = is_land and 0.16 < elevation < 0.72 and not forest and slope < 0.18
            rock = is_land and (elevation >= 0.67 or slope >= 0.18)
            wetland = is_land and elevation < 0.27 and moisture > 0.68
            forest_row.append(255 if forest else 0)
            grass_row.append(255 if grass else 0)
            rock_row.append(255 if rock else 0)
            wet_row.append(255 if wetland else 0)
        masks["forest"].append(forest_row)
        masks["grassland"].append(grass_row)
        masks["rock"].append(rock_row)
        masks["wetland"].append(wet_row)
    return masks


def generate(output: Path, width: int = 1009, height: int = 1009, seed: int = 42,
             droplets: int = 2500, max_steps: int = 24) -> dict:
    base = generate_height_values(width, height, seed)
    eroded = erode_height_values(base, seed, droplets, max_steps)
    masks = generate_masks(eroded, seed)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(encode_grayscale16_png(eroded))
    mask_files = {}
    coverage = {}
    for name, mask in masks.items():
        path = output.with_name(output.stem + "_" + name + "_mask.png")
        path.write_bytes(encode_grayscale8_png(mask))
        mask_files[name] = path.name
        coverage[name] = round(sum(sum(1 for v in row if v) for row in mask) / (width * height), 5)
    metadata = {
        "schema_version": 1,
        "generator": "DSH erosion and ecology masks",
        "seed": seed,
        "width": width,
        "height": height,
        "erosion": {"algorithm": "deterministic downhill droplet erosion", "droplets": droplets, "max_steps": max_steps},
        "heightmap": output.name,
        "heightmap_bit_depth": 16,
        "mask_bit_depth": 8,
        "masks": mask_files,
        "coverage_fraction": coverage,
        "note": "Masks are prototype placement guides, not final biome art or physically validated hydrology."
    }
    output.with_name(output.stem + "_ecology.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="Generated/Terrain/survival_island_eroded.png")
    parser.add_argument("--width", type=int, default=1009)
    parser.add_argument("--height", type=int, default=1009)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--droplets", type=int, default=2500)
    parser.add_argument("--max-steps", type=int, default=24)
    args = parser.parse_args()
    print(json.dumps(generate(Path(args.output), args.width, args.height, args.seed,
                              args.droplets, args.max_steps), indent=2))


if __name__ == "__main__":
    main()
