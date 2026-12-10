# File Mover

A Windows desktop utility to move selected files and folders into one destination folder.

## Safety behavior
- Moves rather than copies.
- Never overwrites an existing destination item.
- If an item with the same name exists in the destination, the incoming item is skipped.
- Does not merge same-named folders.
- Shows a confirmation before moving.

## Build
GitHub Actions builds a Windows single-file GUI executable on every push to main, and can also be started manually from the Actions tab.

After a successful run, download the **File-Mover-Windows-EXE** artifact from the workflow run. It is a ZIP containing `File Mover.exe`.
