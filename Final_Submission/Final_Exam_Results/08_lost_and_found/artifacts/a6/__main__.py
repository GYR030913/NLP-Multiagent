"""Entry point: python3 -m lostfound [--db PATH] <subcommand> | (no args => menu)."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
