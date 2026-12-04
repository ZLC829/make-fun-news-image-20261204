"""Entrypoint for the make.fun news-image-20261204 entry (v5).

Copies the pre-rendered entry.png shipped next to this file to the
output directory the grader reads ($MAKEFUN_OUTPUT_DIR, default
/output). Standard library only, no network, no clock: the output
bytes are exactly the shipped image bytes, so every run produces a
byte-identical file.
"""

import os
import shutil
import sys
from pathlib import Path


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        print("entry.png not found beside main.py", file=sys.stderr)
        return 1
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(source, target)
    if target.stat().st_size != source.stat().st_size:
        print("copied file size does not match the source", file=sys.stderr)
        return 1
    print(f"wrote {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
