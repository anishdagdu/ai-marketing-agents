# Google Drive, Docs, Sheets and Slides

**Tools:** the Drive connector (`search_files`, `get_file_metadata`, `read_file_content`, `download_file_content`) and, for richer reads, the Docs, Sheets and Slides connectors (`read_doc`, `get_spreadsheet` / `get_values`, `read_presentation`). Load the deferred ones with ToolSearch. If no Drive tools exist, say so and stop this source.

1. **Find the folder.** From a folder link, take the id after `/folders/`. From a name, `search_files` for folders with that name and ask if several match. Then list everything in it with `search_files` using `'<folderId>' in parents and trashed = false`, and go into subfolders the same way.
2. **Read each file.**
   - Google Docs: `read_file_content` (or `read_doc`), save as `.md`.
   - Google Sheets: `get_spreadsheet` for tab names, `get_values` per tab, save each tab as `<name>-<tab>.csv`.
   - Google Slides: `read_presentation`, save the slide text as `.md`.
   - PDFs, Office files, images: `download_file_content` and save the file as-is, then read it like a local file.
3. **Copy** to `TARGET/imported/drive-<folder-name>/` keeping the folder structure. Record `{fileId: modifiedTime}` in `.bridge-manifest.json` and skip unchanged files next time.
4. **Link** each row to its Drive `webViewLink` and to the local copy.

Read-only: never update, move, share, copy within Drive or trash a file during a bridge, and never request access to files the user can't open. List them as "no access".
