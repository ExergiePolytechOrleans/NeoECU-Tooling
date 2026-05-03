# Copyright (C) 2026 Hector van der Aa <hector@h3cx.dev>
# Copyright (C) 2026 Association Exergie <association.exergie@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

import shutil
import sys
from pathlib import Path

from rich.table import Table
from rich.console import Console

import neoecu.common


def safe_remove_dir(path: Path, root: Path, protected: list[Path]) -> bool:
    """
    Safely remove a directory with strict protections:
    - Must be inside project root
    - Must not match protected paths
    - Must contain "build" in its path
    """

    try:
        resolved = path.resolve()
        root_resolved = root.resolve()

        # Ensure inside project root
        if not resolved.is_relative_to(root_resolved):
            raise ValueError("outside project root")

        # Ensure not protected
        for p in protected:
            if resolved == p.resolve():
                raise ValueError("protected path")

        # Ensure this is actually a build directory
        if "build" not in resolved.parts:
            raise ValueError("not a build directory")

        # Remove if exists
        if resolved.exists():
            shutil.rmtree(resolved)
            return True

        return True  # treat non-existent as success

    except Exception:
        return False


def run(root_path: Path):
    console = Console()

    config = neoecu.common.load_config(root_path)
    cores = neoecu.common.configured_cores(config)

    # Build directories
    build_dirs = []

    protected = [root_path]

    if "CM7" in cores:
        m7_root = neoecu.common.core_root(root_path, config, "CM7")
        protected.append(m7_root)
        build_dirs.extend([
            ("M7 root build", m7_root / "build"),
            ("M7 CM7 build", m7_root / "CM7" / "build"),
            ("M7 CM4 build", m7_root / "CM4" / "build"),
        ])

    if "CM4" in cores:
        m4_root = neoecu.common.core_root(root_path, config, "CM4")
        protected.append(m4_root)
        build_dirs.append(("M4 root build", m4_root / "build"))

    table = Table()
    table.add_column("Directory")
    table.add_column("Status")

    ok_str = "[green]OK[/green]"
    fail_str = "[red]FAILED[/red]"

    results: list[bool] = []

    for name, path in build_dirs:
        result = safe_remove_dir(path, root_path, protected)
        table.add_row(name, ok_str if result else fail_str)
        results.append(result)

    console.print(table)

    if all(results):
        print("Clean success")
    else:
        print("Clean completed with errors")
        sys.exit(1)
