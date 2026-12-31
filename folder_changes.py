#!/usr/bin/env python3
"""Save and compare a content snapshot of a folder."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Record a folder's files and report changes later."
    )
    commands = parser.add_subparsers(dest="command", required=True)

    for name, help_text in (
        ("save", "save a new baseline snapshot"),
        ("check", "compare a folder with a saved snapshot"),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("directory", type=Path, help="folder to scan")
        command.add_argument(
            "--snapshot",
            type=Path,
            required=True,
            help="JSON file to save or read the baseline",
        )

    return parser.parse_args()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def scan_folder(root: Path, snapshot_path: Path) -> tuple[dict[str, dict[str, Any]], int]:
    files: dict[str, dict[str, Any]] = {}
    skipped = 0
    snapshot_resolved = snapshot_path.resolve()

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
        for name in filenames:
            path = current_path / name
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                if path.resolve() == snapshot_resolved:
                    continue
                relative = path.relative_to(root).as_posix()
                files[relative] = {
                    "size": path.stat().st_size,
                    "sha256": sha256_file(path),
                }
            except OSError as error:
                skipped += 1
                print(f"Warning: cannot read {path}: {error}")

    return files, skipped


def load_snapshot(path: Path) -> dict[str, dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("snapshot must contain a JSON object")
    if data.get("version") != 1 or not isinstance(data.get("files"), dict):
        raise ValueError("unsupported or invalid snapshot format")
    return data["files"]


def save_snapshot(path: Path, root: Path, files: dict[str, dict[str, Any]]) -> None:
    data = {
        "version": 1,
        "root_name": root.name or str(root),
        "files": files,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(
        json.dumps(data, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def main() -> int:
    args = parse_args()
    root = args.directory.expanduser()
    snapshot = args.snapshot.expanduser()

    if not root.exists():
        print(f"Folder does not exist: {root}")
        return 2
    if not root.is_dir():
        print(f"Not a folder: {root}")
        return 2

    root = root.resolve()
    snapshot = snapshot.resolve()

    if args.command == "save":
        files, skipped = scan_folder(root, snapshot)
        try:
            save_snapshot(snapshot, root, files)
        except OSError as error:
            print(f"Could not write snapshot {snapshot}: {error}")
            return 2
        print(f"Saved baseline for {len(files)} file(s) to {snapshot}")
        if skipped:
            print(f"Skipped {skipped} item(s) that could not be scanned.")
        return 0

    if not snapshot.is_file():
        print(f"Snapshot does not exist: {snapshot}")
        return 2
    try:
        previous = load_snapshot(snapshot)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Could not read snapshot {snapshot}: {error}")
        return 2

    current, skipped = scan_folder(root, snapshot)
    added = sorted(current.keys() - previous.keys())
    removed = sorted(previous.keys() - current.keys())
    changed = sorted(
        name
        for name in current.keys() & previous.keys()
        if current[name] != previous[name]
    )

    if not added and not removed and not changed:
        print("No file changes found.")
    else:
        print("Folder changes since the snapshot:\n")
        for label, names in (("Added", added), ("Changed", changed), ("Removed", removed)):
            for name in names:
                print(f"{label}: {name}")
        print(
            f"\nSummary: {len(added)} added, {len(changed)} changed, "
            f"{len(removed)} removed."
        )

    if skipped:
        print(f"Skipped {skipped} item(s) that could not be scanned.")
    return 1 if added or removed or changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
