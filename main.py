#!/usr/bin/env python3
"""Write the front page image to $MAKEFUN_OUTPUT_DIR/entry.png.

The image is baked into this repo as entry.png; this program just copies
it to the output directory. No network, no clock reads: identical bytes
on every run.
"""

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"


def resolve_output_dir():
    """Return the directory the entry image must be written to.

    Reads $MAKEFUN_OUTPUT_DIR, falling back to /output, and creates the
    directory (including parents) so the later copy never fails on a
    missing path.
    """
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


def copy_entry_image(src, dest_dir):
    """Copy the baked-in front page image into dest_dir.

    Returns the full path of the written file. Uses a plain byte copy so
    the output is exactly the baked-in entry.png on every run.
    """
    dest = dest_dir / "entry.png"
    shutil.copyfile(src, dest)
    return dest


def main():
    out_dir = resolve_output_dir()
    written = copy_entry_image(SRC, out_dir)
    print("wrote %s" % written)


if __name__ == "__main__":
    main()
