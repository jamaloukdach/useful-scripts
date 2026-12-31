#!/usr/bin/env python3
"""Incrementally copy changed files from one folder to a separate backup folder."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import tempfile
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Preview or copy new and changed files into a backup folder."
    )
    parser.add_argument("source", type=Path, help="folder to back up")
    parser.add_argument("destination", type=Path, help="separate backup folder")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="copy new and changed files; without this option only preview",
    )
    return parser.parse_args()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def same_content(first: Path, second: Path) -> bool:
    try:
        if first.stat().st_size != second.stat().st_size:
            return False
        return sha256_file(first) == sha256_file(second)
    except OSError:
        return False


def copy_atomically(source: Path, destination: Path) -> None:
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{destination.name}.",
        suffix=".tmp",
        dir=destination.parent,
    )
    os.close(descriptor)
    temporary = Path(temporary_name)
    try:
        shutil.copy2(source, temporary)
        os.replace(temporary, destination)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def main() -> int:
    args = parse_args()
    source = args.source.expanduser()
    destination = args.destination.expanduser()

    if not source.exists() or not source.is_dir():
        print(f"Source folder does not exist or is not a folder: {source}")
        return 2

    source = source.resolve()
    destination = destination.resolve()
    if source == destination or source.is_relative_to(destination) or destination.is_relative_to(source):
        print("Source and backup folders must be separate and must not contain each other.")
        return 2
    if destination.exists() and not destination.is_dir():
        print(f"Backup destination is not a folder: {destination}")
        return 2

    plan: list[tuple[Path, Path, bool]] = []
    skipped = 0

    def walk_error(error: OSError) -> None:
        nonlocal skipped
        skipped += 1
        print(f"Warning: cannot scan {error.filename}: {error.strerror}")

    for current, directories, filenames in os.walk(source, onerror=walk_error):
        current_path = Path(current)
        directories[:] = [
            name for name in directories
            if not (current_path / name).is_symlink()
        ]
        for name in filenames:
            original = current_path / name
            try:
                if original.is_symlink() or not original.is_file():
                    continue
                relative = original.relative_to(source)
                target = destination / relative
                if target.is_symlink():
                    skipped += 1
                    print(f"Warning: backup target is a symbolic link, skipping {target}")
                    continue
                changed = not target.is_file() or not same_content(original, target)
                if changed:
                    plan.append((original, target, target.exists()))
            except OSError as error:
                skipped += 1
                print(f"Warning: cannot inspect {original}: {error}")

    plan.sort(key=lambda item: str(item[1]).casefold())
    if not plan:
        print("Backup is already up to date.")
    else:
        mode = "Copying" if args.apply else "Preview (no files copied)"
        print(f"{mode}: {len(plan)} new or changed file(s)\n")
        for _, target, replacing in plan:
            status = "update" if replacing else "new"
            print(f"{status:>6}  {target.relative_to(destination)}")

    if args.apply:
        copied = 0
        for original, target, _ in plan:
            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                copy_atomically(original, target)
                copied += 1
            except OSError as error:
                skipped += 1
                print(f"Warning: could not back up {original}: {error}")
        print(f"\nCopied {copied} file(s). Existing backup files that match were skipped.")
        print("Files that exist only in the backup folder were left in place.")
    else:
        print("\nRun again with --apply to copy these files.")

    if skipped:
        print(f"Skipped {skipped} item(s) because they could not be read or copied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
