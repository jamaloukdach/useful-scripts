# Useful Scripts

Small command-line tools for everyday tasks.

## Find duplicate files

**Problem:** A folder can accumulate multiple copies of the same file under different names, making it hard to see what is taking up space.

`find_duplicates.py` scans a folder and groups files with identical contents. It reports how much space could be saved by keeping one copy of each group. It does not rename, move, or delete anything.

### Requirements

- Python 3.9 or newer
- No third-party packages

### Run it

Scan the current folder:

```bash
python find_duplicates.py
```

Scan a specific folder:

```bash
python find_duplicates.py ~/Downloads
```

Ignore files smaller than 1 MB:

```bash
python find_duplicates.py ~/Downloads --min-size 1048576
```

The script compares file sizes first, then checks matching candidates with SHA-256. Symbolic links are skipped. If a file cannot be read, the script prints a warning and continues.

Review the results before removing anything. The report is informational; the script never changes your files.
