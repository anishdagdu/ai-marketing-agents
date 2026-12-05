# Fact Check Agents

Three agents that make sure every number, name, date and source in a piece of work is right, from data input to data output, before it is shared.

| Agent | Role |
|-------|------|
| `fact-check-orchestrator` | Runs the task, builds a ledger of every claim, sends it to both checkers, reconciles their results, and releases only verified output. |
| `fact-check` | First check. Opens every original source, matches each value exactly, recomputes every calculation, and checks the data pipeline (rows in vs out, duplicates, filters). |
| `fact-cross-check` | Second, **blind** check. Doesn't see the first check's verdicts or sources. Re-finds each figure independently, through a second source or by recomputing from raw data where possible, so mistakes in the first check get caught. |

```
 task ─▶ collect ─▶ claims ledger ─┬─▶ fact-check ──────────┐
                                    └─▶ fact-cross-check ────┴─▶ reconcile ─▶ release
                                         (blind)                 ▲     │
                                                                 └─────┘ fix + re-check both
```

## How it keeps errors out
- **Every claim is logged.** Compound sentences are split, and derived numbers get their formula written out. The number of figures in the output must match the ledger.
- **Two independent checks.** A claim is VERIFIED only when both checkers agree. Any disagreement is investigated and re-checked by both, for up to 3 rounds.
- **The orchestrator spot-checks the agreed claims too:** every headline and decision-driving figure, plus a random 20% of the rest.
- **No maths in heads.** All calculations are re-run in code.
- **No citing from memory.** Every source is opened in the session, and every verdict carries a quote or cell reference.
- **No silent gaps.** Unverifiable claims are removed or labelled `[unverified]`, and claims resting on a single source are listed.
- **Every change is shown** (old → new, with source).

> Two independent checks make errors very unlikely, but no process can make them impossible: if a source itself is wrong, both checkers can agree on it. That is why the summary lists single-source claims.

## Install
```bash
bash fact-check-agents/install.sh
```

## Use
In a new Claude Code session, type **`/fact-check`** followed by the task or the file to check, or just say **"fact check this"** or **"double check all the numbers"**. The `/fact-check` skill makes the main session act as the orchestrator and launch both checkers in parallel.

To run the orchestrator as the session's main agent:
```bash
claude --agent fact-check-orchestrator
```

Subagents can't launch other subagents, so run the orchestrator from the main session (with the skill or `--agent`), not as a subagent.

Outputs are saved to `outputs/fact-check/`: `claims-ledger.md`, `fact-check-report.md`, `cross-check-report.md` and `reconciliation.md`.
