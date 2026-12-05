#!/usr/bin/env python3
"""One Egg Sunrise - make.fun entry runner.

Copies the pre-rendered entry.png (committed beside this file) into the
grader output directory. Pure standard library, deterministic.
"""
import os
import shutil
from pathlib import Path


def main():
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        raise SystemExit(f"missing entry image: {source}")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    # Create the output directory if needed; never remove it (the grader
    # mounts /output, and removing a mount point fails).
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(source, target)
    if target.stat().st_size != source.stat().st_size:
        raise SystemExit("copy verification failed: size mismatch")


if __name__ == "__main__":
    main()
