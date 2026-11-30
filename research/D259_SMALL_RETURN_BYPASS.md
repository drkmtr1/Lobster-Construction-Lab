# D259 smaller returning cores and a conditional h=13→9 bypass

## Exact supplier and limits

The g=5 returning palette has lows L1,…,L6 and highs H2,H3,H4, with the high reserve H1. Its eight interior roles are the two complete pairs at 2 and 3, the left singleton L1 and the right singletons H4,L5,L6. The right exterior is L4. The S2 defining terminals are exactly index zero at L4(2,1) and L3(F−1,F−1). In this smaller core the first defining terminal belongs to the actual right exterior; that identity must be carried.

The theorem supplies the physical domain specified below. The two previously conditional discriminators are explicit symbolic suppliers. Equal high partners and the stated unequal partner source are both available. There is no universal g=5 numerical or arbitrary heterogeneous h*=13 assertion.

## Skew seed, exchanges and independent exterior

For the Director unit seed, in increasing input order the weight list is (6,3,1,5,2,0,7,4,8). The six low weights minus inputs at L1,…,L6 are (2,1,0,−1,−2,−3); the three high sums are 6,5,4. The two anchors occur exactly. At actual thresholds (I,W)=(3,2), L4 lies below both cuts, all other low rows lie at or above both, H2/H4 go from below to above, and H3 from above to below. Thus the cut is exact. It also has I+W=F−4. Call this additional equality the shared cut, which is used only for the H4 reservoir.

At any exact shared cut insert 2n input and weight slots, translating old coordinates at or above their own thresholds by 2n. The old low displacements stay fixed and the old high sums gain 2n. In the new gaps, the local reflection w'=2n−1−i' has actual sum I+W+2n−1=F+2n−5 at H4. To convert two rows, take e and 2n−1−f with e,f∈[0,n−1] and exchange their reflected outputs. Both converted rows have actual displacement −1+f−e. The difference e−f must be k−4 for Lk. For the available low interiors L1,L2,L3,L5,L6 these are −3,−2,−1,1,2. A prescribed pair contributes two rows at that low; all unconverted rows remain at H4.

Let A be the number of desired conversions and D the half-increase of H4, measured from the starting seed. Put n=A+D. Sort the multiset of required shifts as r_j, take c=max(0,−min r), p=max(0,max r), and place f_j=c+j, e_j=f_j+r_j. The f's grow by one, the e's by at least one, and i) c supplies the nonnegative lower bounds and ii) c+A−1+p≤n−1 follows from D≥c+p. There is no guard for an empty conversion list. Therefore all swapped row pairs and their weight pairs are disjoint, unlike arbitrary simultaneous swaps. From the unit seed H4≥11 suffices for independently arbitrary odd values at the five low interiors, with H2,H3 unit. In the right-only case with L1,L2,L3 unit, H4≥5 already suffices.

The two halves of the input and output gaps split at the renewed cut (I+n,W+n). Each converted row stays on matching halves, each unconverted high crosses, and every old row keeps its threshold relation. The shared sum gains 2n and the skew stays −1. Both old anchors keep their defining coordinates and their indices. A new low at an interior and every retained high use fresh indices at their existing actual parent only.

At any exact skew cut with W=I−1, I≥3 and I≤F−1, the same threshold translation, now by δ=t−t_old≥0 even, opens a separate exterior gap. Its exact rows (I+e,W+e) at L4 have displacement −1. The old L4 index zero stays at (2,1), the old L3 maximum moves to the new maximum and every old ordinary terminal retains its index. This is arbitrary independent odd exterior supply. A shared cut can be retained by moving both thresholds by δ/2 inside the new gap. Neither this claim nor any physical selector assumes an exterior cut is needed for every possible labeling.

## Balanced blocks and exact small alternatives

A balanced block can supply conversions without consuming the H4 reserve D. In a consecutive index segment of length b on each half of the matching, set e to the rotation f↦(f+s) mod b using local f. This covers the two segments once and consumes b conversions. Its shifts are s with multiplicity b−s and s−b with multiplicity s. The six exact available choices (b,s)=(2,1),(3,1),(3,2),(4,1),(4,2),(5,2) use only −3,−2,−1,1,2. Concatenate any indicated blocks that fit the requested low increments, then use the sorted guard solely on the remaining multiset and with the same D. Each coordinate is shifted by its segment base; the matching formula and all disjointness and renewed-cut claims still hold. For example rotation (5,2) supplies L1=5,L6=7 at H4=1 from the unit seed. This improves the sufficient menu, without equating a failed block match with a failed core.

