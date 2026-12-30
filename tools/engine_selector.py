"""Local engine discovery and explainable primary-engine selection.

Detection is deliberately conservative: finding an executable is not proof that
its editor automation bridge, export templates, SDKs or license are ready.
"""
from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Any

ENGINE_ENV = {
    "unreal": ("UNREAL_ENGINE_ROOT", "UE_ROOT", "DSH_GAME_UNREAL_EDITOR"),
    "unity": ("UNITY_EDITOR", "UNITY_PATH"),
    "godot": ("GODOT4", "GODOT"),
}
EXECUTABLES = {
    "unreal": ("UnrealEditor.exe", "UnrealEditor"),
    "unity": ("Unity.exe", "Unity"),
    "godot": ("godot", "godot4", "Godot", "Godot_v4.0-stable_win64.exe"),
}


def _candidate_paths(engine: str) -> list[Path]:
    candidates: list[Path] = []
    for key in ENGINE_ENV[engine]:
        value = os.environ.get(key)
        if value:
            path = Path(value).expanduser()
            if path.is_file():
                candidates.append(path)
            elif engine == "unreal":
                candidates.extend(path / "Engine" / "Binaries" / sub / exe
                                  for sub in ("Win64", "Linux", "Mac")
                                  for exe in EXECUTABLES[engine])
            else:
                candidates.extend(path / exe for exe in EXECUTABLES[engine])
    for executable in EXECUTABLES[engine]:
        located = shutil.which(executable)
        if located:
            candidates.append(Path(located))
    roots: list[Path] = []
    if os.name == "nt":
        for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            if os.environ.get(key):
                roots.append(Path(os.environ[key]))
        if engine == "unreal":
            candidates.extend(Path("C:/Program Files/Epic Games") / version / "Engine/Binaries/Win64/UnrealEditor.exe"
                              for version in ("UE_5.6", "UE_5.5", "UE_5.4", "UE_5.3", "UE_5.2", "UE_5.1", "UE_5.0"))
        elif engine == "unity":
            candidates.extend(root / "Unity/Hub/Editor" / version / "Editor/Unity.exe"
                              for root in roots for version in ("6000.0.0f1", "2022.3.0f1", "2021.3.0f1"))
        else:
            candidates.extend(root / "Godot" / exe for root in roots for exe in EXECUTABLES[engine])
    else:
        if engine == "unreal":
            candidates.extend(Path(home) / "UnrealEngine/Engine/Binaries/Linux/UnrealEditor"
                              for home in (str(Path.home()), "/opt"))
        elif engine == "unity":
            candidates.extend((Path("/opt/unity/Editor/Unity"), Path.home() / "Unity/Hub/Editor/2022.3.0f1/Editor/Unity"))
        else:
            candidates.extend((Path("/usr/bin/godot"), Path("/usr/bin/godot4"),
                               Path("/Applications/Godot.app/Contents/MacOS/Godot")))
    return candidates


def detect_engine(engine: str) -> dict[str, Any]:
    found = None
    for candidate in _candidate_paths(engine):
        try:
            if candidate.is_file():
                found = str(candidate.resolve())
                break
        except OSError:
            continue
    version = None
    version_check = "not_run"
    if found:
        version_args = {
            "unreal": ["-version"],
            "unity": ["-version"],
            "godot": ["--version"],
        }[engine]
        try:
            completed = subprocess.run(
                [found, *version_args],
                capture_output=True,
                text=True,
                timeout=8,
                check=False,
            )
            output = (completed.stdout + "\\n" + completed.stderr).strip()
            version = output.splitlines()[0][:240] if output else None
            version_check = "reported" if completed.returncode == 0 and version else "unverified"
        except (OSError, subprocess.TimeoutExpired) as exc:
            version_check = type(exc).__name__
    return {
        "engine": engine,
        "installed": found is not None,
        "executable": found,
        "version": version,
        "version_check": version_check,
        "automation": "not_configured",
        "export_toolchains": "not_checked",
        "note": "Executable discovery/version probe only; SDKs, export modules and editor automation require separate validation.",
    }


def find_unreal() -> dict[str, Any]:
    """Backward-compatible explicit Unreal discovery helper."""
    return detect_engine("unreal")


def discover_engines() -> dict[str, Any]:
    return {
        "host_os": platform.system().lower(),
        "engines": {name: detect_engine(name) for name in ("unreal", "unity", "godot")},
        "asset_tools": {
            "blender": {
                "installed": shutil.which("blender") is not None or
                            (os.name == "nt" and shutil.which("blender.exe") is not None),
                "executable": shutil.which("blender") or shutil.which("blender.exe"),
                "role": "Blender is not a runtime engine; it is a shared 3D asset workstation independent of runtime engine selection",
            }
        },
    }


def recommend_engine(genre: str, platform_target: str, visual_fidelity: str = "balanced",
                     world_scale: str = "medium", installed: dict[str, bool] | None = None) -> dict[str, Any]:
    """Return a transparent heuristic recommendation, not an automatic installation."""
    scores = {"unreal": 0, "unity": 0, "godot": 0}
    reasons: dict[str, list[str]] = {key: [] for key in scores}

    def add(engine: str, points: int, reason: str) -> None:
        scores[engine] += points
        reasons[engine].append(reason)

    if genre in ("aaa", "fps", "tps", "survival"):
        add("unreal", 4, "Genre commonly benefits from advanced 3D gameplay and rendering.")
    if visual_fidelity == "high":
        add("unreal", 4, "High visual-fidelity target.")
    elif visual_fidelity == "light":
        add("godot", 2, "Lightweight visual target.")
    if world_scale == "large":
        add("unreal", 4, "Large-world streaming and content scale are important.")
    elif world_scale == "small":
        add("godot", 2, "Small project scope favors a lightweight toolchain.")
    if platform_target in ("android", "ios", "mobile"):
        add("unity", 5, "Mobile-first target and established mobile deployment workflow.")
        add("godot", 1, "Godot may fit a smaller mobile project; validate device/export requirements.")
    elif platform_target == "web":
        add("godot", 3, "Lightweight web-targeted project; verify web export constraints.")
        add("unity", 1, "Unity may fit depending on project size and current platform support.")
    else:
        add("unreal", 1, "Desktop target is compatible with the high-fidelity 3D workflow.")

    if genre in ("2d", "indie", "puzzle"):
        add("godot", 5, "2D/indie scope aligns with Godot's lightweight workflow.")
    if genre == "mobile":
        add("unity", 3, "Mobile genre profile.")

    ranked = sorted(scores, key=lambda item: (-scores[item], item))
    selected = ranked[0]
    available = installed or {}
    installed_selected = available.get(selected)
    fallback = None
    if installed_selected is False:
        fallback = next((name for name in ranked[1:] if available.get(name) is True), None)
    return {
        "recommended_engine": selected,
        "scores": scores,
        "reasons": reasons[selected],
        "alternatives": ranked[1:],
        "detected_installation": installed_selected,
        "available_fallback": fallback,
        "blender_role": "Blender is not a runtime engine; it is a shared asset workstation independent of runtime engine selection",
        "automation_status": "not_assessed",
        "warning": "Heuristic recommendation only. Confirm exact engine version, target SDK/export support, project plugins, hardware, licensing and a proof-of-capability build before committing.",
    }
