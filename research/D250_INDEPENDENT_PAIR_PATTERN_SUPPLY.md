# D250 — Independent pair patterns and adjacent-odd free quotas

**Proved.** The movable g=6 returning core supplies all three new free-pair distributions (1,1,0), (2,0,0) and (2,2,0), counting triples within numerical pairs. Its compulsory demands (q,v,a,b,t) at (L2,H5,L6,L7,L5) are independent positive odd integers with v≥a≥b. The two anchor identities stay at L4(2,1) and L3(F−1,F−1). With D249 this supplies every binary free-pair distribution and every common adjacent-odd shift of it.

## 1. Nine-corner replacement A

Take an actual D249 nine-corner source obtained from D246 UNIT_SHARED by the applicable D247/D248 reservoir and exterior operations. The removed rows at M=F−1 are

```text
H3(0,M−3) H1(1,M−2) H4(M−4,0) L4(2,1)
L1(M−6,M−4) L6(M−3,M−6) L2(M−2,M−1) L7(M−1,M−5) L3(M,M)
```

Translate all other rows by (G,G) and set M'=M+2G. The exterior vacancies are the first G raw coordinates and the first G reflected coordinates in each palette. The removed lower inputs are 0,1,2 and lower weights 0,1 before translation. The removed upper input offsets are 0..4 and 6, and upper weight offsets are 0..6. Thus the released sets are IL=[0,G+2], WL=[0,G+1], IU=[0,G+4]∪{G+6}, WU=[0,G+6]. The least raw upper coordinate is F+G−7, exceeding the largest lower input by F−9 and the largest lower weight by F−8. Both separations hold at F=11. Each palette has 9+2G slots. Carried lows keep their difference and carried highs gain 2G in their sum.

Let raw upper coordinates be M'−x. Substituting into the raw equations gives LL Lk: y−x=3−k, UU Lk: x−y=3−k, LU Hk: y−x=k, UL Hk: x−y=k. These are the equations of the offered tag assignments.

| Pattern | G | Exact replacement |
|---|---:|---|
| Different pairs | 2 | LL L4(2,1),(4,3), L6(3,0). LU H3(0,3), H4(1,5). UL H1(3,2). UU L7(2,6), L3(0,0),(1,1),(8,8), L1(4,2), L2(5,4), L4(6,7). |
| Same pair | 2 | LL L4(2,1), L6(3,0). LU H3(0,3),(4,7), H4(1,5). UL H3(5,2), H1(4,3). UU L3(0,0),(1,1),(8,8), L7(2,6), L2(3,2), L1(6,4). |
| Two full pairs | 4 | Use the same-pair operand with L3(8,8) changed to L3(10,10). Add LU H4(5,9), UL H4(8,4), LL L4(6,5), UU L4(7,8). |

In the first two rows the lower input and weight sets are respectively 0..4 and 0..3, the upper input set is 0..6 plus 8, and the upper weight set is 0..8. In the last row the changes consume the new lower input/weight pairs {5,6}/{4,5} and the new upper slots after moving the isolated old slot 8 to 10 on the identity. Direct signed substitution verifies every row. Compared to the removed nine, the increases are +2 at L3/L4, L3/H3, and L3/H3/L4/H4 respectively. At each of these hosts the surplus rows acquire exactly the new terminal indices. For the removed identities use their new defining rows, and retain each remaining old removed terminal at the same host. In particular the anchor L3 is the upper (0,0), never one of the other identities. Other carried terminal indices are unchanged.

## 2. Closed-prefix replacement B

Use a supplied closed five-column prefix as in D246 and D247, with its exact reflected rows and both anchors. The prefix consumes all four tagged sets [0,4]. Its L2 count is four, and L1,L3,L4,L5,H1,H4 each occur once. If there are intervening D247 closed blocks, retain them with the midpoint. The raw complement is [5,F−6] in both inventories. Replacing the prefix by n=5+G columns makes the raw complement [5+G,F+G−6]; translating both coordinates by G puts it there exactly. Every high sum then increases by 2G, as required when the full width changes from F to F+2G. Retained reflected blocks translate by G in both lanes and keep their equations.

| Pattern | n | Exact replacement |
|---|---:|---|
| Different pairs | 7 | LL L4(2,1),(4,3), L3(0,0), L1(3,5), L2(5,6), L5(6,4). LU H4(1,5). UL H1(3,2). UU L3(0,0),(6,6), L4(1,2), L2(2,1),(4,3),(5,4). |
| Same pair | 7 | LL L4(2,1), L1(4,6), L2(1,2), L5(6,4), L3(5,5). LU H4(0,4), H3(3,6). UL H1(1,0), H3(6,3). UU L3(0,0),(5,5), L2(2,1),(3,2),(4,3). |
| Two full pairs | 9 | LL L4(2,1), L1(4,6),(5,7), L2(1,2), L5(7,5), L3(8,8). LU H4(0,4), H3(3,6), H1(6,7). UL H1(1,0),(5,4), H3(6,3). UU L3(0,0),(8,8), L1(7,5), L2(2,1),(3,2),(4,3). |

