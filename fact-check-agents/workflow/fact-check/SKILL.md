---
name: fact-check
description: Runs the Fact Check team (orchestrator → fact-check + blind fact-cross-check → reconcile) on any task that collects data or produces numbers, sources or a report. Use when the user says "fact check", "verify", "double check the numbers", "cross check", "make sure there are no errors", or before any research output is shared.
---

# Fact Check workflow

The main session acts as the orchestrator. Follow the full playbook in the `fact-check-orchestrator` agent file (`~/.claude/agents/fact-check-orchestrator.md`). Read it first.

```
 task ─▶ 1 collect ─▶ 2 claims ledger ─┬─▶ 3 fact-check ───────────┐
                                        │                          ├─▶ 5 reconcile ─▶ 6 release
                                        └─▶ 4 fact-cross-check ────┘     ▲      │
                                             (blind)                     └──────┘
                                                                 re-check fixes (max 3 rounds)
```

## Steps
1. **Collect**: do the task and log the source, value, date and calculation for every data point.
2. **Ledger**: list every checkable claim in `outputs/fact-check/claims-ledger.md`. Count the figures in the output against the rows in the ledger.
3. and 4. **Check in parallel**: in one message, launch `fact-check` (with the ledger, output and source notes) and `fact-cross-check` (with the claim text and output **only**, and no verdicts or sources).
5. **Reconcile**: a claim is VERIFIED only when both checkers agree. Fix WRONG or CONTRADICTED claims, investigate disagreements yourself, and re-send fixed claims to **both** checkers. Remove or label UNVERIFIABLE claims. Then spot-check the agreed claims yourself: every headline and decision-driving figure, plus a random 20% of the rest.
6. **Release**: give the corrected output with inline citations, a verification summary at the top (verified / corrected / removed / unverified / open / single-source), and the ledger and reconciliation files.

## Guardrails
- Nothing is released as fact on one check alone.
- No estimates, no citing from memory, and all maths in Bash.
- Every change to the user's content is shown (old → new, with source).
- Be honest in the summary: claims resting on a single source are listed as such.

## Single requests
- "check this report or deck" → skip step 1; start at step 2 with their draft.
- "just double check this one number" → steps 2–5 for that claim only, both checkers still run.
- "check my spreadsheet or export" → both checkers re-derive totals from the raw file (rows in vs out, duplicates, filters).
