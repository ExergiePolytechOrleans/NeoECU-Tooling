# Copyright (C) 2026 Hector van der Aa <hector@h3cx.dev>
# Copyright (C) 2026 Association Exergie <association.exergie@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

import subprocess
from rich.table import Table
from rich.console import Console
import shutil
import os

def which_check(tool: str) -> bool:
    return shutil.which(tool) is not None

def has_newlib() -> bool:
    try:
        result = subprocess.run(
            ["arm-none-eabi-gcc", "-print-file-name=libc.a"],
            capture_output=True,
            text=True
        )

        path = result.stdout.strip()

        # If gcc returns just "libc.a", it means NOT found
        return path != "libc.a"

    except FileNotFoundError:
        return False

def get_env(var: str) -> str | None:
    return os.environ.get(var)

def run():
    missing_str = "[red]MISSING[/red]"
    ok_str = "[green]OK[/green]"

    console = Console()
    print("Checking build tools")


    build_tools_table = Table()

    build_tools_table.add_column("Tool")
    build_tools_table.add_column("Status")

    tools = ["ninja", "cmake", "west", "STM32CubeMX", "JLinkExe"]
    for tool in tools:
        result = which_check(tool) 
        if result:
            build_tools_table.add_row(tool, ok_str)
        else:
            build_tools_table.add_row(tool, missing_str)

    zephyr_base = get_env("ZEPHYR_BASE")
    if zephyr_base is None:
        build_tools_table.add_row("Zephyr Base", missing_str)
    else:
        build_tools_table.add_row("Zephyr Base", ok_str)

    zephyr_sdk = get_env("ZEPHYR_SDK_INSTALL_DIR")
    if zephyr_sdk is None:
        build_tools_table.add_row("Zephyr SDK", missing_str)
    else:
        build_tools_table.add_row("Zephyr SDK", ok_str)

    console.print(build_tools_table)


    build_deps_table = Table()

    build_deps_table.add_column("Dependency")
    build_deps_table.add_column("Status")

    deps = [
        # Compiler
        "arm-none-eabi-gcc",

        # Binutils (core)
        "arm-none-eabi-ld",        # linker
        "arm-none-eabi-as",        # assembler
        "arm-none-eabi-ar",        # archive tool
        "arm-none-eabi-nm",        # symbol table
        "arm-none-eabi-objcopy",   # binary conversion
        "arm-none-eabi-objdump",   # disassembler
        "arm-none-eabi-strip",     # strip symbols
        "arm-none-eabi-size",      # size info
        "arm-none-eabi-strings",   # extract strings
        "arm-none-eabi-readelf",   # ELF inspection
    ]
    for dep in deps:
        result = which_check(dep) 
        if result:
            build_deps_table.add_row(dep, "[green]OK[/green]")
        else:
            build_deps_table.add_row(dep, "[red]MISSING[/red]")

    if has_newlib():
        build_deps_table.add_row("arm-none-eabi-newlib", "[green]OK[/green]")
    else:
        build_deps_table.add_row("arm-none-eabi-newlib", "[red]MISSING[/red]")

    console.print(build_deps_table)

