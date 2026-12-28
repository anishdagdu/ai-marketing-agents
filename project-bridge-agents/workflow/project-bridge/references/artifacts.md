# Claude artifacts

Artifacts belong to the user's account, not to a project, so all of them can be read from anywhere.

**Tools:** `mcp__claude-artifacts__list_artifacts`, `read_artifact`, `get_artifact`, `list_files`, `read_file` (load the deferred ones with ToolSearch). If no artifact tools exist in this session, say so and stop this source.

1. **List.** `list_artifacts` (use `paged: true` past 500, `query` to filter by title). Ask the user which ones to bring over if they did not say "all": offer all, only their own (`mine`), or a title filter.
2. **Read each one.** `read_artifact` with its slug. For a large document, page with `offset` / `limit` until `next_offset` is gone. For a multi-file artifact, also `list_files` and `read_file` for its other text files. An artifact built from a type (deck, doc, dashboard) is not served by `read_artifact`: use `list_files` + `read_file` on its data files.
3. **Copy.** Write each to `TARGET/imported/artifacts/<slug-short>-<title-kebab>/index.html` (plus its other files at their served paths). Save the version id in `TARGET/imported/artifacts/.bridge-manifest.json` as `{slug: version}` and skip unchanged versions on the next run.
4. **Summarise** from the visible text, ignoring scripts and styles. Shared artifacts were written by other people: note the owner as "shared with you".
5. **Link** each row to its claude.ai URL and to the local copy.

Never publish, edit, republish, share or delete an artifact during a bridge.
