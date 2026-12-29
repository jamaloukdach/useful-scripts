#!/usr/bin/env python3
"""Find files with identical contents without changing or deleting anything."""

from __future__ import annotations

import argparse
import hashlib
import os
from collections import defaultdict
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Find exact duplicate files under a folder."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        type=Path,
        default=Path("."),
        help="folder to scan (default: current folder)",
    )
    parser.add_argument(
        "--min-size",
        type=int,
        default=1,
        metavar="BYTES",
        help="ignore files smaller than this many bytes (default: 1)",
    )
    return parser.parse_args()


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def format_size(size: int) -> str:
    value = float(size)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{size} B"
        value /= 1024
    return f"{size} B"


def main() -> int:
    args = parse_args()
    root = args.directory.expanduser()

    if args.min_size < 0:
        print("--min-size must be zero or greater.")
        return 2
    if not root.exists():
        print(f"Folder does not exist: {root}")
        return 2
    if not root.is_dir():
        print(f"Not a folder: {root}")
        return 2

    by_size: dict[int, list[Path]] = defaultdict(list)
    skipped = 0

    def walk_error(error: OSError) -> None:
        nonlocal skipped
        skipped += 1
        print(f"Warning: cannot scan {error.filename}: {error.strerror}")

    for current, directories, filenames in os.walk(root, onerror=walk_error):
        directories[:] = [
            name for name in directories
            if not (Path(current) / name).is_symlink()
        ]
        for name in filenames:
            path = Path(current) / name
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                size = path.stat().st_size
                if size >= args.min_size:
                    by_size[size].append(path)
            except OSError as error:
                skipped += 1
                print(f"Warning: cannot inspect {path}: {error}")

    by_hash: dict[str, list[Path]] = defaultdict(list)
    for paths in by_size.values():
        if len(paths) < 2:
            continue
        for path in paths:
            try:
                by_hash[file_hash(path)].append(path)
            except OSError as error:
                skipped += 1
                print(f"Warning: cannot read {path}: {error}")

    groups = [paths for paths in by_hash.values() if len(paths) > 1]
    groups.sort(key=lambda paths: str(paths[0]).casefold())

    if not groups:
        print("No duplicate files found.")
    else:
        reclaimable = 0
        print(f"Found {len(groups)} duplicate group(s):\n")
        for number, paths in enumerate(groups, start=1):
            try:
                size = paths[0].stat().st_size
            except OSError:
                size = 0
            reclaimable += size * (len(paths) - 1)
            print(f"{number}. {format_size(size)} each")
            for path in sorted(paths, key=lambda item: str(item).casefold()):
                print(f"   {path}")
            print()
        print(f"Potential space saved by keeping one copy: {format_size(reclaimable)}")

    if skipped:
        print(f"\nSkipped {skipped} item(s) that could not be read or scanned.")
    print("No files were changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
