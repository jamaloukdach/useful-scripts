# Useful Scripts

Small command-line tools for everyday tasks. The scripts use only Python's standard library.

## Find duplicate files

A folder can collect identical files under different names. `find_duplicates.py` groups files with exactly matching contents and estimates the space you could save by keeping one copy.

```bash
python find_duplicates.py ~/Downloads
python find_duplicates.py ~/Downloads --min-size 1048576
```

The optional `--min-size` value is in bytes. The default is 1 byte. Files are compared by size first and then SHA-256.

## Find the largest files

When a drive is getting full, `largest_files.py` shows which files take up the most space.

```bash
python largest_files.py ~/Downloads
python largest_files.py ~/Downloads --top 10
```

The optional `--top` value controls how many results to show. The default is 20.

## Summarize a folder by file type

`folder_report.py` counts files and adds up their sizes by extension.

```bash
python folder_report.py ~/Downloads
```

Files without an extension are included under `[no extension]`.

## Track folder changes

Save a baseline, then check later to see which files were added, changed, or removed. This is handy before and after moving or reorganizing a folder.

```bash
python folder_changes.py save ~/Documents --snapshot ~/folder-baseline.json
python folder_changes.py check ~/Documents --snapshot ~/folder-baseline.json
```

The snapshot is a JSON file at the path you choose. The check command only reads the folder and snapshot. It returns exit code 1 when it finds changes.

## Check names before moving to Windows

`portable_names.py` reports names that may not work on Windows, including reserved names, invalid characters, trailing spaces or dots, and long paths.

```bash
python portable_names.py ~/Projects
python portable_names.py ~/Projects --max-path 200
```

The default path length warning is 240 characters. This tool reports issues and does not rename anything.

## Requirements and behavior

- Python 3.9 or newer
- No third-party packages
- Folder scans are recursive and skip symbolic links.
- The folder inspection tools do not rename, move, or delete files. `folder_changes.py save` writes only the snapshot file you specify.
- Unreadable items are reported and skipped.
