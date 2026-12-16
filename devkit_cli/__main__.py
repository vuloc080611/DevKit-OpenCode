"""Allow `python -m devkit_cli` execution."""

from devkit_cli.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