A pure even skew gap restricted to the free hosts L2,H2,L3,H3 cannot grow those pairs alone. In the two half-palettes, where an upper coordinate is reflected within its local length-2n gap, the lower-target shifts for those hosts are +2 or +1. Hence no such row can occupy the lowest lower output. This is a bounded mechanism obstruction, independent of the existence of other returning arrangements.

**A.** In an even reservoir from the unit seed, the prescribed A conversions have A=3,D=1, n=4. Shift −3 has just one possible f=3 in the matching range, so two such conversions cannot occur with disjoint endpoints. A itself is supplied by the following different skew. At F=17,I=7,W=6 use reflected upper coordinates 16−x:

| Tag | Rows |
| --- | --- |
| LL | L4(2,1), L1(1,3),(3,5), L5(4,2) |
| LU | H2(0,2), H4(5,9),(6,10) |
| UL | H3(3,0), H4(8,4) |
| UU | L2(2,1), L3(0,0), L6(1,4), L5(4,6),(6,8), L1(5,3),(7,5),(9,7) |

These consume lower input [0,6], lower output [0,5], upper input [0,9], upper output [0,10]. An LL low uses w−i=3−k, a UU low reverses that shift, an LU high uses y=x+k and an UL high uses y=x−k in reflected tags. Direct substitution gives both exact anchors, L1=5,H4=3,L5=3, and all other quotas unit. The shared skew makes t arbitrary and gives the same reservoir inequalities for further increments measured from this positive seed. No restricted obstruction at n=4 is promoted.

**B.** At F=25,I=11,W=10 use upper 24−x:

| Tag | Rows |
| --- | --- |
| LL | L4(2,1) |
| LU | H2(0,2), H3(x,x+3) for x=3,…,6, H4(x,x+4) for x∈{1,7,8,9,10} |
| UL | H2(2,0),(4,2), H3(6,3), H4(x,x−4) for x=8,…,13 |
| UU | L3(0,0), L1(3,1), L2(5,4), L5(1,3), L6(7,10) |

To derive this, initially take H4 on the lower-to-upper side at x+4 for all actual lower inputs except 2. The unused upper outputs are {0,1,2,3,6}. Put the missing low outputs 2 into the high chain 2→4 using H2, and 6→7→8→9→10 using four H3 in place of H4. This means changing each old high endpoint at the successive larger position to the preceding hole, leaving the final position vacant. The new spare upper weights are {0,1,3,4,10}. Initially for the upper-to-lower side take H4 at x=y+4 for y in [0,9] except 1. Spare upper inputs are {0,1,2,3,5}. Move the hole 2→4→6→7 using H2,H2,H3. The new unused upper inputs are {0,1,3,5,7}, exactly the UU list. This specifies all four permutations and exact counts H2=3,H3=5,H4=11 and six unit lows. Both anchors and the shared cut are literal; the exterior is independently arbitrary and the low increments are supplied under the same additional H4 guard. In particular, H2,H3 may be unequal: this supplier requires the shown two magnitudes before any common rise and does not assert all unequal positions.

## A genuine width-four return from F=9

At old g=5 with F≥9 and the two anchors, a width-four packet with eight new quotas totaling 2n uses nonanchors at (i+n,w+n−4) and shifts old offsets by four. As in D241 this changes the low displacement by −4 and the high sum by 2n−4. Removing just the two exact old terminals gives the tagged vacant sets

~~~text
IL = [0,n−1] ∪ {n+2}       IU = [n−1,2n−1]
WL = [0,n−5] ∪ {n−3}       WU = [n−5,2n−1]
~~~

Upper values here are offsets from F. Each alphabet is disjoint (input gap at least F−3, weight gap at least F−2) and has exactly 2n+2 vacancies. The transport is sufficient for any positive tagged packet with the exact equations: same-tag low shift 3−k, opposite-tag high sum 2n−1−k before adding F at its upper endpoint. Neither construction nor proof depends on a classification of all locally feasible rows.

In fact the F=9 edge case can be closed globally in the odd domain. An upward crossing low might be (L_1) at the isolated input n+2 with raw output F+n−5, displacement +2. Smaller lower inputs or greater upper outputs cannot cross lawfully, and a reverse crossing has displacement at most −F−2, below −5. Same-tag high sums are impossible, since the lower maximum is 2n−1 below the smallest target F+2n−5, and the upper minimum 2F+2n−6 is above the largest target F+2n−2. A complete packet's lower input minus lower output count is 4. Four odd fresh high quotas have even total, so their cross balance is even. At most one upward low cross is locally possible, and its single contribution would make the total imbalance odd. Consequently the local cross does not occur in a complete odd packet. The retained canonical witnesses already suffice independently of this parity argument.

