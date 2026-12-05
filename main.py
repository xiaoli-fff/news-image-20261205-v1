"""News front page entry runner.

Copies the pre-rendered front-page image (entry.png, stored next to this
script) into the output directory chosen through the MAKEFUN_OUTPUT_DIR
environment variable, falling back to /output. Nothing is drawn or fetched
here; the image is a fixed asset produced during the build. The copy is
deterministic: the same input bytes always produce the same output bytes.
"""

import hashlib
import os
import shutil
import sys

DEFAULT_OUTPUT_DIR = "/output"
ASSET_NAME = "entry.png"


def _resolve_output_dir():
    """Return the directory the image should be copied into."""
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if raw is None or raw == "":
        return DEFAULT_OUTPUT_DIR
    return raw


def _source_path():
    """Return the path of entry.png beside this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, ASSET_NAME)


def _destination_path(output_dir):
    return os.path.join(output_dir, ASSET_NAME)


def _ensure_parent_dir(path):
    """Create the parent directory of path (including parents) if needed."""
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def _copy_asset(source, destination):
    """Copy the image bytes, creating the target directory if needed."""
    _ensure_parent_dir(destination)
    shutil.copyfile(source, destination)
    return destination


def _digest(path):
    """Return the SHA-256 hex digest of a file's bytes."""
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def _report(written):
    """Print where the image landed and its digest."""
    print(f"wrote {written}")
    print(f"sha256 {_digest(written)}")


def main():
    output_dir = _resolve_output_dir()
    source = _source_path()
    destination = _destination_path(output_dir)

    if not os.path.isfile(source):
        print(f"missing asset: {source}", file=sys.stderr)
        return 1

    written = _copy_asset(source, destination)
    _report(written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
