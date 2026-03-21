# Copyright (C) 2026 Hector van der Aa <hector@h3cx.dev>
# Copyright (C) 2026 Association Exergie <association.exergie@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

import argparse

def main():
    parser = argparse.ArgumentParser(prog="neoecu")

    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("build")
    subparsers.add_parser("flash")

    args = parser.parse_args()

    if args.command == "build":
        from .commands.build import run
        run()
    elif args.command == "flash":
        from .commands.flash import run 
        run()
    else:
        parser.print_help()
