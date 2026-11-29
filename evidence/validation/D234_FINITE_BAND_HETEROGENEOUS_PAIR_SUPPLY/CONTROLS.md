# D234 — Exact named and retained mathematical controls

## Frozen graph definitions

For each numerical packet control use the retained h=6, F=11 S2 unit source and final h=10, ℓ=2, j=15. Place pairs 1 and 9 on the left and pairs 2 through 8 on the right. Use this fixed role order at the actual branch indices.

| Physical section | Numerical roles in branch order |
|---|---|
| 0 | L1 |
| 1 | H1,L9 |
| 2 | L2,L3,L4,H2,H3,H4,L5,L6,L7,L8,L12,H5,H6,H7,H8 |
| 3 | L10 |

The original has named spine edges s:i to s:i+1 for i=0,1,2, branch edges s:i to b:i:k and terminal edges b:i:k to l:i:k:r for exactly the original quota many terminal indices starting at 0. The fold changes only the exterior center edges, to s:1--b:0:0 and s:2--b:3:0. Section reversal replaces i by 3−i of every vertex, keeps every branch and terminal index, and transports both actual edge sets. The profile for ordered low/high quotas (a1,a2,A,a4) and (b1,b2,B,b4) is `[[a1],[b1,1],[a2,A,a4,b2,B,b4,1,1,1,1,1,1,1,1,1],[1]]`. The numerical placement specifies the original before labels are chosen.

- Small heterogeneous control has lows (3,1,1,1), highs (5,1,1,1), n=7 and m=47.
- The six-column bridge control has lows (1,3,5,1), highs (3,3,9,3), n=14 and m=61.
- The reduced-padding example uses a separate physical family h=14, ℓ=2, j=23 with unit flanks and left interiors. The right branch indices 0..14 have quota three, 15..17 have independently odd quotas at least five, and 18..22 have quota one. For the strict earlier-test comparison at least one nonbinary value is below 17. Pair b:2:15–17 in their order with b:2:18–20, and use b:2:21 and b:2:22 for the whole unit padding pair. The remainder retains the fifteen actual quota-three centers, all left names and both flanks. Those pairs use the proved three-nonbinary supplier and then D229's compatible cap, as in the manuscript.

## Small heterogeneous packet

Start from the n=7 vacancy sets. The following reflected rows implement a reassignment of the local D233 H1-dominant geometry, with L1=3 and H1=5.

| Tag and host | Input and output coordinates |
|---|---|
| LL L1 | (0,2) |
| UU L1 | (0,−2),(3,1) |
| UU L2 | (1,0) |
| UU L7 | (4,8) |
| UU L8 | (−1,4) |
| UL H1 | (−2,0),(2,4) |
| LU H1 | (1,−1),(4,2),(9,7) |
| LU H2 | (6,5) |
| LU H3 | (3,3) |
| LU H4 | (5,6) |

The LL shift is +2, the UU shifts are −2,−1,+4,+5, the UL H1 shift is +2 and the four LU high shifts are −2,−1,0,+1. Lower inputs split into LL {0} and LU {1,3,4,5,6,9}. Upper inputs split into UL {−2,2} and UU {−1,0,1,3,4}. Lower weights split into LL {2} and UL {0,4}. Upper weights split into LU {−1,2,3,5,6,7} and UU {−2,0,1,4,8}. These are all four exact alphabets. The new L3 and L4 each receive their sole anchor; the two replacements are as specified. No D232 or D233 reservoir admissibility test applies at any placement of this multiset. The maximal pair sum is eight, below both sparse sum or width assumptions. The pair {3,5} has unequal nonunit members, and the units prevent common positive even depression.

For a direct frontier check after scanning c=2, the free upper outputs are at 1 and 2 and the scheduled claims due at c=4 are one lower and one upper. Their numerical coordinates agree, so both must be carried as separate tags. The lower claim from the input at 0 was already validated at c=2. The two claims at 4 both exist and are independently settled.

## Six-column bridge base

Use D233's sparse n=8 packet with A=1, B=9, both doubles {0,5} crossing and single LU H3 rows at {1,3,4,6,7}. At the cut before c=4 the early exceptions, doubles and forced rows using coordinates at most three are closed. Shift every old coordinate at least four by six. For c=4 through 9, respectively, insert the following columns in reflected coordinates.

| Column | Rows including output coordinate |
|---:|---|
| 4 | LL L3:4→4, UL H2:4→5 |
| 5 | LL L2:5→6, UL H1:5→7 |
| 6 | UU L2:6→5, LU H1:6→4 |
| 7 | UU L3:7→7, LU H2:7→6 |
| 8 | UU L3:8→8, LU H4:8→9 |
| 9 | LL L3:9→9, UL H4:9→8 |

