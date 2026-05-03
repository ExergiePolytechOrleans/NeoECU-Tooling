# Copyright (C) 2026 Hector van der Aa <hector@h3cx.dev>
# Copyright (C) 2026 Association Exergie <association.exergie@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

import argparse
import sys
import neoecu.common

def main():
    parser = argparse.ArgumentParser(prog="neoecu")

    subparsers = parser.add_subparsers(dest="command")

    build_parser = subparsers.add_parser("build")
    flash_parser = subparsers.add_parser("flash")
    subparsers.add_parser("envcheck")
    subparsers.add_parser("init")
    subparsers.add_parser("clean")

    build_parser.add_argument("--debug", action="store_true")
    build_parser.add_argument("--release", action="store_true")
    build_parser.add_argument("--clean", action="store_true")
    build_parser.add_argument("--CM7", action="store_true", help="Build only the CM7 core")
    build_parser.add_argument("--CM4", action="store_true", help="Build only the CM4 core")
    flash_parser.add_argument("--CM7", action="store_true", help="Flash only the CM7 core")
    flash_parser.add_argument("--CM4", action="store_true", help="Flash only the CM4 core")

    args = parser.parse_args()

    project_root = neoecu.common.find_project_root()

    if project_root is None:
        print("neoecu could not find a neoecu.toml file, perhaps you are not running the command from inside the project path")
        sys.exit(1)

    config = neoecu.common.load_config(project_root)

    pair = neoecu.common.check_pair(config)
    if not pair:
        print("neoecu supports ST for CM7 and Zephyr for CM4. Configure at least one supported core in neoecu.toml")
        sys.exit(1)

    if args.command == "build":
        from .commands.build import run
        run(project_root, args)
    elif args.command == "flash":
        from .commands.flash import run 
        run(project_root, args)
    elif args.command == "envcheck":
        from .commands.envcheck import run 
        run()
    elif args.command == "init":
        from .commands.init import run 
        run(project_root)
    elif args.command == "clean":
        from .commands.clean import run 
        run(project_root)
    else:
        parser.print_help()
