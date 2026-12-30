#!/usr/bin/env python3
"""Validate game asset manifests and delegate Blender execution to DSH-3D-Engine-Skill."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

SUPPORTED_FORMATS = {"glb", "gltf", "fbx", "obj"}
GLB_MAGIC = b"glTF"


def validate_asset_file(path: Path, fmt: str) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"file_not_found: {path}"]
    if path.stat().st_size == 0:
        return [f"empty_file: {path}"]
    if fmt == "glb":
        with path.open("rb") as stream:
            header = stream.read(12)
        if len(header) != 12 or header[:4] != GLB_MAGIC:
            errors.append("invalid_glb_magic_or_header")
        else:
            version = int.from_bytes(header[4:8], "little")
            declared_length = int.from_bytes(header[8:12], "little")
            if version != 2:
                errors.append(f"unsupported_glb_version: {version}")
            if declared_length != path.stat().st_size:
                errors.append("glb_declared_length_mismatch")
    elif fmt == "gltf":
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(payload, dict) or "asset" not in payload:
                errors.append("gltf_missing_asset_metadata")
        except (UnicodeDecodeError, json.JSONDecodeError):
            errors.append("invalid_gltf_json")
    elif fmt == "fbx":
        with path.open("rb") as stream:
            header = stream.read(32)
        if not (header.startswith(b"Kaydara FBX Binary") or b"FBX" in header):
            errors.append("unrecognized_fbx_header")
    return errors


def validate_manifest(manifest_path: Path) -> dict[str, Any]:
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return {"status": "failed", "errors": [f"manifest_read_error: {exc}"], "assets": []}
    assets = manifest.get("assets") if isinstance(manifest, dict) else None
    if not isinstance(assets, list):
        return {"status": "failed", "errors": ["manifest_assets_must_be_a_list"], "assets": []}
    results = []
    for item in assets:
        if not isinstance(item, dict):
            results.append({"status": "failed", "errors": ["asset_entry_must_be_an_object"]})
            continue
        relpath = item.get("path")
        fmt = str(item.get("format", "")).lower()
        if not isinstance(relpath, str) or not relpath:
            results.append({"name": item.get("name"), "status": "failed", "errors": ["asset_path_required"]})
            continue
        if fmt not in SUPPORTED_FORMATS:
            results.append({"name": item.get("name"), "path": relpath, "status": "failed",
                            "errors": [f"unsupported_format: {fmt}"]})
            continue
        path = (manifest_path.parent / relpath).resolve()
        errors = validate_asset_file(path, fmt)
        results.append({"name": item.get("name"), "path": str(path),
                         "format": fmt, "status": "passed" if not errors else "failed",
                         "bytes": path.stat().st_size if path.is_file() else None, "errors": errors})
    failed = sum(item["status"] != "passed" for item in results)
    return {"status": "passed" if not failed else "failed", "total": len(results),
            "passed": len(results) - failed, "failed": failed, "assets": results}


def run_blender(args: argparse.Namespace) -> int:
    skill_root = Path(args.dsh_3d_skill).expanduser().resolve() if args.dsh_3d_skill else Path(
        os.environ.get("DSH_3D_SKILL_ROOT", "")
    ).expanduser().resolve()
    cli = skill_root / "tools" / "dsh3d.py"
    script = Path(args.script).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    if not cli.is_file():
        print(json.dumps({"status": "blocked", "reason": "DSH-3D-Engine-Skill CLI not found",
                          "expected": str(cli)}, ensure_ascii=False, indent=2))
        return 2
    if not script.is_file():
        print(json.dumps({"status": "failed", "reason": "Blender script not found",
                          "script": str(script)}, ensure_ascii=False, indent=2))
        return 2
    if output.exists() and not args.overwrite:
        print(json.dumps({"status": "blocked", "reason": "output already exists; pass --overwrite to replace",
                          "output": str(output)}, ensure_ascii=False, indent=2))
        return 3
    output.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["DSH_GAME_ASSET_OUTPUT"] = str(output)
    command = [sys.executable, str(cli), "blender-script", "--script", str(script)]
    if args.blender:
        command.extend(["--blender", args.blender])
    completed = subprocess.run(command, env=env, check=False)
    result = {"status": "passed" if completed.returncode == 0 and output.is_file() else "failed",
              "exit_code": completed.returncode, "output": str(output),
              "output_exists": output.is_file(),
              "note": "A successful process exit is not a substitute for validating the exported asset."}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "passed" else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="DSH game asset pipeline")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate", help="Validate exported assets against a JSON manifest")
    validate.add_argument("--manifest", required=True)
    validate.set_defaults(func=lambda a: validate_manifest(Path(a.manifest).expanduser().resolve()))
    blender = sub.add_parser("run-blender", help="Delegate a Blender script to the separate DSH 3D Skill")
    blender.add_argument("--script", required=True)
    blender.add_argument("--output", required=True)
    blender.add_argument("--dsh-3d-skill")
    blender.add_argument("--blender")
    blender.add_argument("--overwrite", action="store_true")
    blender.set_defaults(func=run_blender)
    args = parser.parse_args()
    result = args.func(args)
    if isinstance(result, dict):
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["status"] == "passed" else 1
    return result


if __name__ == "__main__":
    raise SystemExit(main())
