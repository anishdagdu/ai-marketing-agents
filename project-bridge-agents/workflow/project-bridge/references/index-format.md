# PROJECT_CONTEXT.md format

One file in the target root. Agents and people in the target project read it first to know what the other projects contain.

```markdown
# Project context: imported knowledge

Last bridged: 2026-12-07 14:20 UTC · Sources: 3 · Items: 128 · Unreadable: 2 · Skipped: 4

## How to use this file
Each row says what a document is and where it lives. Open the copy under `imported/` for the full text. Originals were not changed.

## Sources
| Source | Type | Location | Items | Last bridged |
|---|---|---|---|---|
| shopify-agents | Local folder | /Users/.../shopify-agents | 41 | 2026-12-07 |
| Artifacts | Claude artifacts | claude.ai | 12 | 2026-12-07 |

## Key facts across sources
- 5–10 bullets: the decisions, numbers, owners and open questions that matter most, each ending with the item it comes from, like (shopify-agents/README.md).

## shopify-agents  (local folder)
| Item | Kind | Modified | Summary | Copy | Original |
|---|---|---|---|---|---|
| README.md | Markdown | 2026-11-30 | What the pack does ... | [copy](imported/shopify-agents/README.md) | /Users/.../README.md |

## Not copied or not read
| Source | Item | Reason |
|---|---|---|
| shopify-agents | .env | Secret file, skipped |
| Artifacts | Q3 deck | Built from a type, data files could not be read |

## Removed at source
Items that were in an earlier bridge but are gone from the source now. Copies kept.
```

Rules: one row per item, newest bridge date at the top, relative links for copies, absolute paths or URLs for originals. Never put secret values, tokens or personal data in summaries.
