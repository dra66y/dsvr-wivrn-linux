#!/usr/bin/env python3
"""Install and validate the DSVR/WiVRn Steam compatibility wrapper."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

APPID = "17470"
ROOT = Path(__file__).resolve().parents[1]
TOOL_TEMPLATE = ROOT / "tools" / "compatibility-tool"


def expand(value: str) -> Path:
    return Path(os.path.expandvars(os.path.expanduser(value))).resolve()


def load_config(path: str) -> dict:
    with open(expand(path), encoding="utf-8") as handle:
        data = json.load(handle)
    data.setdefault("compatibility_tool_name", "DSVR-WiVRn")
    data.setdefault("compatibility_tool_display_name", "DSVR WiVRn")
    return data


def steam_tool_dir(cfg: dict) -> Path:
    steam_root = cfg.get("steam_root", cfg["steam_library"])
    return expand(steam_root) / "compatibilitytools.d" / cfg["compatibility_tool_name"]


def locate_game(cfg: dict) -> Path | None:
    explicit = cfg.get("dead_space_install", "").strip()
    if explicit:
        candidate = expand(explicit) / "Dead Space.exe"
        return candidate.parent if candidate.is_file() else None

    steam = expand(cfg["steam_library"])
    candidates = []
    for exe in steam.parent.glob("**/steamapps/common/Dead Space/Dead Space.exe"):
        candidates.append(exe.parent)
    for exe in steam.glob("steamapps/common/Dead Space/Dead Space.exe"):
        candidates.append(exe.parent)
    return candidates[0] if candidates else None


def check(cfg: dict) -> tuple[bool, dict]:
    errors: list[str] = []
    values: dict = {}
    steam = expand(cfg["steam_library"])
    steam_root = expand(cfg.get("steam_root", cfg["steam_library"]))
    if not (steam_root / "steamapps").is_dir():
        errors.append(f"Steam root does not contain steamapps: {steam_root}")
    if not (steam / "steamapps").is_dir():
        errors.append(f"Steam library does not contain steamapps: {steam}")
    else:
        values["steam"] = steam
    values["steam_root"] = steam_root

    game = locate_game(cfg)
    if not game:
        errors.append("Could not find Dead Space.exe; set dead_space_install explicitly")
    else:
        values["game"] = game
        required = ["Dead Space.exe", "dsvr_core.dll", "openxr_loader.dll"]
        for name in required:
            if not (game / name).is_file():
                errors.append(f"Missing DSVR file: {game / name}")

    wivrn = expand(cfg.get("wivrn_root", "")) if cfg.get("wivrn_root") else None
    manifest = wivrn / "share/openxr/1/openxr_wivrn.json" if wivrn else None
    if not wivrn or not wivrn.is_dir():
        errors.append("wivrn_root is missing or is not a directory")
    elif not manifest.is_file():
        errors.append(f"WiVRn manifest not found: {manifest}")
    else:
        values["wivrn"] = wivrn

    proton = expand(cfg.get("base_proton", "")) if cfg.get("base_proton") else None
    if not proton or not proton.is_file() or not os.access(proton, os.X_OK):
        errors.append("base_proton must point to an executable Proton launcher")
    else:
        values["proton"] = proton
        proton_root = proton.parent
        if not (proton_root / "files").is_dir():
            errors.append(f"Proton directory is missing files/: {proton_root}")
        if not (proton_root / "files/lib/wine/x86_64-unix").is_dir():
            errors.append("Proton is missing its x86_64 Wine libraries")
        if not ((proton_root / "files/lib/wine/i386-unix").is_dir() or
                (proton_root / "files/lib/wine/i386-windows").is_dir()):
            errors.append("Proton is missing its 32-bit Wine libraries")
        marker = b"DSVR_BYPASS_KEYED_MUTEX"
        wine_dirs = [proton_root / "files/lib/wine/x86_64-unix",
                     proton_root / "files/lib/wine/i386-unix"]
        present = [any(marker in file.read_bytes() for file in directory.glob("win32u.so"))
                   if directory.is_dir() else False for directory in wine_dirs]
        if not all(present):
            errors.append("Proton does not appear to contain the DSVR keyed-mutex patch in both Wine architectures")

    print("DSVR WiVRn preflight")
    print(f"  repository: {ROOT}")
    for key, value in values.items():
        print(f"  {key}: {value}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return False, values
    print("Preflight passed")
    return True, values


def install(cfg: dict) -> int:
    ok, values = check(cfg)
    if not ok:
        return 2

    tool = steam_tool_dir(cfg)
    tool.mkdir(parents=True, exist_ok=True)
    for source in TOOL_TEMPLATE.iterdir():
        if source.name in {"proton", "dsvr-wivrn-launch"}:
            shutil.copy2(source, tool / source.name)
        elif source.is_file():
            shutil.copy2(source, tool / source.name)
    shutil.copy2(ROOT / "tools/dsvr-wivrn-launch", tool / "dsvr-wivrn-launch")

    wivrn = values["wivrn"]
    proton = values["proton"]
    (tool / "dsvr-wivrn.env").write_text(
        f"DSVR_BASE_PROTON={proton.as_posix()!r}\n"
        f"WIVRN_ROOT={wivrn.as_posix()!r}\n",
        encoding="utf-8",
    )
    (tool / "openvrpaths.vrpath").write_text(json.dumps({
        "version": 1,
        "runtime": [str(wivrn / "xrizer")],
    }, indent=2) + "\n", encoding="utf-8")
    (tool / "proton").chmod(0o755)
    (tool / "dsvr-wivrn-launch").chmod(0o755)

    output = ROOT / "linux-fixes"
    output.mkdir(exist_ok=True)
    runtime = wivrn / "share/openxr/1/openxr_wivrn.json"
    options = (
        f"XR_RUNTIME_JSON={runtime} "
        f"PRESSURE_VESSEL_IMPORT_OPENXR_1_RUNTIMES=1 "
        f"PRESSURE_VESSEL_FILESYSTEMS_RW={wivrn} %command%\n"
    )
    (output / "steam-launch-options.txt").write_text(options, encoding="utf-8")
    (output / "installed-tool.txt").write_text(f"{tool}\n", encoding="utf-8")
    print(f"Installed compatibility tool: {tool}")
    print(f"Generated launch options: {output / 'steam-launch-options.txt'}")
    return 0


def rollback(cfg: dict) -> int:
    tool = steam_tool_dir(cfg)
    if tool.exists():
        shutil.rmtree(tool)
        print(f"Removed {tool}")
    else:
        print(f"Compatibility tool not present: {tool}")
    print("The game installation and global OpenXR configuration were not changed.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "install", "rollback"])
    parser.add_argument("config", nargs="?", default="setup.json")
    args = parser.parse_args()
    cfg = load_config(args.config)
    if args.command == "check":
        return 0 if check(cfg)[0] else 2
    if args.command == "install":
        return install(cfg)
    return rollback(cfg)


if __name__ == "__main__":
    raise SystemExit(main())
