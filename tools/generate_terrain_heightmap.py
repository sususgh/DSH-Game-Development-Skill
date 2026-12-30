#!/usr/bin/env python3
"""Generate a deterministic 16-bit PNG heightmap for an island survival world.

This tool uses only the Python standard library. The output is suitable as a
heightmap source for Unreal Landscape import. It does not create a Landscape
inside the Unreal Editor by itself.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import struct
import zlib
from pathlib import Path


def _chunk(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)


def _smooth_noise(x: float, y: float, rng: random.Random, scale: float) -> float:
    # Deterministic smooth value noise with bilinear interpolation.
    gx, gy = x / scale, y / scale
    ix, iy = math.floor(gx), math.floor(gy)
    fx, fy = gx - ix, gy - iy
    fx = fx * fx * (3.0 - 2.0 * fx)
    fy = fy * fy * (3.0 - 2.0 * fy)
    def value(px: int, py: int) -> float:
        # Fast integer hash: avoid constructing millions of Random instances
        # for production-sized heightmaps.
        n = (px * 374761393 + py * 668265263 + rng.seed_value * 1442695041) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        n ^= n >> 16
        return (n / 0xFFFFFFFF) * 2.0 - 1.0
    a = value(ix, iy) * (1-fx) + value(ix+1, iy) * fx
    b = value(ix, iy+1) * (1-fx) + value(ix+1, iy+1) * fx
    return a * (1-fy) + b * fy


def generate_height_values(width: int, height: int, seed: int) -> list[list[int]]:
    if width < 33 or height < 33 or width > 4097 or height > 4097:
        raise ValueError("width and height must each be between 33 and 4097")
    if width % 2 == 0 or height % 2 == 0:
        raise ValueError("width and height must be odd for a centered landscape heightmap")
    rng = random.Random(seed)
    rng.seed_value = seed
    values: list[list[int]] = []
    for py in range(height):
        row = []
        ny = (py / (height - 1)) * 2.0 - 1.0
        for px in range(width):
            nx = (px / (width - 1)) * 2.0 - 1.0
            radius = math.sqrt((nx * 0.94) ** 2 + (ny * 0.94) ** 2)
            island = max(0.0, min(1.0, (1.0 - radius) / 0.34))
            broad = _smooth_noise(nx * 1000, ny * 1000, rng, 290.0)
            detail = _smooth_noise(nx * 1000, ny * 1000, rng, 95.0)
            ridge = max(0.0, 1.0 - abs(_smooth_noise(nx * 1000, ny * 1000, rng, 410.0)))
            mountain_belt = math.exp(-((nx + 0.18) ** 2 / 0.20 + (ny - 0.08) ** 2 / 0.42))
            elevation = 0.13 + island * (0.25 + 0.13 * broad + 0.055 * detail)
            elevation += island * mountain_belt * (0.27 + 0.12 * ridge)
            # Carve a winding river valley from the north interior toward the south coast.
            river_x = 0.18 * math.sin(ny * 3.2) - 0.05
            river_distance = abs(nx - river_x)
            river = math.exp(-((river_distance / 0.035) ** 2)) * island
            elevation -= 0.12 * river
            # A small inland lake in the eastern lowland.
            lake = math.sqrt(((nx - 0.43) / 0.16) ** 2 + ((ny + 0.12) / 0.13) ** 2)
            elevation -= 0.15 * max(0.0, min(1.0, (1.0 - lake) * 5.0))
            # Smooth ocean shelf around the island edge.
            elevation *= island
            normalized = max(0.0, min(1.0, elevation))
            row.append(int(round(normalized * 65535)))
        values.append(row)
    return values


def encode_grayscale16_png(rows: list[list[int]]) -> bytes:
    height = len(rows)
    width = len(rows[0])
    raw = bytearray()
    for row in rows:
        raw.append(0)  # PNG filter: None
        for value in row:
            raw.extend(struct.pack(">H", value))
    ihdr = struct.pack(">IIBBBBB", width, height, 16, 0, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


def generate(output: Path, width: int = 1009, height: int = 1009, seed: int = 42) -> dict:
    rows = generate_height_values(width, height, seed)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(encode_grayscale16_png(rows))
    metadata = {
        "schema_version": 1,
        "generator": "DSH procedural island heightmap",
        "seed": seed,
        "width": width,
        "height": height,
        "bit_depth": 16,
        "format": "PNG grayscale",
        "recommended_unreal_import": {
            "section_size": "choose a supported Landscape component layout matching the heightmap dimensions",
            "scale_xy": [100.0, 100.0],
            "scale_z": 100.0,
            "note": "Review vertical scale and sea level in Unreal; heightmap values are normalized and are not physical meters."
        },
        "heightmap": output.name,
        "min_value": min(min(row) for row in rows),
        "max_value": max(max(row) for row in rows)
    }
    output.with_suffix(".json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="Generated/Terrain/survival_island_heightmap.png")
    parser.add_argument("--width", type=int, default=1009)
    parser.add_argument("--height", type=int, default=1009)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    print(json.dumps(generate(Path(args.output), args.width, args.height, args.seed), indent=2))


if __name__ == "__main__":
    main()