Their tagged outputs are each of the two tags at 4,5,6,7,8,9 exactly once. Both old pure crossings at numerical 5 shift to 11. All shifted exceptional rows still obey their signed equations: in particular L8 becomes UU 10→15, H1's old exception becomes LU 16→14, and L7 remains UU −2→2. The five shifted single LU H3 indices are 1,3,10,12,13, separate from the two doubles 0,11. The visited states S0,S1,S2,S1,S0,S−1,S0 exactly match the manuscript's bridges. No new row changes an inherited replacement count. Undo the upper reflection with 35−y and install the anchors (2,1) and (38,38).

## Complete named lifts of both new controls

In the indexed table each entry lists normalized **i / w** in terminal-index order. This gives every actual terminal label 13+i and every actual endpoint difference 10+w. Low centers have their role offset k and high centers have label m−k. For the small control undo reflection with 21−y, retain the anchors (2,1),(24,24), and transport old ordinary rows by (7,3). For the bridge control transport by (14,10). As an example the bridge L2 input 36 has terminal label 49 at actual center 2 and actual difference 47, giving normalized 37. The small H1 input 9 has terminal label 22 at center 46 with difference 24, giving normalized 14.

| Named center | Role | Small i / w | Bridge i / w |
|---|---|---|---|
| b:0:0 | L1 | 0,18,21 / 2,20,23 | 34 / 36 |
| b:1:0 | H1 | 1,4,9,19,23 / 22,19,14,4,0 | 6,16,30 / 31,21,7 |
| b:1:1 | L9 | 15 / 9 | 22 / 16 |
| b:2:0 | L2 | 20 / 21 | 5,29,36 / 6,30,37 |
| b:2:1 | L3 | 24 / 24 | 4,9,27,28,38 / 4,9,27,28,38 |
| b:2:2 | L4 | 2 / 1 | 2 / 1 |
| b:2:3 | H2 | 6 / 16 | 7,31,33 / 29,5,3 |
| b:2:4 | H3 | 3 / 18 | 0,1,3,10,11,12,13,24,35 / 35,34,32,25,24,23,22,11,0 |
| b:2:5 | H4 | 5 / 15 | 8,26,32 / 26,8,2 |
| b:2:6 | L5 | 12 / 10 | 19 / 17 |
| b:2:7 | L6 | 14 / 11 | 21 / 18 |
| b:2:8 | L7 | 17 / 13 | 37 / 33 |
| b:2:9 | L8 | 22 / 17 | 25 / 20 |
| b:2:10 | L12 | 16 / 7 | 23 / 14 |
| b:2:11 | H5 | 7 / 12 | 14 / 19 |
| b:2:12 | H6 | 13 / 5 | 20 / 12 |
| b:2:13 | H7 | 11 / 6 | 18 / 13 |
| b:2:14 | H8 | 8 / 8 | 15 / 15 |
| b:3:0 | L10 | 10 / 3 | 17 / 10 |

Each column's inputs and weights separately partition [0,24] or [0,38], with every named quota as frozen. The two spines have labels (38,0,47,11) and (52,0,61,11). The skeleton labels in each case are [0,12]∪[m−9,m]. Spine weights in physical order are (m−9,m,m−11). Fold attachments on sections 0 and 1 weigh 1 and (m−1,9); the actual section 2 weights in branch-index order are (m−2,m−3,m−4,2,3,4,m−5,m−6,m−7,m−8,m−12,5,6,7,8), and the folded section 3 weight is m−10. This gives the exact skeleton weight intervals [1,9]∪[m−12,m]. The two restored exterior attachments weigh m−10 and 1, literal exchanges 1↔37 and 1↔51. All other endpoints are unchanged. Together with the terminal intervals [10,m−13] and labels [13,m−10], these are complete graceful original and fold spectra. The defined section-reversal bijection gives every named label and the same spectra on both reversed forms.

## Fixed-width swap positive

A third independently specified original in the same name map has lows (1,3,3,1), highs (1,1,7,1), n=9 and m=51. Start from the explicit D233 sparse width-nine seed A=3,B=9, identity double 0, crossed doubles 4,6 and singleton LU coordinates {1,3,5,7,8}. Swap the LU output from input 3 and the UL output from input 4 at H3 to give L2 shifts +1 and −1 on their respective tags. This gives the two independently frozen nonunit pairs {1,3} and {3,7}, with all other pairs unit. Carry the old rows by (9,5); the reflected upper undoing is 25−y. In the common role table order with each terminal tuple indexed from zero, the following are all its normalized i/w entries.

