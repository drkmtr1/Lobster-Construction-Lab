# Lobster Construction Lab

**A research workspace for proving ordinary gracefulness of every finite lobster, or rigorously identifying a nongraceful original.** The historical v0.1.0 starter was prepared November 20, 2026 (Hawaiʻi); retained upstream snapshots are pinned in `UPSTREAM_NOTICE.md`. Current authority is in [STATE](STATE.md).

For a tree with `m` edges, assign the numbers `0..m` once each to its vertices. Every actual edge then receives the absolute difference of its endpoint labels. The tree is graceful when those differences are exactly `1..m`, each once. A lobster is a tree with a path within distance two of every vertex.

Our input is the tree's structure, not just its size. A universal answer could be an algorithm or a collection of proved construction rules; it need not be one short equation. Constructive rules, nonconstructive existence arguments and exact reductions are all admissible; each route must discharge its actual premises.

## Start here

On Will's Windows 11 computer, extract this folder to:

```text
C:\Users\Will\Projects\Lobster_Construction_Lab
```

For an existing checkout, start with [AGENTS.md](AGENTS.md), [STATE.md](STATE.md) and the [compact context protocol](docs/CONTEXT_PROTOCOL.md). [START_HERE.md](START_HERE.md) separates optional first-time setup and the H010 demonstration from active task authority.

The [master theorem roadmap](research/MASTER_THEOREM_ROADMAP.md) connects accepted results and open obligations to the universal goal. The [research selection worksheet](docs/RESEARCH_SELECTION.md) explains how a completed result changes the next decision. Both are source-linked navigation; `STATE.md` retains the sole live action.

For newly authorized work see the [Director baseline](docs/LCL_DIRECTOR_POLICY_BASELINE.md), [execution protocol](docs/RESEARCH_EXECUTION.md) and [live STATE](STATE.md). The [Project mirror](chatgpt_project/PROJECT_INSTRUCTIONS.md) records the Director role. Older packets retain their issued terms.

The standard-library core uses 64-bit CPython 3.12 or 3.13. The original release validation used Linux/Python 3.12. Later Windows execution evidence has its own recorded scopes.

## Daily research workflow

Read the verified live sources, select one bounded theorem question or finite campaign, execute its admitted stages, independently review the actual result, and publish one source-linked handoff. [Operations](docs/OPERATIONS.md#administrative-workflow) provides the administrative commands. [Context](docs/CONTEXT_PROTOCOL.md) preserves the Director's mandatory source gate. The repository carries the shared state; generated metadata cannot decide strategy, acceptance or authorization.

## What works now

| Component | Mathematical role | External dependency |
|---|---|---|
| `lcl/model.py` | Exact named profiles/graphs, tree/lobster validation, target identities | None |
| `lcl/constructors.py` | Caterpillar, L007, L010/H010; padded composition and zero-padding balanced two-section supplier | None |
| `lcl/allocation.py` | Constructive R226 two-host completion for an independently fixed core | None |
| `lcl/search.py` | Bounded exact DFS with explicit restrictions and no hidden root/alpha assumption | None |
| `lcl/dp.py` | Exact frontier counts retaining label mask, difference mask and frontier values | None |
| `lcl/verify.py` | Separately implemented original-target certificate and partial-state checker | None |
| `lcl/oracle.py` | Direct permutation enumeration for small independent comparisons | None |
| `lcl/states.py` | Shifted interval/physical-port boundary and explicitly exploratory B2 extraction | None |
| `lcl/records.py`, `experiments.py` | Immutable attempts, source snapshots and bounded case-level resume | None |
| `lcl/engines.py` | Optional SMT existence check, topology diagnostics, exact symbolic identities | Z3 / NetworkX / SymPy only when selected |

The padded baseline is a newly written implementation and reviewed corollary of retained L010 formulas. A second, independently derived formula now removes the direct-leaf padding for the balanced family: equal positive terminal counts at the two branched sections, with arbitrary positive path length. Its proof is `research/B2_BALANCED_SUPPLIER.md`. Neither result is a universal lobster construction or a historical novelty claim. All construction domains and returned states appear in `docs/CONSTRUCTION_IMPLEMENTATION.md`.

## Historical starter comparison

The initial two-section balanced and unequal-seed work supplies comparison baselines. The [former next-task document](research/NEXT_TASK.md) preserves a superseded proposal and its corrected disposition. The live research objective and single action are in [STATE.md](STATE.md).

The four-pair diagnostic in `configs/b2_pilot.json` is intentionally small. Its two first cases use the same tree and different return intervals, exposing the distinction between a failed boundary prescription and a nongraceful tree. A solver-produced prefix stays finite exploratory evidence until an independent construction and quantified proof exist.

## Where each kind of information lives

| Need | Authoritative file |
|---|---|
| Current objective and one next action | `STATE.md` |
| Session intake, source retrieval and transitions | `docs/CONTEXT_PROTOCOL.md` |
| Universal dependencies, exact coverage and closure criteria (navigation) | [Master theorem roadmap](research/MASTER_THEOREM_ROADMAP.md) |
| Successor comparison and complete task-packet worksheet (navigation) | [Research selection](docs/RESEARCH_SELECTION.md) |
| Historical B2 research plan and milestones | `docs/RESEARCH_PLAN.md` |
| Definitions, profiles, interfaces, counting convention | `docs/MATHEMATICS.md` |
| Accepted retained/project findings | `research/FINDINGS.md` |
| Failed hypotheses and adverse controls | `research/FAILED_HYPOTHESES.md` |
| Open and discharged proof duties | `research/PROOF_OBLIGATIONS.md` |
| Method choices, costs and primary sources | `docs/METHOD_SELECTION.md`, `docs/SOURCES.md` |
| Current literature overlap and inspection limits | `docs/LITERATURE_UPDATE.md` |
| Commands, limits, cancellation and recovery | `docs/OPERATIONS.md` |
| Dependencies, compatibility, troubleshooting | `START_HERE.md`, `docs/DEPENDENCIES_RESEARCH.md` |
| Agent work and algorithm-change rules | `AGENTS.md`, `research/DECISIONS.md` |
| Source copies and pinned provenance | `references/`, `UPSTREAM_NOTICE.md` |
| Executed validation and limitations | `evidence/validation/VALIDATION_REPORT.md` |
| Historical ChatGPT Project snapshot and handoff guidance | `chatgpt_project/SETUP.md` |

Run `python -m lcl --help` for the command list. The software does not schedule itself or run an indefinite campaign. GitHub synchronization and cross-agent handoff follow [repository continuity](docs/REPOSITORY_CONTINUITY.md).
