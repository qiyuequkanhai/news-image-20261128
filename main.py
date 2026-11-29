#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261128 entry.

Reads MAKEFUN_OUTPUT_DIR from the environment, creates it, and runs
tools/build_image.py to write $MAKEFUN_OUTPUT_DIR/entry.png.

Pure Python standard library only. No network, no randomness, no
timestamps. Writes ONLY to MAKEFUN_OUTPUT_DIR, never into this repo.
"""

import os
import subprocess
import sys


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("error: MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 2
    os.makedirs(out_dir, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    builder = os.path.join(here, "tools", "build_image.py")
    out_path = os.path.join(out_dir, "entry.png")
    result = subprocess.run(
        [sys.executable, builder, out_path], check=False
    )
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
