# Project Bridge Agents

One agent and one skill that read every document and artifact in one project and bring them into another, without changing the source.

```
 sources ─▶ confirm plan ─▶ inventory ─▶ copy new/changed ─▶ read + summarise ─▶ PROJECT_CONTEXT.md ─▶ report
 (folder · artifacts · Drive · claude.ai export)
```

| Source | How it's read |
|---|---|
| Local folders and repos | `scripts/bridge.py` scans and copies; PDFs and images are opened with the Read tool, Word/PowerPoint/Excel text is pulled out by the script |
| Claude artifacts | Artifacts connector: lists everything you own or that's shared with you, reads each one |
| Google Drive | Drive, Docs, Sheets and Slides connectors: Docs → `.md`, Sheets → `.csv` per tab, PDFs and Office files downloaded as-is |
| claude.ai chat Projects | No tool can open Project knowledge directly. Export the files (or put them in Drive) and bridge that folder |

## What you get in the target project
- **Full copies** under `imported/<source-name>/`, with the folder structure kept.
- **`PROJECT_CONTEXT.md`**: one row per item (what it is, key facts, modified date, link to the copy and the original), key facts across all sources, and a list of everything skipped or unreadable, with the reason.

## Safe by design
- **Read-only on sources.** Nothing in a source folder, artifact or Drive is edited, moved, shared or deleted.
- **Re-runs copy only changes.** A `.bridge-manifest.json` tracks fingerprints. Files you edited in the target are never overwritten; they're reported as conflicts. Files removed at the source are kept and marked.
- **Secrets are skipped** (`.env`, keys, tokens, credential files) and listed.
- **No silent gaps.** Every item found is in the report.
- **No paid tools**, and nothing is published or sent.

## Install in Claude Code
```bash
bash project-bridge-agents/install.sh
```
Open a **new** session after installing.

## Use
Type `/project-bridge` and say what goes where, for example:
- `/project-bridge bring everything from ~/Documents/carry1st-research into this repo`
- `/project-bridge import all my artifacts with "Carry1st" in the title into ~/Documents/ai-marketing-agents`
- `/project-bridge copy the Drive folder "Q1 Plans" into ./reports`

For large sources (40+ items), the skill splits the reading across several `project-bridge` agents in parallel.

## Use in the Claude app (chat and Projects)
1. In Claude, open **Settings → Capabilities**, click **Upload skill** and choose `upload-to-claude/project-bridge.zip`.
2. In a chat or Project, attach the files from the other project (or connect Drive) and type `/project-bridge`.
3. Upload the resulting `PROJECT_CONTEXT.md` to the target Project's knowledge.

Menu names can change between app versions. If you can't find them, search Claude's help centre for "skills".
