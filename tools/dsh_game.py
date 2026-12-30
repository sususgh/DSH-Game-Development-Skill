#!/usr/bin/env python3
"""Dependency-free CLI for DSH game planning and engine discovery."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

from engine_selector import discover_engines, find_unreal, recommend_engine

GENRES = ("aaa", "mobile", "fps", "tps", "survival", "hybrid", "2d", "indie", "puzzle")
PLATFORMS = ("windows", "android", "ios", "linux", "web", "mobile")
FIDELITIES = ("light", "balanced", "high")
WORLD_SCALES = ("small", "medium", "large")


def doctor(args: argparse.Namespace) -> int:
    result = discover_engines()
    result["python"] = sys.version.split()[0]
    result["python_supported"] = sys.version_info >= (3, 10)
    if args.unreal:
        path = Path(args.unreal).expanduser()
        result["engines"]["unreal"]["installed"] = path.is_file()
        result["engines"]["unreal"]["executable"] = str(path.resolve()) if path.is_file() else None
    result["summary"] = "discovery_only"
    result["automation_status"] = "not_assessed"
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["python_supported"] else 2


def select(args: argparse.Namespace) -> int:
    inventory = discover_engines()
    installed = {name: item["installed"] for name, item in inventory["engines"].items()}
    result = recommend_engine(args.genre, args.platform, args.visual_fidelity, args.world_scale, installed)
    result["project"] = {"title": args.title, "genre": args.genre, "platform": args.platform}
    result["detected_engines"] = inventory["engines"]
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def plan(args: argparse.Namespace) -> int:
    profile = {
        "aaa": ["vertical_slice", "world_streaming", "content_budgets", "profiling"],
        "mobile": ["touch_controls", "safe_areas", "device_tiers", "thermal_memory_budgets"],
        "mobile": ["touch_controls", "safe_areas", "device_tiers", "thermal_memory_budgets"],
        "fps": ["movement_camera", "weapon_states", "damage_validation", "bot_ai"],
        "tps": ["movement_camera", "weapon_states", "damage_validation", "animation"],
        "survival": ["resource_loop", "inventory", "crafting_building", "save_load", "world_simulation"],
        "hybrid": ["define_core_loop", "select_primary_genre", "vertical_slice"],
        "2d": ["core_loop", "input", "ui", "level_flow"],
        "indie": ["core_loop", "scope_budget", "asset_pipeline", "release_plan"],
        "puzzle": ["puzzle_rules", "level_authoring", "hint_system", "accessibility"],
    }[args.genre]
    output = {
        "title": args.title, "genre": args.genre, "platform": args.platform,
        "engine": args.engine, "phase": "prototype",
        "recommended_first_milestone": "playable_vertical_slice",
        "systems_to_scope": profile,
        "next_steps": ["Complete the game design brief", "Inspect installed engines and target SDKs",
                       "Build a proof-of-capability project", "Record build and runtime test evidence"],
        "limitations": ["Planning does not create or control an engine project.",
                        "Editor automation and packaging require a configured and validated adapter."],
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="DSH Game Development Skill helper")
    sub = parser.add_subparsers(dest="command", required=True)
    p_doctor = sub.add_parser("doctor", help="Discover local game engines and asset tools")
    p_doctor.add_argument("--unreal", help="Optional explicit Unreal Editor executable path")
    p_doctor.set_defaults(func=doctor)
    p_select = sub.add_parser("select-engine", help="Recommend a runtime engine from project requirements")
    p_select.add_argument("--genre", choices=GENRES, required=True)
    p_select.add_argument("--platform", choices=PLATFORMS, required=True)
    p_select.add_argument("--visual-fidelity", choices=FIDELITIES, default="balanced")
    p_select.add_argument("--world-scale", choices=WORLD_SCALES, default="medium")
    p_select.add_argument("--title", default="Untitled Game")
    p_select.set_defaults(func=select)
    p_plan = sub.add_parser("plan", help="Create a starter game-development plan")
    p_plan.add_argument("--genre", choices=GENRES, required=True)
    p_plan.add_argument("--platform", choices=PLATFORMS, required=True)
    p_plan.add_argument("--engine", choices=("unreal", "unity", "godot"), default="unreal")
    p_plan.add_argument("--title", default="Untitled Game")
    p_plan.set_defaults(func=plan)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