For each operand, collecting input coordinates by first tag and weight coordinates by second tag gives one copy of [0,n−1] in all four sets. The four equations of §1 apply unchanged. The total changes are +2 each at L3/L4, L3/H3, and L1/H1/L3/H3 respectively. For all retained prefix quota slots reuse the actual old terminal indices at their respective hosts, with L4(2,1) and UU L3(0,0) designated before the other rows. All other prefix terminals may be paired bijectively with the rows of the same host without affecting incidence. The complement translates with its existing indices.

## 3. Raw three-band replacement C

Use either D248 v=3 raw three-band family, initially at t=1. In the old allocation M=2u+8. Replace the central H5 reflection of width three by width w, keep the early band and translate late input and weight coordinates by w−3. The early input and weight ends are u−1 and u, the central origins u and u+1, and the late coordinates start just after the central intervals. The outside lows stay in matching bands, and outside highs cross between early and late. Their differences and adjusted sums therefore hold. The new maximum M'=2u+w+5 gives the central equations y−x=2−k for Lk and x+y=w+4−k for Hk. Both anchors are outside the central interval and survive exactly.

For different pairs with t=2r+1 use w=2r+7. Begin with x→w−1−x. Swapping outputs at (i,j) makes both local displacements w−1−i−j. The pairs (0,w−2) and (1,w−1) give local +1 and −1, hence L1 and L3. The pairs (j,w+2−j) for j=5..r+4 give local −3, hence L5. Their two sets cover exactly 5..2r+4, with lower and upper endpoints separated at r+4/r+5, including the empty case r=0. The two special pairs use {0,1,2r+5,2r+6}. Only 2,3,4 remain H5. This increases L1,L3 by two, and L5 by t−1.

For the other distributions use these initial center operands:

| Pattern | w | Exact rows | Local cut |
|---|---:|---|---|
| Same pair | 7 | L3(2,1),(3,2). H3(4,4),(5,3). H5(0,6),(1,5),(6,0). | (6,3) |
| Two full pairs | 11 | L1(1,2),(3,4). L3(2,1),(8,7). H1(5,9),(6,8). H3(7,5),(9,3). H5(0,10),(4,6),(10,0). | (8,5) |

Both center palettes are full permutations and the raw local equations hold. At width seven both lows are early and the five highs cross, with input 6 the sole late high. At width eleven the late low is L3(8,7); H3(9,3) and H5(10,0) are late-to-early, and every other high is early-to-late. In both cases the cut has weight threshold three below its input threshold. Insert t−1 new L5 rows in the respective threshold gaps, using equal local offsets in both gaps. Old low coordinates both shift or neither shifts, and exactly one coordinate of each old high shifts. The center high target gains t−1 when its width does. New L5 rows have local displacement −3, hence raw displacement −2. Use the three old H5 indices for the three retained H5 slots at their actual host. The other middle rows use fresh indices at the specified free hosts or the exterior.

## 4. Calibrated exceptions

Use a raw shared cut (I,W) with W=I−2, F=2I+3. Here a lower tag means below its corresponding threshold, and an upper tag means at or above that threshold, reflected by M=F−1. Consequently IL=[0,I−1], WL=[0,I−3], IU=[0,I+2], WU=[0,I+4], and the four equations of §1 apply. The cut condition is exactly the prescribed tag choice for each low or high row. When I increases by d the four palettes each append d slots, and converting retained reflected coordinates with the new M preserves every row, including the two anchors. All seed widths and indices below concern the raw core.

For q=3,5,7 and a=b=v=t=1, first take the respective D249 calibrated one-triple operand, with I=6,7,8. Each contains LU H5(I−1,I+4). Increase I by one and replace that row by LU H5(I,I+5), LL L4(I−1,I−2), UU L4(I+3,I+4). This fills the four new slots and the two released endpoints, adds exactly two L4 rows and gives the different-pair pattern. The carried anchor coordinates are unchanged in their tags.

For the same-pair pattern at q=3,5,7 and a=b=v=t=1 use I=7,8,9 respectively. The common LL rows are L4(2,1), L3(0,0), L2(1,2), together with the first (q−3)/2 of L2(3,4), L2(4,5). The LU rows are H1(I−3,I−2), H3(I−4,I−1),(I−2,I+1), H5(I−1,I+4). The common UU identities are L3(0,0),(I+2,I+2).

