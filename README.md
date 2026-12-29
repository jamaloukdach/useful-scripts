# Useful Scripts

Small command-line tools for everyday tasks. The scripts use only Python's standard library and leave scanned files unchanged.

## Find duplicate files

A folder can collect identical files under different names. `find_duplicates.py` groups files with exactly matching contents and estimates the space you could save by keeping one copy.

```bash
python find_duplicates.py ~/Downloads
python find_duplicates.py ~/Downloads --min-size 1048576
```

The optional `--min-size` value is in bytes. The default is 1 byte. Files are compared by size first and then SHA-256. Symbolic links are skipped.

## Find the largest files

When a drive is getting full, `largest_files.py` shows which files take up the most space.

```bash
python largest_files.py ~/Downloads
python largest_files.py ~/Downloads --top 10
```

The optional `--top` value controls how many results to show. The default is 20.

## Summarize a folder by file type

`folder_report.py` counts files and adds up their sizes by extension, which can help show what kinds of files dominate a folder.

```bash
python folder_report.py ~/Downloads
```

Files without an extension are included under `[no extension]`.

## Requirements

- Python 3.9 or newer
- No third-party packages

Each tool scans folders recursively, skips symbolic links, and reports items it cannot read. The tools only display information; they do not rename, move, or delete files.
