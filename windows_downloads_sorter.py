#!/usr/bin/env python3
"""Sort older files in a Windows Downloads folder into category folders."""

from __future__ import annotations

import argparse
import shutil
import time
from pathlib import Path


CATEGORIES = {
    "Images": {".bmp", ".gif", ".heic", ".jpeg", ".jpg", ".png", ".tif", ".tiff", ".webp"},
    "Documents": {".csv", ".doc", ".docx", ".odt", ".pdf", ".ppt", ".pptx", ".rtf", ".txt", ".xls", ".xlsx"},
    "Archives": {".7z", ".bz2", ".gz", ".rar", ".tar", ".xz", ".zip"},
    "Audio": {".aac", ".flac", ".m4a", ".mp3", ".ogg", ".wav", ".wma"},
    "Video": {".avi", ".m4v", ".mkv", ".mov", ".mp4", ".mpeg", ".webm", ".wmv"},
    "Installers": {".appx", ".exe", ".msi", ".msix"},
    "Code": {".css", ".html", ".ipynb", ".js", ".json", ".md", ".py", ".sql", ".ts", ".xml", ".yaml", ".yml"},
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sort older files into folders by type. Preview only unless --apply is used."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        type=Path,
        default=Path.home() / "Downloads",
        help="folder to sort (default: the current user's Downloads folder)",
    )
    parser.add_argument(
        "--older-than",
        type=float,
        default=1,
        metavar="DAYS",
        help="only include files at least this many days old (default: 1)",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="move the listed files; without this option the script only previews",
    )
    return parser.parse_args()


def category_for(path: Path) -> str:
    suffix = path.suffix.casefold()
    for category, extensions in CATEGORIES.items():
        if suffix in extensions:
            return category
    return "Other"


def available_destination(folder: Path, filename: str) -> Path:
    target = folder / filename
    if not target.exists():
        return target

    source_name = Path(filename)
    counter = 1
    while True:
        candidate = folder / f"{source_name.stem} ({counter}){source_name.suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def main() -> int:
    args = parse_args()
    root = args.directory.expanduser()

    if args.older_than < 0:
        print("--older-than must be zero or greater.")
        return 2
    if not root.exists():
        print(f"Folder does not exist: {root}")
        return 2
    if not root.is_dir():
        print(f"Not a folder: {root}")
        return 2

    root = root.resolve()
    cutoff = time.time() - args.older_than * 24 * 60 * 60
    plan: list[tuple[Path, Path]] = []
    skipped = 0

    try:
        entries = list(root.iterdir())
    except OSError as error:
        print(f"Could not read {root}: {error}")
        return 2

    for source in entries:
        try:
            if source.is_symlink() or not source.is_file():
                continue
            if source.stat().st_mtime > cutoff:
                continue
            category = category_for(source)
            target_folder = root / category
            target = available_destination(target_folder, source.name)
            plan.append((source, target))
        except OSError as error:
            skipped += 1
            print(f"Warning: cannot inspect {source}: {error}")

    plan.sort(key=lambda item: (item[1].parent.name.casefold(), item[0].name.casefold()))

    if not plan:
        print("No eligible files found.")
    else:
        mode = "Moving" if args.apply else "Preview (no files moved)"
        print(f"{mode}: {len(plan)} file(s)\n")
        for source, target in plan:
            print(f"{source.name}  ->  {target.parent.name}/{target.name}")

    if args.apply:
        moved = 0
        for source, planned_target in plan:
            try:
                target = available_destination(planned_target.parent, source.name)
                target.parent.mkdir(exist_ok=True)
                shutil.move(str(source), str(target))
                moved += 1
            except OSError as error:
                skipped += 1
                print(f"Warning: could not move {source}: {error}")
        print(f"\nMoved {moved} file(s).")
    else:
        print("\nRun again with --apply to move these files.")

    if skipped:
        print(f"Skipped {skipped} item(s) because they could not be read or moved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
