#!/usr/bin/env python3
"""Hand over the rendered 3 December 2026 front page.

The grader's Python ships no Pillow, so this program does not
draw anything: it copies the finished entry.png that sits next
to it into the output directory. Standard library only.
"""
import hashlib
import os
import shutil

IMAGE_NAME = "entry.png"
MAX_BYTES = 1024 * 1024


def output_dir():
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, IMAGE_NAME)
    target_dir = output_dir()
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, IMAGE_NAME)
    shutil.copyfile(source, target)
    written = os.path.getsize(target)
    if written > MAX_BYTES:
        raise SystemExit("entry.png is over the 1 MiB cap: %d bytes" % written)
    with open(source, "rb") as fh:
        source_hash = hashlib.sha256(fh.read()).hexdigest()
    with open(target, "rb") as fh:
        target_hash = hashlib.sha256(fh.read()).hexdigest()
    if source_hash != target_hash:
        raise SystemExit("copy mismatch: output differs from entry.png")
    print("wrote %s (%d bytes, sha256 %s)" % (target, written, target_hash))


if __name__ == "__main__":
    main()