Use exact replacement L7 for the old L3 index zero and L8 for the old L4 index zero. Other L4 terminals keep their original parent and indices and shift normally to L8, even when t is large. For P1 at F=9, L7(15,11) and L8(13,8) count just those two designated replacements; the outgoing S2 uses L4(2,1) and L3(16,16) at fresh packet parents. The ordinary old exterior has not become a new packet branch. Width is now at least 17, enabling D244 with its actual F≥11 premise. There is no need to relax the final cap's incoming assumptions.

At g=9 the shifted old lows are 5,…,10, the old highs 6,7,8, and fresh low/high pairs 1–4 join with them. H5 is the high reserve and L11 the low reserve. L5 is the left singleton, H8,L9,L10 right singletons, and L8 is the actual inherited exterior (separate from both new defining anchors). Thus D243's exact g=9 width-16 zero-exterior auxiliary applies to both complete palettes by D227 outer addition. It omits L8 and the absent H5; its low differences and high sums are exact in the stated [0,15] permutations. Translate old rows by (16,16) and add matching low and opposite high copies at raw outer base F+16. Assign the two new defining rows to the existing zero indices at L4/L3. Give the images of the two prior defining rows and the other new row at each of their actual parents the two fresh indices there. Every old ordinary row including the carried L8 zero index stays at its parent. No cut is needed for this anchor and allocation algebra. Each repetition adds two to all sixteen interiors and leaves actual t unchanged.

## Independent common baseline already at g=5

There is also a new, independent exterior-neutral G=8 relocation before the packet. Shift every old ordinary row by (8,8), keep the exact L4 index zero at (2,1) and relocate the exact L3 index zero to (F+15,F+15). This preserves all old terminal parents and indices. Vacancies are lower I={0,1,3,4,5,6,7,10}, lower W={0,2,3,4,5,6,7,9}, upper I=W=[−1,6] relative to raw base F+8. They follow by leaving the old shifted anchor holes (10,9) and (F+7,F+7), and using the two actual new defining positions. The following complete shell fills them once:

| Tag | Rows |
| --- | --- |
| LL | L6(10,7), L1(7,9), L2(4,5), L5(5,3), L3(6,6) |
| LU | H2(0,5), H3(1,3), H4(3,0) |
| UL | H4(3,0), H2(1,4), H3(2,2) |
| UU | L3(−1,−1), L2(0,1), L1(4,6), L6(5,2), L5(6,4) |

These are two permutations of the respective complete tagged complements. Every low keeps displacement 3−k in raw coordinates. Opposite highs have offset sums 7−k, hence actual sums F+15−k. Each of eight interiors gains two and L4 gains zero. For F≥9, lower→upper low displacement is at least F−3, upper→lower at most 2−F, and same-tag highs miss their sum range by the lower maximum 19 and upper minimum 2F+14. In particular the width-four F=9 local cross issue is not a G=8 shell issue. For a prior valid skew with I≥3,W≥2 and I≤F−1, the shifted cuts (I+8,W+8) put all shell lower endpoints below and all shell upper endpoints at or above; moved anchors retain their respective sides. The shared sum gains 16 if originally present. Thus any of the stated g=5 sources can take any common interior even rise **before** the packet with its exterior unchanged. This uses relocation of the exterior's defining row. A bare zero-exterior D227 auxiliary at g=5 could not itself contribute that defining host.

## Exact physical selection and new sufficient domain

Choose a common odd core baseline u and separately choose actual named roles:

1. Two same-side whole core pairs at 2 and 3, one actual left singleton and three actual right singletons. Normalize their eight quotas by subtracting u−1 and retain actual exterior t. The normalized profile must be one of the unit, A or B seed domains or a specified reservoir enlargement with its exact disjoint matching (including the packed sufficient rule). In the unit/A cases the two high partners equal u after lift; in B they are u+2 and u+4. Each paired end and singleton must receive its actual target quota. Exchangeable numerical roles on a given side can be chosen to satisfy the guard. In particular a scarce H4 reserve may be bypassed by the A seed or a balanced packing.
2. Four other actual same-side pairs carrying an independently supplied returning width-four packet. Use either the original postponed route, requiring these eight names at least u and supply at their normalized quotas, or use G=8 on the core first and require exact packet supply at its own actual quotas with **no common floor constraint**. The postponed route uses the first return followed by the g=9 auxiliary (u−1)/2 times. When the early route is available, the two actual components can be independently grown and the cap is always separate.
3. Keep seven remaining cap names of odd left and even right counts. D244 independently selects its H3 left singleton and assigns the other six names in three whole same-side pairs at offsets 1,2,4. It supplies their actual quotas and the left flank p. The eight selected core interiors, eight packet names and seven cap names must be disjoint. This uses D244's existential mask and role assignment, including its choice of the cap singleton.

