#!/usr/bin/env python3
"""List the largest files under a folder without changing anything."""

from __future__ import annotations

import argparse
import os
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Show the largest files inside a folder."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        type=Path,
        default=Path("."),
        help="folder to scan (default: current folder)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=20,
        metavar="N",
        help="number of files to show (default: 20)",
    )
    return parser.parse_args()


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

    if args.top < 1:
        print("--top must be at least 1.")
        return 2
    if not root.exists():
        print(f"Folder does not exist: {root}")
        return 2
    if not root.is_dir():
        print(f"Not a folder: {root}")
        return 2

    largest: list[tuple[int, Path]] = []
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
                largest.append((path.stat().st_size, path))
            except OSError as error:
                skipped += 1
                print(f"Warning: cannot inspect {path}: {error}")

    largest.sort(key=lambda item: (-item[0], str(item[1]).casefold()))
    results = largest[: args.top]

    if not results:
        print("No files found.")
    else:
        width = max(len(format_size(size)) for size, _ in results)
        print(f"Largest {len(results)} file(s) under {root}:\n")
        for size, path in results:
            print(f"{format_size(size):>{width}}  {path}")

    if skipped:
        print(f"\nSkipped {skipped} item(s) that could not be scanned.")
    print("No files were changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
