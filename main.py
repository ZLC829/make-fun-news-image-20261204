"""Entrypoint for the make.fun news-image-20261204 entry (v8).

The graded artefact is the pre-rendered entry.png shipped beside
this file. This script copies it, byte for byte, into the output
directory named by $MAKEFUN_OUTPUT_DIR (falling back to /output).
Standard library only, no network and no clock, so every run
produces exactly the same file.
"""

import os
import shutil
import sys
from pathlib import Path


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print("entry.png is missing next to main.py", file=sys.stderr)
        return 1
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(source, target)
    if target.stat().st_size != source.stat().st_size:
        print("copy size mismatch", file=sys.stderr)
        return 1
    print(f"wrote {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
