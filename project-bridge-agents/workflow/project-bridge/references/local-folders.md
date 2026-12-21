# Local folders and repos

Use for any folder on this machine: another repo, a Documents folder, an unzipped export.

1. **Check the paths.** Resolve both to absolute paths and confirm they exist. The target must not be inside the source. If the user names a project by name only, look in `~/Documents`, `~/Projects`, `~/code` and `~/Desktop`, and ask if more than one matches.
2. **Scan.** `python3 <skill>/scripts/bridge.py scan SOURCE --out <scratch>/inventory-<name>.json`
   - Skips `.git`, `node_modules`, virtualenvs, build folders, other `imported/` folders, and secret files (listed under `skipped`).
   - `kind` tells you how to read each item: `text` and `office` come with a preview; `read-with-Read-tool` (PDF, images, notebooks) must be opened with the Read tool; `binary` and `archive` are copied but listed as "not read".
3. **Dry run, then copy.** `python3 <skill>/scripts/bridge.py copy SOURCE TARGET --name <name> --dry-run`, show the counts, then run without `--dry-run`.
   - Conflicts (target copy edited since the last run) are never overwritten. Ask the user what to do with each one.
   - `removed_at_source` items stay in the target. Mark them in the index.
4. **Read.** The preview is only the first 1,500 characters. For anything longer that matters (specs, plans, reports, READMEs, agent and skill files), read the whole file before summarising. Code files: summarise what the file does, not line by line.
5. **Link.** In the index, link to the copy (`imported/<name>/<path>`) and give the original absolute path.
