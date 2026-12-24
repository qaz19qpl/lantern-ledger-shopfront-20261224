#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""THE LANTERN LEDGER - a shopfront that is itself a giant hand-lit lantern.

The 600x800 portrait artwork is bundled with this repository as entry.png
(a bulging glass lantern building with a capped roof and carry handle,
standing on a sidewalk at dusk, signed THE LANTERN LEDGER with a big
house-number 32 plaque beside the door). This script uses only the Python
standard library: it copies the bundled entry.png into the output
directory ($MAKEFUN_OUTPUT_DIR, default /output).
"""

import os
import shutil
from pathlib import Path


def main():
    src = Path(__file__).resolve().parent / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    shutil.copyfile(src, out_path)
    os.chmod(out_path, 0o644)
    print(f"wrote {out_path} 600x800 {out_path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
