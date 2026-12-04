"""Entrypoint for the make.fun news-image-20261204 entry.

Copies the pre-rendered entry.png (shipped in this repository) to the
output location the grader expects. Standard library only, no network,
no timestamps, fully deterministic: the bytes written are exactly the
bytes of entry.png.
"""

import os
import shutil
import sys
from pathlib import Path


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    if not source.is_file():
        print("entry.png missing next to main.py", file=sys.stderr)
        return 1
    shutil.copyfile(source, target)
    # sanity: the copy must be byte-identical to the shipped image
    if target.stat().st_size != source.stat().st_size:
        print("copy size mismatch", file=sys.stderr)
        return 1
    print(f"wrote {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