| q | UL | Remaining UU |
|---:|---|---|
| 3 | H4(8,4), H3(6,3) | L1(4,2), L2(2,1),(5,4), L5(1,3), L6(7,10), L7(3,7) |
| 5 | H4(7,3), H3(8,5) | L1(5,3), L2(2,1),(3,2),(6,5), L5(9,11), L6(1,4), L7(4,8) |
| 7 | H4(7,3), H3(9,6) | L1(8,6), L2(2,1),(3,2),(4,3),(5,4), L5(10,12), L6(6,9), L7(1,5) |

The upper input lists are the complements of the two UL inputs, and the upper weight lists are the complements of the four LU outputs. The LL and UL weights fill [0,I−3]; the LL and LU inputs fill [0,I−1]. The signed equations and counts are immediate coordinate differences, including q occurrences of L2 and three each of L3,H3. The maximum identity is UU L3(0,0), while LL L4(2,1) is the other anchor.

For q=1,a=b=3,v=t=1 use the following same-pair array at I=8:

```text
LL L4(2,1) L3(3,3) L6(5,2) L7(4,0)
LU H1(0,1) H3(1,4),(6,9) H5(7,12)
UL H3(7,4) H4(9,5)
UU L3(0,0),(10,10) L1(4,2) L2(6,5) L5(1,3)
   L6(5,8),(8,11) L7(2,6),(3,7)
```

Lower inputs from LL are {2,3,4,5}, leaving {0,1,6,7} for LU. The lower weights from LL are 0..3, leaving {4,5} for UL. The upper omissions from the UU palettes are {7,9} on inputs and {1,4,9,12} on weights. These are exactly the UL and LU occupations. All shifts and counts agree. For the different-pair array of this same compulsory tuple use D248's odd adjacent-row reservoir with n=4,D=0 on UNIT_SHARED. Its four pairs f→e are 0→2 at L6, 1→4 at L7, 2→1 at L3 and 3→3 at L4. Their shifts +2,+3,−1,0 are k−4, exactly the odd reservoir rule. The distinct f values cover [0,3], the distinct e values leave just 0 of [0,4], and the retained unconverted row is H5. Thus all eleven base demands plus their respective increments and the calibrated cut are exact.

For each of the four same-pair arrays, replace LU H5(I−1,I+4) after increasing I by two, with

```text
LU H5(I+1,I+6)   LL L4(I−1,I−2)
LU H4(I,I+4)     UL H4(I+3,I−1)    UU L4(I+4,I+5)
```

The released input I−1 and weight I+4 and every new slot occur once. The two new L4 rows and two H4 rows make the two-full-pair pattern. The shared cut resets to (I+2,W+2) and both anchors keep their defining reflected coordinates. In all twelve base cases, apply D247's calibrated reflection gap to independently increase H5 and L5 by v−1 and t−1. Take (t−1)/2 whole reflection pairs for L5 and keep (v−1)/2 for H5. Old low rows keep their displacement and old highs each gain the entire gap in their sum. Both anchor identities keep index zero, and the new rows append the required terminal indices within their actual hosts. For (1,3,3) the base v=1 is an auxiliary compulsory value prior to the final canonical v≥3.

## 5. Complete source dispatch

| Canonical input region or retained supplier | D250 construction |
|---|---|
| v≥11 | D247 even shared reservoir on UNIT_SHARED, then A. |
| v≤9, q≥67 | D247 dominant L2, since q−3(a−1)−4(b−1)≥11, then B. |
| D248 even or odd sorted and packed maps, tails, or small maps | The independent UNIT_SHARED family preserves the nine actual corners. Grow t and use A. |
| Dominant L2 or a=b=1 with q≥11 | Use the closed midpoint, including any closed blocks for L6/L7. Use B. |
| The two D248 raw three-band ranges at v=3 | Use C on the t=1 operand. |
| q=1 with v≥5, or a=b=1 with v≥5 | Use the D247 right-only even or D248 odd single-negative-shift guard respectively, then A. |
| q=1, a=b=1 at all v | Grow only H5 and L5 of UNIT_SHARED, then A. |
| a=b=1, q=3,5,7, v=1 or 3 | Use §4, with final t and v by the calibrated cut. |
| a=b=1, q=9, v=1 or 3 | Use the following closed-midpoint cases, then B. |
| q=1 or 3 and v=a=3, b=1 or 3 | q=1,b=3 uses §4. q=1,b=1 uses the odd guard. q=3 uses f→e maps 0→2,2→0 for b=1 and 0→2,1→4,2→0 for b=3 in the odd reservoir. Then A for these latter routes. |

