---
name: fact-check
description: Runs the Fact Check team (orchestrator → fact-check + blind fact-cross-check → reconcile → spot-check) on any task that collects data or produces numbers, sources or a report. Use when the user types /fact-check, says "fact check", "verify", "double check the numbers", "cross check", "make sure there are no errors", or before any research output is shared.
---

# Fact Check workflow

You act as the orchestrator. The three playbooks are bundled with this skill. Read them before starting:
- `references/orchestrator.md`: the full pipeline, reconcile rules and spot-check
- `references/fact-check.md`: the first check
- `references/cross-check.md`: the second, blind check

```
 task ─▶ 1 collect ─▶ 2 claims ledger ─┬─▶ 3 fact-check ───────────┐
                                        │                          ├─▶ 5 reconcile + spot-check ─▶ 6 release
                                        └─▶ 4 fact-cross-check ────┘     ▲      │
                                             (blind)                     └──────┘
                                                                 re-check fixes (max 3 rounds)
```

## Steps
1. **Collect**: do the task and log the source, value, date and calculation for every data point.
2. **Ledger**: list every checkable claim in a claims ledger (`outputs/fact-check/claims-ledger.md` when you can write files, or a table otherwise). Count the figures in the output against the rows in the ledger.
3. and 4. **Two checks.** How you run them depends on where you are:
   - **Subagents are available** (Claude Code, with the `fact-check` and `fact-cross-check` agents installed): in one message, launch `fact-check` (with the ledger, output and source notes) and `fact-cross-check` (with the claim text and output **only**, and no verdicts or sources).
   - **No subagents** (the Claude app, a Project, or a chat): run the two passes yourself, one after the other, as separate labelled sections.
     - **Pass A, fact check:** follow `references/fact-check.md` exactly.
     - **Pass B, cross-check:** follow `references/cross-check.md`. Start again from the claim text only, re-search each figure, and don't reuse Pass A's sources or numbers. Use a second source or recompute from raw data wherever possible.
     - Tell the user in the summary that both passes ran in one conversation, so Pass B is independent by method but not fully blind. For full independence, use Claude Code.
5. **Reconcile**: a claim is VERIFIED only when both checks agree. Fix WRONG or CONTRADICTED claims, investigate disagreements yourself, and re-check fixed claims with **both** checks. Remove or label UNVERIFIABLE claims. Then spot-check the agreed claims yourself: every headline and decision-driving figure, plus a random 20% of the rest.
6. **Release**: give the corrected output with inline citations, a verification summary at the top (verified / corrected / removed / unverified / open / single-source), and the ledger and reconciliation tables.

## Guardrails
- Nothing is released as fact on one check alone.
- No estimates and no citing from memory. Open every source in this session.
- Do all maths in code (Bash, Python or the analysis tool), never in your head. If no code tool is available, write out every step of each calculation so it can be checked.
- Every change to the user's content is shown (old → new, with source).
- Be honest in the summary: claims resting on a single source are listed as such.
- If web search or file access is off, say which claims you couldn't verify because of it. Don't mark them verified.

## Single requests
- "check this report or deck" → skip step 1; start at step 2 with their draft.
- "just double check this one number" → steps 2–5 for that claim only, and both checks still run.
- "check my spreadsheet or export" → both checks re-derive totals from the raw file (rows in vs out, duplicates, filters).
