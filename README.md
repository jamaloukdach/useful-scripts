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

Save a baseline, then check later to see which files were added, changed, or removed.

```bash
python folder_changes.py save ~/Documents --snapshot ~/folder-baseline.json
python folder_changes.py check ~/Documents --snapshot ~/folder-baseline.json
```

The check command returns exit code 1 when it finds changes.

## Check names before moving to Windows

`portable_names.py` reports names that may not work on Windows, including reserved names, invalid characters, trailing spaces or dots, and long paths.

```bash
python portable_names.py ~/Projects
python portable_names.py ~/Projects --max-path 200
```

## Windows repetitive tasks

### Sort older Downloads

`windows_downloads_sorter.py` sorts files in Downloads into folders such as Images, Documents, Archives, Installers, and Other. By default it previews files at least one day old and does not move anything.

```powershell
py -3 windows_downloads_sorter.py "$env:USERPROFILE\Downloads"
py -3 windows_downloads_sorter.py "$env:USERPROFILE\Downloads" --older-than 1 --apply
```

Review the preview before using `--apply`. Name collisions get a numbered filename; existing files are not overwritten.

### Back up a folder incrementally

`windows_incremental_backup.py` copies new and changed files to a separate backup folder. It compares file contents, preserves the folder structure, and leaves backup-only files in place.

```powershell
py -3 windows_incremental_backup.py "$env:USERPROFILE\Documents" "D:\Backups\Documents"
py -3 windows_incremental_backup.py "$env:USERPROFILE\Documents" "D:\Backups\Documents" --apply
```

The first command previews the files. The second copies them. Changed files replace their previous copy in the backup folder; this is a current mirror, not a version history.

### Run a task automatically

Use Windows Task Scheduler to run a script daily or weekly:

1. Run the script once without `--apply` and review its preview.
2. In Task Scheduler, create a Basic Task with a Daily or Weekly trigger.
3. Choose **Start a program**. Set the program to `py` and add the script path, folder paths, and `--apply` to the arguments.

For example, the arguments for a daily Downloads sort could be:

```text
-3 "C:\tools\windows_downloads_sorter.py" "C:\Users\YourName\Downloads" --older-than 1 --apply
```

Replace the example paths with your actual script and folder paths. If Windows cannot find `py`, use the full path to your Python executable.

## Requirements and behavior

- Python 3.9 or newer
- No third-party packages
- Folder scans are recursive and skip symbolic links.
- The report tools do not change files. The Downloads sorter moves files only with `--apply`; the backup copies files only with `--apply`.
- `folder_changes.py save` writes the snapshot file you specify.
- Unreadable items are reported and skipped.
