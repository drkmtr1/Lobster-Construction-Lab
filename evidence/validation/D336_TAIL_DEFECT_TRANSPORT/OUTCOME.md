# D336 Discovery outcome and interpretation

The single admitted tranche made 13 actual lane starts. Nine A paths and one independently searched B path reached graceful endpoints. Nine further B positives inherit their exact A paths with zero B work. Three started lanes are INCOMPLETE and ten lanes remain UNVISITED. There is no primary exhausted negative. Every reported path, sink and numerical disposition remains PROVISIONAL. [Exact raw archive](RAW_EVIDENCE.zip) · [Retained-path and component readback](READBACK.json).

| Actual original | Sweep A | Sweep B | Complement A | Complement B |
|---|---|---|---|---|
| U3 | Positive, 3 swaps | Inherited | Positive, 4 swaps | Inherited |
| U4 | Positive, 4 swaps | Inherited | Positive, 4 swaps | Inherited |
| U5 | INCOMPLETE, 20,000 retained | Positive, 3 swaps, signed | Positive, 5 swaps | Inherited |
| D321 Control C | Positive, 3 swaps | Inherited | Positive, 2 swaps | Inherited |
| Profile 5 | Positive, 3 swaps | Inherited | Positive, 4 swaps | Inherited |
| Profile 6 | INCOMPLETE, 20,000 retained | INCOMPLETE, phase generated cap | UNVISITED | UNVISITED |
| Profile 7 | UNVISITED | UNVISITED | UNVISITED | UNVISITED |
| Profile 8 | UNVISITED | UNVISITED | UNVISITED | UNVISITED |

The aggregate generated cap was reached at 640,000, consisting of 639,987 attempted transitions and 13 initial states. The tranche kept 87,762 exact named states and began 11,720 expansions. Of the attempted transitions, 268,613 are stored admissible arcs. On each retention cap the blocking pair was evaluated and charged but could not be added. The remaining generation allowance stopped Profile 6's B search before its next unattempted pair. [Raw cursors and all lane receipts](RAW_INDEX.json).

| Incomplete lane | Current state index | Next uncommitted pair | Pair already charged | Retained frontier end |
|---|---:|---:|---|---:|
| U5 sweep A | 2351 | 49 | yes | 20,000 |
| Profile 6 sweep A | 1952 | 51 | yes | 20,000 |
| Profile 6 sweep B | 1190 | 30 | no | 14,724 |

U5 sweep B starts at Φ=15 and reaches zero through Φ=13 and 8. The first swap is between actual names b:3 and l:0, and gives D₂=−1. The B witness therefore uses the signed lane's additional freedom. The independent literal reversal and original both pass the unchanged checker. The capped A search leaves the existence of a separate A path undecided. [U5 literal histograms and labels](READBACK.json).

Four reachable closed positive components were observed in completed portions of A. All are singleton components. U4 sweep had one at Φ=1, U5 sweep had one at Φ=1, and U5 complement had two at Φ=2. U4 sweep and U5 complement also have successful A paths. These observations discriminate robust descent at every reachable state from existence of some successful path from the seed. They do not imply a general obstacle for B, and are provisional primary classifications even where the retained buffers were audited. The signed B path supports selective use of signed thresholds alongside constructive A moves. An independently guaranteed path or broader exit theorem remains the required architecture ingredient. The observed success rate is scoped to this roster and early-stopped traversal.

The readback recomputed every recorded state's weights and discrepancy, checked 268,613 stored accepted arcs and their equal-energy partitions, and verified the ten direct original/reversal path endpoints across 35 actual swaps. It did not recreate unrecorded or rejected neighbors or continue any search. [Readback method](readback.py) · [Independent reviews](INDEPENDENT_REVIEW.md).
