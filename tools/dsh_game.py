#!/usr/bin/env python3
"""Small, dependency-free planner and environment diagnostic for DSH Game Skill."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

GENRES = ("aaa", "mobile", "fps", "tps", "survival", "hybrid")
PLATFORMS = ("windows", "android", "ios", "linux")
ENGINES = ("unreal",)


def find_unreal(explicit: str | None) -> str | None:
    candidates = [
        explicit,
        os.environ.get("DSH_GAME_UNREAL_EDITOR"),
        shutil.which("UnrealEditor"),
        shutil.which("UnrealEditor.exe"),
    ]
    for candidate in candidates:
        if candidate:
            path = Path(candidate).expanduser()
            if path.exists():
                return str(path.resolve())
            located = shutil.which(candidate)
            if located:
                return located
    return None


def doctor(args: argparse.Namespace) -> int:
    editor = find_unreal(args.unreal)
    result = {
        "python": sys.version.split()[0],
        "python_supported": sys.version_info >= (3, 10),
        "unreal_editor": editor,
        "unreal_detected": editor is not None,
        "automation_status": "not_configured",
        "note": "Editor detection does not prove that an authenticated automation bridge is connected.",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["python_supported"] else 2


def plan(args: argparse.Namespace) -> int:
    profile = {
        "aaa": ["vertical_slice", "world_streaming", "content_budgets", "profiling"],
        "mobile": ["touch_controls", "safe_areas", "device_tiers", "thermal_memory_budgets"],
        "fps": ["movement_camera", "weapon_states", "damage_validation", "bot_ai"],
        "tps": ["movement_camera", "weapon_states", "damage_validation", "animation"],
        "survival": ["resource_loop", "inventory", "crafting_building", "save_load", "world_simulation"],
        "hybrid": ["define_core_loop", "select_primary_genre", "vertical_slice"],
    }[args.genre]
    output = {
        "title": args.title,
        "genre": args.genre,
        "platform": args.platform,
        "engine": args.engine,
        "phase": "prototype",
        "recommended_first_milestone": "playable_vertical_slice",
        "systems_to_scope": profile,
        "next_steps": [
            "Complete game-design/GAME_BRIEF_TEMPLATE.md",
            "Set a minimum hardware and performance target",
            "Create a minimal Unreal project and validate one playable loop",
            "Record build and runtime test evidence",
        ],
        "limitations": [
            "This command plans work; it does not create or control an Unreal project.",
            "Editor automation and packaging require a configured and validated adapter.",
        ],
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="DSH Game Development Skill helper")
    sub = parser.add_subparsers(dest="command", required=True)
    p_doctor = sub.add_parser("doctor", help="Inspect Python and Unreal Editor availability")
    p_doctor.add_argument("--unreal", help="Path to Unreal Editor executable")
    p_doctor.set_defaults(func=doctor)
    p_plan = sub.add_parser("plan", help="Create a starter game-development plan")
    p_plan.add_argument("--genre", choices=GENRES, required=True)
    p_plan.add_argument("--platform", choices=PLATFORMS, required=True)
    p_plan.add_argument("--engine", choices=ENGINES, default="unreal")
    p_plan.add_argument("--title", default="Untitled Game")
    p_plan.set_defaults(func=plan)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