The q=9 midpoint at v=1 uses the D246 width-nine center and its exact (4,2) exterior cut for any odd t. At v=3,t=1 use the D249 width-eleven center, with fixed rows L6(3,0), L7(10,6), H3(5,2), H5(1,4),(0,5),(4,1) and L2(i,i+1) at i=2,6,7,8,9. Those weights are exactly 0..10. At v=3,t≥3 start from the width-nine seed and grow t from one to three at the inner skew. Its width becomes eleven, so the unchanged thresholds satisfy sum 6=f−5. Use the shared reflection to add H5+2 and the remaining t freedom. All three possibilities leave the five-column outer prefix intact.

The table covers the source choices, with overlaps allowed. The D248 bounded canonical menu has base tests q=1, a=b=1, q≤3 and v≤3, even sorted, and dominance. The table covers each of those tests, the later odd sorted and packed tests, and the raw-band or small-map closure. Outside 65/9 the first two rows apply. Each construction uses its stated exact source premises.

## 6. Physical conclusion and exact scope

For every three actual free pairs, their distributions of high values, up to permutation, are (0,0,0), (1,0,0), (1,1,0), (2,0,0), (1,1,1), (2,1,0), (2,1,1), (2,2,0), (2,2,1), or (2,2,2). D249 supplies zero, one, both three-patterns, (2,1,1), total five and total six. Sections 1–5 supply the other three patterns. Match the three actual pairs bijectively to the three numerical pairs by number of high quotas and orient each pair by its actual values. A pair stays wholly at its actual side. This even supplies any prescribed whole-pair partition with the right side counts. The eight total-two and two formerly missing total-four keys now have whole-type suppliers, so the exact physical crosswalk covers all 44 keys.

In the existing key notation (s,x,y), the different-pair pattern supplies the missing (1,1,1) and (2,1,1) keys, with one triple on each side. The same-pair pattern supplies (0,0,2), (1,0,2), (1,2,0), (2,0,2), (2,2,0), (3,2,0), with the complete raised pair on the required side. Two full pairs supply the two remaining keys (1,0,4) and (2,4,0). This explicitly links each of the ten gaps in the historical crosswalk to a new supplier.

The D249 all-host shell repeatedly adds two to all six free quotas with both actual anchors and every compulsory/exterior quota preserved. Starting with the binary pattern and using r copies gives every free quota choice in {2r+1,2r+3} for the same r≥0. The two new shell rows at each host in every iteration are appended at that actual branch.

For a physical h=10 kernel let B_s count actual branches in a chosen common adjacent-odd alphabet on side s, and C_L=(ℓ−2)/2, C_R=(j−3)/2. If sum_s min(C_s,⌊B_s/2⌋)≥3, choose three actual whole eligible pairs within those capacities. At least two left and three right names remain. Choose one left name for core L2 and three right names for H5,L6,L7, assigning the right names in nonincreasing quota order with a fixed tie order. The cap uses the remaining seven actual names, an odd left and even right number. D244 selects its actual left H3 and three whole same-side cap pairs within those names. Both actual exterior magnitudes are independent. The cap replaces the two named anchor terminals at L7 and L8, retaining their actual parents and indices. D241 gives the literal exterior exchange and physical reversal. With an admitted D236 log to this kernel, restore the recorded actual groups before applying the same cap interface.

The same original-side capacity test suffices at h≡10 mod 4, h≥10. Select the three eligible pairs at the original and reserve their six actual names. Subtract their side counts before computing remaining deletion capacities, using minima two left and three right among the unreserved names. At each h≥14 these capacities sum to h−7≥7. The unreserved side counts retain the original even/odd parities. If a positive-capacity side has an unreserved quota at least five, choose it with another unreserved name there and take three more whole unreserved pair slots within the remaining capacities. Sort the chosen even-sized side lists by (quota,name) and pair consecutively. D236 §1 supplies the packet. Otherwise all selectable unreserved names are binary. On each side with capacity C', the two floor counts of unit and triple names sum to at least C' by the original D236 count with the unreserved minima. The two capped floor counts still sum to at least C'. Summing over sides gives at least seven across the two quotas, so one quota has at least four available pair slots and P1 or P3 applies. Every step removes eight distinct unreserved branches, keeps the reserves and both flanks, and lowers h by four. At h=10 apply the core/cap result to the six reserved names and restore the admitted log in reverse. This proves the larger-domain implication without assuming a particular previously chosen deletion log preserves the six names.

General heterogeneous bounded-free quotas, other reduced kernel sizes, and profiles with no compatible selection of three pairs from a common adjacent-odd alphabet remain separate. The historical D249 shell relation and all prior crosswalks retain their exact scope. The calibrated bottleneck is discharged by these explicit operands, so only fixed verification applies.
