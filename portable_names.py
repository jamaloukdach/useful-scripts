#!/usr/bin/env python3
"""Report filenames that may cause trouble when moving files to Windows."""

from __future__ import annotations

import argparse
import os
import re
from pathlib import Path


WINDOWS_RESERVED = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{number}" for number in range(1, 10)),
    *(f"LPT{number}" for number in range(1, 10)),
}
INVALID_WINDOWS_CHARS = set('<>:"/\\|?*')


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Find file and folder names that may not work on Windows."
    )
    parser.add_argument("directory", type=Path, help="folder to inspect")
    parser.add_argument(
        "--max-path",
        type=int,
        default=240,
        metavar="CHARS",
        help="warn when a full path is longer than this (default: 240)",
    )
    return parser.parse_args()


def reasons_for(path: Path, root: Path, max_path: int) -> list[str]:
    reasons: list[str] = []
    relative = path.relative_to(root)

    for part in relative.parts:
        if any(character in INVALID_WINDOWS_CHARS for character in part):
            reasons.append(f"Windows-invalid character in {part!r}")
        if part.endswith((" ", ".")):
            reasons.append(f"name ends in a space or dot: {part!r}")
        stem = part.split(".", 1)[0].upper()
        if stem in WINDOWS_RESERVED:
            reasons.append(f"reserved Windows name: {part!r}")
        if any(ord(character) < 32 for character in part):
            reasons.append(f"control character in {part!r}")

    if len(str(path)) > max_path:
        reasons.append(f"full path is {len(str(path))} characters")
    return reasons


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Find names that may cause trouble when moving files to Windows."
    )
    parser.add_argument("directory", type=Path, help="folder to inspect")
    parser.add_argument(
        "--max-path",
        type=int,
        default=240,
        metavar="CHARS",
        help="warn when a full path is longer than this (default: 240)",
    )
    args = parser.parse_args()
    root = args.directory.expanduser()

    if args.max_path < 1:
        print("--max-path must be at least 1.")
        return 2
    if not root.exists():
        print(f"Folder does not exist: {root}")
        return 2
    if not root.is_dir():
        print(f"Not a folder: {root}")
        return 2

    root = root.resolve()
    flagged = 0
    skipped = 0

    def walk_error(error: OSError) -> None:
        nonlocal skipped
        skipped += 1
        print(f"Warning: cannot scan {error.filename}: {error.strerror}")

    for current, directories, filenames in os.walk(root, onerror=walk_error):
        current_path = Path(current)
        directories[:] = [
            name for name in directories
            if not (current_path / name).is_symlink()
        ]
        for name in [*directories, *filenames]:
            path = current_path / name
            try:
                reasons = reasons_for(path, root, args.max_path)
            except OSError as error:
                skipped += 1
                print(f"Warning: cannot inspect {path}: {error}")
                continue
            if reasons:
                flagged += 1
                print(f"{path.relative_to(root)}")
                for reason in reasons:
                    print(f"  - {reason}")

    if not flagged:
        print("No Windows filename issues found.")
    else:
        print(f"\nFlagged {flagged} path(s). Review them before moving the folder.")
    if skipped:
        print(f"Skipped {skipped} folder(s) that could not be scanned.")
    print("No files or folders were changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
