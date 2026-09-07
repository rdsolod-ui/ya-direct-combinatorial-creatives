#!/usr/bin/env python3
"""Build a tagged source ZIP and SHA-256 file for a GitHub release."""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

PACKAGE_NAME = "ya-direct-combinatorial-creatives"


def run(*args: str, cwd: Path) -> str:
    result = subprocess.run(args, cwd=cwd, check=True, text=True, capture_output=True)
    return result.stdout.strip()


def main(argv: list[str]) -> int:
    if len(argv) != 2 or not re.fullmatch(r"v\d+\.\d+\.\d+", argv[1]):
        print("usage: package_release.py vX.Y.Z", file=sys.stderr)
        return 2
    tag = argv[1]
    root = Path(__file__).resolve().parents[1]
    run("git", "rev-parse", "--verify", f"refs/tags/{tag}", cwd=root)
    if run("git", "status", "--porcelain", cwd=root):
        print("working tree must be clean before packaging", file=sys.stderr)
        return 1

    dist = root / "dist"
    dist.mkdir(exist_ok=True)
    archive = dist / f"{PACKAGE_NAME}-{tag}.zip"
    prefix = f"{PACKAGE_NAME}-{tag}/"
    subprocess.run(
        ["git", "archive", "--format=zip", f"--prefix={prefix}", "-o", str(archive), tag],
        cwd=root,
        check=True,
    )
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    checksum = archive.with_suffix(archive.suffix + ".sha256")
    checksum.write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
    print(archive)
    print(checksum)
    print(digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
