# D234 — One bounded finite-band discriminator proposal

**Proposal only.** No solver, fixture generator, runtime qualification or execution was prepared or run. A separately approved preparation and explicit Owner execution authority are required.

## Single registered question

Does the min-one multiset of unordered pairs
`{{1,1},{1,1},{3,3},{3,5}}`
have a returning S2 placement in the exact D234 reflected finite-band architecture? This is a fixed n=9, 18-residual-row question with F_old=11, F_final=29 and m=51. The two nonunit pairs can appear at any distinct numerical offsets. The unequal pair has two orientations, while the homogeneous nonunit pair has one. Thus there are 4·3·2=24 distinct ordered numerical placements. Identical unit pairs define identical demand vectors. No dominance, moment or reservoir admission filter removes any placement.

For each of the 24 placements independently fix the actual original before any allocation: h=10, ℓ=2, j=15, the h=6 unit source and canonical side and role map in [CONTROLS](CONTROLS.md#frozen-graph-definitions). Read the ordered low/high demands into that exact indexed profile and use its literal spine and terminal edges and two prescribed folded attachments. For example the placement lows (1,1,3,3), highs (1,1,5,3) uses `[[1],[1,1],[1,3,3,1,5,3,1,1,1,1,1,1,1,1,1],[1]]`. The independent graph rule freezes every allowed placement, including when its numerical offsets give different quotas at the actual rims.

This instance isolates an exact distance/availability conflict for the new disjoint fixed-width exchanges in the D233 sparse supplier. That local negative is proved in the manuscript. An adjacent control with one quota larger by two is supplied by those same exchanges. The ordinary reservoir width conditions, equal-within-pair supply, unit partners and common even augmentation do not supply this min-one case. A positive would show simultaneous heterogeneous supply with a missing local exchange, while a rigorous negative would refute universal S2 supply on the min-one arm. Any capped or partial result preserves the exact unresolved scope. No D233 residual placement is part of this proposal.

## Fixed matched mathematical controls

- **Adjacent admitted positive.** Replace {3,5} by {3,7}. Fix lows (1,1,3,3), highs (1,1,7,3), and m=53 in the same h=10 original geometry. At n=10 use the D233 sparse A=5,B=9 seed with identity doubles 4,5 and crossing doubles 0,7. The proof's two fixed exchanges supply L4,H4. This exact mathematical control differs by two in one quota and requires no discovery search.
- **Small new positive.** The n=7 frozen {3,5} pair with six unit quotas in the complete hand table tests both simultaneous claims on different tags at coordinate 4.
- **Anchor adverse.** The one-quota-three exact S2 input at n=5 is rejected before matching because the required weight 1 is unavailable. Local guards must also reject a second claim to the same future tagged address and an expired previous unmatched output. Those test exact invariants independently of any target-level classification. The previously incomplete D233 key remains a retained scope control only.

## Primary and independent decisions

For each placement compute exact input and output presence masks and scan 14 columns (15 layers including the initial state). At layer c retain the exact frontier masks plus the accumulated ten-host count vector. Keep one complete predecessor and row list per reachable lifted state. Merging states with the same layer, masks and full vector preserves every legal suffix under the proved transition definition. Enumerate the zero, one or two actual input choices in fixed tag order, recording every attempted candidate transition. Discard a state only for an exact frontier failure, an integer host count above its declared quota, or a proven duplicate lifted state. Counts are nondecreasing and the output inventories of future layers and their due claims are determined by that state and the frozen word. Accept only an empty terminal frontier with the exact demand vector. Recover each row via the retained predecessor trace.

The independent auditor derives vacancies by direct actual carried-row and anchor complements in F_final=29, independently builds possible outputs by absolute subtraction of the independently fixed terminal label and center label, and verifies all names, edge sets, the literal two-edge exterior exchange, both inherited replacements, both anchors and the full original/fold/reversal label and weight spectra. A claimed exhaustive primary negative must be corroborated by an independent bounded exact cover on these actual endpoint resources with exact host demands; its branching chooses an uncovered input or weight and considers all rows that can use it. That second method uses no result from the frontier feasibility decision. Preserve both observations before classifying. Stop and retain contradictions or failed witness audit. One audited positive suffices to establish feasibility of this multiset. A mathematical negative requires completed corroboration at all 24 distinct placements. Capped attempts, missing evidence and unresolved contradiction are separate statuses.

## Proposed ceilings for later review

| Resource | Proposed hard ceiling |
|---|---:|
| Registry | One aggregate, 24 placements, one CPU-only worker |
| Geometry | 14 columns, 15 layers, 18 residual rows, ten host counters, at most 52 named vertices |
| Primary states | 100,000 distinct retained lifted states per placement; 2,000,000 cumulative admissions |
| Primary candidate transitions | 500,000 per placement; 8,000,000 cumulative |
| Independent exact-cover nodes and row generation | 100,000 nodes per placement, 1,000,000 cumulative; 4,320 row attempts cumulative |
| Live state/trace memory | 64 MiB, including current and predecessor layers; independent recursion max 19 frames including root |
| CPU and foreground | 180 measured aggregate CPU seconds, 240 foreground wall seconds |
| Evidence | 64 immutable records; 64 KiB per record; 4 MiB cumulative including in-flight record |

Candidate attempts are charged even when immediately rejected. State caps charge all distinct lifted states retained across layers in a placement, including metadata and trace. A sound implementation may use packed arrays or guarded storage to meet the memory cap. Audit row generation charges at most 24·18·10=4,320 numerical host/input attempts. An exact independent branch chooses one row per level, giving its 19-frame limit. The 64-record ceiling permits two observations per placement plus session, controls and summary, and the cumulative byte guard applies independently. The ceilings are sized for an 18-row fixed-width discriminator and leave room for both independent checking and bounded failure evidence. They promise neither full enumeration nor exclusion. No new solver, dependency or operational campaign is authorized by this proposal.

Before any future execution freeze the registry, exact original edges, controls, implementation/source hashes, process qualification and output/evidence identities, and obtain an independent implementation review. Require explicit Owner authorization after Director acceptance. A bounded stop remains unresolved. No D233 replay, checker invocation, runtime installation, budget escalation or successor is proposed.
