# D366 completed initial comparison

**Eight sealed PROVISIONAL originals.** All independently obtained starts attained the required total, and all 24 repair arms ran. There were no resource-incomplete, invalidated, unvisited original or unvisited repair-arm scopes. A result with no zero is limited to its executed finite beam. Initial budget and unused reserves are reported separately. [Frozen inputs](FROZEN_ROSTER.json) [Raw archive index](ARCHIVE_INDEX.json) [Independent retained audit](AUDIT.json)

## Entry and repair decisions

| Original | Exact entry used | Entry (P,B,κ) | L outcome | C outcome | C-B outcome |
|---|---|---|---|---|---|
| M1 | D365 matched | (20,4,4) | Zero d2 | Zero d2 | Zero d3 |
| M2 | D365 matched special triad | (142,14,4) | Bounded, (3,0,2) d8 | Zero d4 | Zero d5 |
| M3 | D365 matched | (63,9,6) | Zero d3 | Zero d3 | Zero d4 |
| M4 | D365 two adjacent pairs | (40,8,8) | Bounded, (4,0,4) d8 | Bounded, (2,0,2) d8 | Zero d6 |
| U1 | First beam hit from independent starts | (3,0,2) | Zero d1 | Zero d1 | Zero d1 |
| U2 | First beam hit from independent starts | (18,0,5) | Bounded, (17,0,5), empty next beam | Zero d3 | Zero d3 |
| U3 | Bracket hit, swap 36 | (97,0,9) | Bounded, (75,0,5), empty next beam | Bounded, (3,0,4) d8 | Bounded, (3,0,4) d8 |
| U4 | First beam hit outside separated orientations | (7,0,3) | Bounded, (6,0,2), empty next beam | Zero d2 | Zero d2 |

Here d denotes the attained depth at a checked zero or the declared depth cutoff for a bounded no-zero outcome. A bounded tuple is the best recorded retained map in that lane and can occur before termination. The fixed numerical bridge cuts in M1–M4 are 6, 11, 11 and (20,6), respectively. Unmatched B=0 is by convention. Zero outcomes include the unchanged checker on the actual original. Full named maps and predecessor moves for all 16 zero occurrences are in the indexed raw streams, not inferred from final histograms.

| Unmatched original | Separated extrema | Degree gcd | First crossing or hit | Entry disposition |
|---|---:|---:|---|---|
| U1 | 28,44 | 1 | 35→37 skips K=36 at step 7 | Exact beam hit at depth 1 |
| U2 | 71,111 | 1 | 90→92 skips K=91 at step 16 | Exact beam hit at depth 1 |
| U3 | 150,270 | 1 | 209→210 at step 36 | Bracket hit, remaining suffix and beam unvisited |
| U4 | 18,24 | 2 | 20→22 skips K=21 at step 2 | Exact beam hit at depth 1 outside separated bank orientations |

U1 and U2 distinguish a missed deterministic path from a residue obstruction. U4 has the proved residue obstruction and a literal escape outside the separated orientations. U3 distinguishes successful independently selected balance from bounded repair success. On M4 both L and C reached bridge score zero with a remaining spectrum defect, and only C-B recorded a zero in this registered comparison. Sixteen actual zero occurrences span seven originals. No run selected a seed using the spectrum or a solved target. [Actual move evidence and implications](SYNTHESIS.md)

## Exact comparison boundaries

Three L lanes reached zero, six C lanes reached zero, and seven C-B lanes reached zero. Zero lanes deliberately leave remaining candidates unvisited under the issued stop. Bounded arms either reached the declared depth or had no new retained exact map at the next beam. Width, depth and early-hit omissions remain the issued unvisited portions of the larger graph. No failed entry in this roster, absence of an eligible first move, negative original result or exhaustive repair claim is inferred. M1–M4 had no entry search. U3's first bracket hit skipped the remaining bracket and entry beam. The independent auditor checked actual retained maps and contrasts, and structural receipt framing and scores-as-recorded. It did not replay scores of unretained candidates, reconstruct a scientific search independently, or validate an exhaustion claim. [Admission](ADMISSION.md) [Retained audit](AUDIT.json) [Accounts](ACCOUNT.md)