There is a directly usable packet-selection test once the core names and one spare left cap name are reserved. The spare keeps the remaining side pairing counts even during selection; it need not later be the numerical H3. In the early route every other remaining name is eligible; in the postponed route keep only those with actual quota at least u and use their depressed values. If their two side pair capacities sum to at least four and a side with capacity has an eligible quota≥5, choose that name with a partner and three other pairs within the remaining capacities. Sort the selected quota/name lists separately on each side and pair consecutive entries. D236 §1 applies by its exact spread-two or threshold-crossing clause, without referring to the six unresolved historical types. If a single quota has four homogeneous same-side pairs available across sides, use an exact homogeneous pump. Other independently supplied named packet placements are allowed. These are sufficient checks on the remaining inventories; reserving a core may reduce the eligible capacities, so the D236 rule before reservation does not guarantee a packet preserving an arbitrarily stipulated core. An arbitrary mixed binary packet is not used.

There is genuine new coverage within this menu. At ℓ=6,j=17 take both B free pairs left, its L1 left and three singletons right, all four packet pairs right, six cap pair names right and its H3 left. With u=1, B values and homogeneous packet P1, choose cap H3=7 with all six paired cap names unit. The actual levels include 1,3,5,7,11. The five levels exceed the union of two adjacent alphabets of D243, the three nonunit left exceptions exceed the D256 common-baseline bound, ℓ≠2, and the profile is beyond the adjacent or two-level D257/D258 theorems. This compares only the stated domains. Also take u=3 before the packet with G=8, retain packet P1 at its actual unit quota below the core baseline, and take actual cap H3=9. This verifies the new independent-floor construction rather than merely restating the postponed rise. The actual flanks in both families are independently arbitrary odd; each named extension is explicit. Wider guard domains follow with the exact seed/reserve and packet eligibility conditions.

The unrestricted D236 §3 selection also permits a formal h=13→9 deletion. The total unreserved pair capacity is nine. If there is a removable nonbinary, select it and three further pairs, then sort and re-pair as usual. Otherwise the two capped homogeneous binary inventories contribute at least nine, so one type supplies at least five pairs. This reduces the multiplicity, yet does not prove a remaining g=5 supplier. For example a list of twenty-three distinct quotas separated by at least four has neither an equal high-partner pair nor a difference-two B pair, so the present core menu cannot supply that kernel through this selection rule. This is a menu gap, not a negative on that physical list or another arrangement. The core bottleneck is reduced to two pairs and partly resolved; it persists in general.

## Named reconstruction and overlap

Apply any further admitted D236 packets at their actual quotas, after the first return and any common rise and before the final cap. After r additional returns the geometry is h=13+4r. Final shift from g=5 is 8+4r. Old L1 lands at L(h−4), old L4 at L(h−1), H4 at H(h−1), and L5,L6 at Lh,L(h+1). Reserve H1 reaches H(h−4) and reserve L7 reaches L(h+2). The cap places L3 at the left exterior and H3 at the actual left singleton. Complete free pairs lie at unreserved offsets, entirely on their chosen side. Thus the two forced left pairs and the forced right pair are distinct. All left and right counts are as in D241's exact marking.

Apply the D241 final left-exterior identity insertion to reach odd p and keep the right exterior t unchanged. The two complete terminal palettes give the disjoint labels [h+3,m−h] and differences [h,m−h−3]. The folded skeleton occupies its actual complementary bands and differences [1,h−1]∪[m−h−2,m]. The literal original exchanges just the exterior weights 3 and m−h+1, and reversal moves section s to 3−s with the exact original branch and terminal indices. Every counted old row and both exact defining indices stay at their actual parent at each stage. The packet log is finite and each named splice or rise has finite extent. This proves a compatible supplier for the stated h*=13 physical domain and for admitted D236 reductions into it.

D243 already supplies ordinary adjacent-odd gracefulness and a separate wider two-component menu. D251 supplies an arbitrary g=6 physical source under its adaptive alternatives; D255's complete h*=12 method does not cross the residue. D256–D258 use a size-seven terminal route, with D258 covering all two-level h*=13 profiles. D259 instead restores one more width-four packet and returns to the known D244 terminal cap, leaving a smaller but conditional core obligation. An exact ordinary route could bypass the core constraint entirely. No claim of ordinary-family novelty beyond these comparisons, general g=5 coverage, universal h*=13 supply or new physical exclusion is made.