| Section | Exact i / w entries in branch-index order |
|---|---|
| 0 | 24/26 |
| 1 | 11/16 ; 17/11 |
| 2 | (3,21,26)/(4,22,27) ; (0,25,28)/(0,25,28) ; 2/1 ; 23/3 ; (1,4,5,6,7,8,19)/(24,21,20,19,18,17,6) ; 22/2 ; 14/12 ; 16/13 ; 27/23 ; 20/15 ; 18/9 ; 9/14 ; 15/7 ; 13/8 ; 10/10 |
| 3 | 12/5 |

Here the replacements are (27,23),(20,15), with anchors (2,1),(28,28). Both normalized alphabets partition [0,28]. Use z=13+i and actual weight 10+w, with low centers k and highs 51−k. The spine is (42,0,51,11); apply the exact same four-section skeleton list to obtain both full spectra with exchange 1↔41. Reversing the names preserves every listed endpoint difference. These data distinguish the positive from the separately proposed two-nonunit-pair instance, whose other pair has both quotas three.

## Retained boundaries and matched controls

- **Returning unit.** D229's S2 U packet at n=4 is independently supplied. Using upper reflection constant 4 relative to old F, its four UU rows L1,L2,L7,L8 are (1,−1),(−1,−2),(−2,2),(0,5), and LU H1,H2,H3,H4 are (6,4),(1,0),(3,3),(0,1). These consume the four upper inputs −2..1 and all four lower inputs {0,1,3,6}. Their upper weights partition −2..5 while the lower weight alphabet is empty. Reinstall exact S2 anchors. [Retained U packet](../../../research/d229_homogeneous_pair_kernel/retained.py)
- **Exact anchor negative.** One quota three gives n=5, which lacks the actual new lower anchor weight 1 in its pre-anchor vacancy. The other state and ordinary original question are separate.
- **n=6 and ordered negatives.** For dominant L3=5 at n=6 D233 consumes lower weights 0,3 by identities at their existing inputs. At n≥7 lower weight 2 exists and input 2 is missing, which excludes the forced-identity L3 placement by the full moment. The same corrected moment excludes dominant L1/L2 at n≥6. These do not exclude the unordered singleton, as the D233 H1 and L4 positives show. [Exact D233 small controls](../D233_SINGLE_RESERVOIR_UNIT_PARTNER_SUPPLY/HAND_CONTROLS.md) · [Corrected ordered proof](../../../research/SINGLE_RESERVOIR_UNIT_PARTNER_SUPPLY.md#2-complete-singleton-classification-and-all-low-obstruction)
- **Neutral P3 cut.** At n=12, reflect the retained S2 V packet's upper offsets by 20−u. Its complete prefix rows through input coordinate 4 are UU L8:(−2,3), UU L2:(−1,−2),(0,−1), LL L1:(0,2), LU H3:(1,1), UL H4:(1,0), UU L1:(2,0), LL L2:(3,4), UL H3:(3,3), LU H3:(4,4), UU L1:(4,2). These exhaust exactly lower inputs {0,1,3,4}, lower weights {0,2,3,4} and both upper alphabets −2..4, with no endpoint outside the prefix. Hence the cut before c=5 is neutral. One H3 loop settles the exact shifted singleton. The D and E excursions give a corner control with b=1,a=2. The three-column neutral assignment followed by the original S0↔S−1 excursion gives the last b=1,a=3 case, completing the normalized {3,5} corner. Both insertions preserve this cut and shift the old suffix. [Retained P3](../../../research/d229_homogeneous_pair_kernel/retained.py)
- **Completed large D233 positive.** The retained key 209 rank-zero placement has lows (7,13,1,13), highs (1,1,13,1), n=25 and m=83. Its audited original digest is `452b72854cb0e8508c573258c5455f200b0d87d80655016f58ac9b9834c64604`. The proof of the path correspondence maps its tagged rows directly to a path, with no new run needed. [Raw positive](../../runs/d233-unit-partner-return-kernel-001/records/key-209-placement-000-primary.json) · [Independent named audit](../../runs/d233-unit-partner-return-kernel-001/records/key-209-placement-000-audit.json)
- **Unresolved control.** D233 key 211, aggregate unit partners (7,13,15,15), has 192 placements. Its first rank, lows (7,13,1,15), highs (1,1,15,1), was interrupted with no placement outcome. The other 191 are unvisited. The finite-band model has exact inventories here, which implies neither feasibility nor exclusion. It is outside the proposed diagnostic. [D233 placement evidence](../../runs/d233-unit-partner-return-kernel-001/VERIFICATION.json)
