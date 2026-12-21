# claude.ai chat Projects

Claude can't read a chat Project's knowledge files from Claude Code: no tool opens them. Two ways to get them across:

**A. Export, then bridge as a folder (recommended).**
1. Ask the user to open the Project on claude.ai and download each knowledge file (or copy the text of pasted ones into `.md` files), into one folder, for example `~/Downloads/<project-name>-export/`.
2. If their account offers a data export (Settings → Privacy → Export data), the export zip also holds Projects. Have them unzip it into its own new, empty folder.
3. Bridge that folder with `local-folders.md`, using `--name claude-project-<project-name>`.

**B. Move the knowledge into Drive.** Put the files in a Google Drive folder and bridge it with `google-drive.md`. Then add the same Drive files to the claude.ai Project as knowledge, so both stay in step.

**Bringing things INTO a claude.ai Project.** After a bridge, the user can upload `PROJECT_CONTEXT.md` (and any copies they want) as Project knowledge. Say which files are best for that: the index first, then the few documents that matter most.

In the Claude app (with the `project-bridge` skill uploaded) the files the user attaches to the chat are the source: read each one, and write the index as the reply or as a downloadable file.

Menu names can change between app versions. If the user can't find them, suggest searching Claude's help centre for "export" or "projects".
