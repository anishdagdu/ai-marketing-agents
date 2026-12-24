# Fact Check Agents

Four agents that **triple check** every number, name, date and source in a piece of work, from data input to data output, before it is shared. Three checkers work in parallel, and an orchestrator compares all three.

| Agent | Role |
|-------|------|
| `fact-check-orchestrator` | Runs the task, builds a ledger of every claim, sends it to all three checkers at once, reconciles their results, and releases only verified output. |
| `fact-check` | **Traces it.** Opens every cited source, matches each value exactly, recomputes every calculation, and checks the data pipeline (rows in vs out, duplicates, filters). |
| `fact-cross-check` | **Finds it again.** Blind. Re-finds each figure independently, through a second source or by recomputing from raw data. |
| `fact-triple-check` | **Tries to prove it wrong.** Blind. Hunts for counter-evidence, wrong definitions, broken maths, data lost between input and output, figures that contradict each other, and sources that all copy one original. |

```
                               ┌─▶ fact-check ────────┐
 task ─▶ collect ─▶ ledger ────┼─▶ fact-cross-check ──┼─▶ reconcile ─▶ spot-check ─▶ release
                               └─▶ fact-triple-check ─┘       │
                                        ▲                     │
                                        └─ fix, re-check all 3 (max 3 rounds)
```

## How it keeps errors out
- **Every claim is logged.** Compound sentences are split, and derived numbers get their formula written out. The number of figures in the output must match the ledger.
- **Three different checks, not the same check three times.** Each one looks for a different kind of mistake.
- **3 of 3 or it isn't verified.** There is no majority vote: if one checker disagrees, the orchestrator opens all the evidence, fixes the claim and sends it back to all three, for up to 3 rounds.
- **The orchestrator spot-checks the agreed claims too:** every headline and decision-driving figure, plus a random 20% of the rest.
- **No maths in heads.** All calculations are re-run in code.
- **No citing from memory.** Every source is opened in the session, and every verdict carries a quote, cell reference or calculation.
- **No silent gaps.** Unverifiable claims are removed or labelled `[unverified]`, and claims resting on a single source are listed.
- **Every change is shown** (old → new, with source).

> Three independent checks make errors very unlikely, but no process can make them impossible: if a source itself is wrong, all three checkers can agree on it. That is why the summary lists single-source claims.

## Use in the Claude app
Skills installed for Claude Code don't show up in the Claude app. Upload the skill once:
1. In Claude, open **Customize → Skills**.
2. Click **+ → Create skill → Upload a skill** and choose `upload-to-claude/fact-check.zip`.
3. Start a new chat, type `/fact-check` or say "fact check this", and attach the report or data. It works in Projects too.

In the app there are no subagents, so the skill runs the three checks as Pass A, B and C in the same chat, one after the other. B and C start again from the claims and find their own sources, but they aren't fully blind. For full independence, use Claude Code. Keep web search on so every source can be opened.

## Install in Claude Code
```bash
bash fact-check-agents/install.sh
```
Skills and agents load when a session starts, so open a **new** session after installing.

## Use in Claude Code
In a new Claude Code session, type **`/fact-check`** followed by the task or the file to check, or just say **"fact check this"**, **"triple check this"** or **"double check all the numbers"**. The `/fact-check` skill makes the main session act as the orchestrator and launch all three checkers in parallel.

To run the orchestrator as the session's main agent:
```bash
claude --agent fact-check-orchestrator
```

Subagents can't launch other subagents, so run the orchestrator from the main session (with the skill or `--agent`), not as a subagent.

Outputs are saved to `outputs/fact-check/`: `claims-ledger.md`, `claims-only.md`, `fact-check-report.md`, `cross-check-report.md`, `triple-check-report.md` and `reconciliation.md`.
