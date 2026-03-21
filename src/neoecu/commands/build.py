# Copyright (C) 2026 Hector van der Aa <hector@h3cx.dev>
# Copyright (C) 2026 Association Exergie <association.exergie@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

import sys
import subprocess
from pathlib import Path

from rich.table import Table
from rich.console import Console

import neoecu.common


def run_cmd(cmd: list[str], cwd: Path) -> bool:
    result = subprocess.run(cmd, cwd=cwd)
    return result.returncode == 0


def init_m7(path: Path) -> bool:
    debug_ok = run_cmd(["cmake", "--preset", "Debug"], path)
    release_ok = run_cmd(["cmake", "--preset", "Release"], path)
    return debug_ok and release_ok


def build_m7(path: Path, mode: str, clean: bool) -> bool:
    cmd = ["cmake", "--build", "--preset", mode]

    if clean:
        cmd.append("--clean-first")

    return run_cmd(cmd, path)


def build_m4(path: Path, clean: bool) -> bool:
    cmd = ["west", "build", "-b", "arduino_giga_r1/stm32h747xx/m4"]

    if clean:
        cmd.insert(2, "-p")
        cmd.insert(3, "always")

    return run_cmd(cmd, path)


def run(root_path: Path, args):
    console = Console()

    print("Building NeoECU...")

    config = neoecu.common.load_config(root_path)

    m7_root = root_path / config["build"]["m7_dir"]
    m4_root = root_path / config["build"]["m4_dir"]

    # Validate mode
    if args.debug and args.release:
        print("Cannot build Debug and Release at once")
        sys.exit(1)

    mode = "Debug" if args.debug else "Release"

    # Ensure M7 initialized
    m7_build_dir = m7_root / "build"
    if not m7_build_dir.exists():
        if not init_m7(m7_root):
            print("Failed to init STM32 project")
            sys.exit(1)

    table = Table()
    table.add_column("Step")
    table.add_column("Status")

    ok_str = "[green]OK[/green]"
    fail_str = "[red]FAILED[/red]"

    results: list[bool] = []

    # M7 build
    m7_ok = build_m7(m7_root, mode, args.clean)
    table.add_row(f"M7 {mode}", ok_str if m7_ok else fail_str)
    results.append(m7_ok)

    # M4 build
    m4_ok = build_m4(m4_root, args.clean)
    table.add_row("M4 build", ok_str if m4_ok else fail_str)
    results.append(m4_ok)

    console.print(table)

    if all(results):
        print("Build success")
    else:
        print("Build failed")
        sys.exit(1)
