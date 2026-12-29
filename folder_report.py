#!/usr/bin/env python3
"""Summarize file counts and total sizes by extension."""

from __future__ import annotations

import argparse
import os
from collections import defaultdict
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Count files and total size by file extension."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        type=Path,
        default=Path("."),
        help="folder to scan (default: current folder)",
    )
    return parser.parse_args()


def extension_label(path: Path) -> str:
    suffix = path.suffix.casefold()
    return suffix if suffix else "[no extension]"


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

    if not root.exists():
        print(f"Folder does not exist: {root}")
        return 2
    if not root.is_dir():
        print(f"Not a folder: {root}")
        return 2

    totals: dict[str, list[int]] = defaultdict(lambda: [0, 0])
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
                totals[extension_label(path)][0] += 1
                totals[extension_label(path)][1] += path.stat().st_size
            except OSError as error:
                skipped += 1
                print(f"Warning: cannot inspect {path}: {error}")

    if not totals:
        print("No files found.")
    else:
        print(f"File summary under {root}:\n")
        print(f"{'Extension':<20} {'Files':>8} {'Total size':>14}")
        print("-" * 44)
        rows = sorted(totals.items(), key=lambda item: (-item[1][1], item[0]))
        for extension, (count, size) in rows:
            print(f"{extension:<20} {count:>8} {format_size(size):>14}")

    if skipped:
        print(f"\nSkipped {skipped} item(s) that could not be scanned.")
    print("No files were changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
