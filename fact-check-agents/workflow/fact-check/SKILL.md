---
name: fact-check
description: Runs the Fact Check team as a triple check (orchestrator → three parallel checkers → reconcile → spot-check) on any task that collects data or produces numbers, sources or a report. Use when the user types /fact-check, says "fact check", "triple check", "verify", "double check the numbers", "cross check", "make sure there are no errors", or before any research output is shared.
---

# Fact Check workflow (triple check)

You act as the orchestrator. The playbooks are bundled with this skill. Read `references/orchestrator.md` before starting; it has the full pipeline and the reconcile rules.

| Check | Question it answers | Playbook |
|-------|---------------------|----------|
| 1. `fact-check` | Does the cited source really say this? | `references/fact-check.md` |
| 2. `fact-cross-check` (blind) | Do I reach the same answer on my own? | `references/cross-check.md` |
| 3. `fact-triple-check` (blind) | Can I prove this wrong? | `references/triple-check.md` |

```
                               ┌─▶ fact-check ────────┐
 task ─▶ collect ─▶ ledger ────┼─▶ fact-cross-check ──┼─▶ reconcile ─▶ spot-check ─▶ release
                               └─▶ fact-triple-check ─┘       │
                                        ▲                     │
                                        └─ fix, re-check all 3 (max 3 rounds)
```

## Steps
1. **Collect**: do the task and log the source, value, date and calculation for every data point.
2. **Ledger**: list every checkable claim in a claims ledger (`outputs/fact-check/claims-ledger.md` when you can write files, or a table otherwise). Count the figures in the output against the rows in the ledger. Save a second copy without sources (`claims-only.md`) for the blind checkers.
3. **Three checks.** How you run them depends on where you are:
   - **Subagents are available** (Claude Code, with the agents installed): launch all three **in one message** so they run in parallel. Send `fact-check` the full ledger, output and source notes. Send `fact-cross-check` and `fact-triple-check` only `claims-only.md`, the output without citations, and the location of any raw input files. If one of the three agent types isn't available (for example it was installed after this session started), launch a general-purpose agent and tell it to follow that checker's playbook. Never drop to two checks.
   - **No subagents** (the Claude app, a Project, or a chat): run three passes yourself, one after the other, as separate labelled sections: **Pass A** (fact check), **Pass B** (cross-check) and **Pass C** (triple check), each following its own playbook. Start B and C again from the claim text only, and search afresh without reusing earlier sources or numbers. Tell the user in the summary that the passes ran one after the other in one conversation, so B and C are independent by method but not fully blind. For full independence, use Claude Code.
4. **Reconcile**: a claim is VERIFIED only at **3 of 3**. There is no majority vote: at 2 of 3, open all the evidence, find out why they differ, fix or confirm the claim, and re-check it with **all three**. After 3 rounds, report it as an open item. Remove or label claims that can't be verified.
5. **Spot-check** the agreed claims yourself: every headline and decision-driving figure, plus a random 20% of the rest (at least 5).
6. **Release**: give the corrected output with inline citations, a verification summary at the top (verified 3 of 3 / corrected / removed / unverified / open / single-source), and the ledger and reconciliation tables.

## Guardrails
- Nothing is released as fact on one or two checks.
- No estimates and no citing from memory. Open every source in this session.
- Do all maths in code (Bash, Python or the analysis tool), never in your head. If no code tool is available, write out every step of each calculation so it can be checked.
- Every change to the user's content is shown (old → new, with source).
- Be honest in the summary: claims resting on a single source are listed as such, including when several articles repeat one original.
- If web search or file access is off, say which claims you couldn't verify because of it. Don't mark them verified.

## Single requests
- "check this report or deck" → skip step 1; start at step 2 with their draft.
- "just double check this one number" → steps 2 to 5 for that claim only, and all three checks still run.
- "check my spreadsheet or export" → all three checks re-derive totals from the raw file (rows in vs out, duplicates, filters).
