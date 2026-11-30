#!/usr/bin/env python3
"""
__main__.py
=====================================
The main-file of testbedimage
"""

import sys
import logging
from rich.logging import RichHandler
from .cli import cli

FORMAT = "%(message)s"
logging.basicConfig(
    level="CRITICAL", format=FORMAT, datefmt="[%X]", handlers=[RichHandler()]
)


def main():
    args = cli.parse_args()
    if args.subcommand is None:
        cli.print_help()
        sys.exit(1)
    # handlers may return an exit code or raise; SystemExit is not an Exception
    try:
        sys.exit(args.func(args))
    except Exception as e:
        logging.getLogger("rich").critical(e)
        sys.exit(1)


if __name__ == '__main__':
    main()
