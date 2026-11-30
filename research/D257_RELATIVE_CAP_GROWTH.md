# D257 relative cap growth and adaptive physical supply

## Returning interface and relative lift

Use D256's size-seven cap and its actual reflected alphabets
I_L=[0,n−1]∪{n+2}, W_L=[0,n−8]∪{n−6}, I_U=[−6,n−6], W_U=[−6,n+1].
The uniform splice boundaries are 0≤c≤n−7. At host L_k or H_k use shift s=3−k or s=6−k respectively. A row takes x to lower x+s or upper x−s, with matching tags for a low host and opposite tags for a high. Six cap pairs have offsets 1,2,4,5,6,7. H3 is the actual left single and L3 the left flank at seed quota one. Keep both designated inherited replacement indices at L10/L11.

Let u be the actual H3 quota and v the minimum of the twelve paired quotas q_i. If u≤v, supply H3=1 and b_i=q_i−v+1. In menus fixing H1=1, assign an actual paired minimum to H1 in its own whole pair. The D256 G=12 shell repeated (v−u)/2 times adds v−u to exactly the paired roles. The common G=13 shell repeated (u−1)/2 times adds u−1 to all thirteen interiors. These increments give q_i and u exactly and need no mark at H1 or H3. For u>v, supply H3=u−v+1 and the same b_i, then use only the common shell (v−1)/2 times. L3 and both inherited terminal identities stay unchanged.

## Exact frontier transport and excursions

At a uniform cut c let W_<c and W_≥c partition the actual tagged output resources. At Σ_s with s>0 the earlier rows use exactly (W_<c minus P)∪S, where P is the free upper interval [c−s,c−1] and S the scheduled lower interval [c,c+s−1]. Exchange tags for s<0, and use empty sets at zero. Increasing n by d at this cut retains all earlier coordinates, inserts both lanes at c,…,c+d−1 and translates the old coordinates at or above c by d. This holds also at the first suffix boundary, because every isolated slot then translates with the suffix.

A d-column walk must fill both input lanes once, use distinct available outputs and return to the same relative frontier. Keep the earlier rows literally. Their coordinates and the inserted rows then occupy all new outputs before c+d except P+d, together with the scheduled S+d. The translated old suffix uses P+d and the translated old suffix palette minus S+d. These are precisely the available outputs. Shift both coordinates of each original suffix row, including a past output of a crossing row. Thus both palettes close, all reflected host equations survive, old earlier marks stay, later ones translate, and the starting mark persists at both ends. When their coordinates move, replacement rows retain their actual parents and designated terminal indices. Every repetition uses actual, finite, disjoint resources.

In the positive four-column 2↔4 excursion, in coordinates relative to the cut, use LL L1 and UL H2 at x=0,1, targeting respectively (2,4) and (3,5) in the lower lane. The midpoint scheduled lower interval is [2,5] and the free upper interval is [−2,1], exactly Σ4. Next use UU L1 and LU H2 at x=2,3, targeting respectively (0,−2) and (1,−1) in the upper lane. The terminal scheduled lower interval is [4,5], with free upper [2,3], returning Σ2. The first future slots beyond the band come from the two translated scheduled slots; the two earliest upper uses are precisely supplied by the incoming free slots. L1 and H2 each gain four.

For a negative loop at Σ0 and k=1,2,3,4, at j=0,…,k−1 use LU H6(j,j) and UU L_(3+k)(j,j+k), consuming exactly upper [0,2k−1]. The midpoint has future upper [k,2k−1] scheduled and lower [0,k−1] free, exactly Σ_(−k). At x=k+j use UL H6(x,x) and LL L_(3+k)(x,j), consuming exactly lower [0,2k−1]. This returns Σ0, gains 2k at each host and uses only the new columns.

The D252 adjacent-state step uses one low and one high at the two consecutive offsets. Increasing the nonnegative state uses both lower targets at those shifts, removes the due slot and extends the future lower interval. Decreasing it uses the two oldest free upper outputs at the two negative shifts. The nonpositive step exchanges tags and signs. The reciprocal step adds two rows at each host. Nested walks preserve every outer return, so these local claims also cover the actual inventories at all intermediate cuts.

## Menus A and B with independently growable demands

**Menu A.** Start from D256 PAIR_FIVE, H4=5 and Σ2. For k=1,2 use no excursion; for k=3,4 visit 1; for k=5 visit 0; for k=6,7 visit −1; for k=8 visit −2; then close the walk. Use L1/H5, L2/H6, L4/H6 and L5/H7 on the successive edges. For k=2,4,7 add one pump at L1,L2,H7 respectively from the marks at 2,1,−1. Each k starts afresh, since accumulating these optional pumps and then extending the walk could exceed five. The exact supports are the first k hosts of H4,L1,H5,L2,H6,L4,H7,L5. Every selected seed quota is three or five, and its exact mark occurs. H6 reaches five when used on two edges. Thus every selected odd demand at least five grows independently and all nonselected demands, including H1/H3, remain unit.

When u>v and k≥2, use the additional 2↔3 walk LL L1(0,2), UL H3(0,3), UU L1(1,−1), LU H3(1,−2). It returns Σ2, visits Σ3, raises H3 to three, and raises L1 from three to five without enlarging the support. Pump H3 to u−v+1 and use the common shell as above. The single-elevation seed retains its u≤v premise within Menu A; a physical selection can place that sole elevation outside the cap.

**Menu B.** After 2↔4, nest 2↔1 with L2/H4 around 1↔0 with L2/H6. Insert all four negative loops at Σ0. Thresholds in pair offset order are

| Offset | Low | High |
| ---: | ---: | ---: |
| 1 | 5 | 1 |
| 2 | 5 | 5 |
| 4 | 3 | 7 |
| 5 | 5 | 1 |
| 6 | 7 | 23 |
| 7 | 9 | 1 |

H6 gains 2+2(1+2+3+4)=22. The states 2,4,1,0,−1,−2,−3,−4 include the offset of every paired role except H1, so even the remaining units H5/H7 can be independently grown. H1 stays fixed at a paired minimum. With u≤v use H3=1. With u>v the same 2↔3 spur raises the L1 threshold to seven and gives H3=3 with its independent pump. These are threshold menus, with arbitrary repetition only at the actual proved states.

## Literal selective shells without marks

Let a projected permutation of both coordinates on [0,G−1] use distinct selected paired hosts and satisfy y−x=3−k at L_k or x+y=G−1−k at H_k. At size n increase to n+G and translate every old raw tagged row by G. The fresh lower block is [0,G−1] and the fresh upper offset block is [U,U+G−1], U=2n+G. Duplicate lows into both matching blocks and highs into both opposite blocks. The high sum is then F+U+G−1−k=F+2(n+G)−1−k. Both lanes of both alphabets fill exactly. Each selected host gains two; H3, L3 and the inherited replacement counts and indices persist. This works at arbitrary width and from an unmarked seed. Old reflected cuts translate by G.

The all-unit cap is D256. For one triple delete UL H4(−1,1) and LU H4(0,−2) from PAIR_FIVE and shift every remaining row with original input ≥0 by −1 in both coordinates. The retained early U outputs are [−6,−3]; suffix U outputs [−1,10] translate to [−2,9]. Lower output 1 is removed, lower 0 remains, and lower 3 becomes 2. Old U input 0 becomes −1, filling the removed input. Lower inputs become [0,7]∪{10} and upper [−6,2]. Both palettes, the inherited replacements and all other quotas are exact at n=8.

Let T(a) be L2(a,a+1),L4(a+1,a). Let C(a) be L1(a,a+2),L2(a+2,a+3),L5(a+3,a+1),L4(a+1,a). They are the stated low two- and four-cycles. The following are literal projected permutations.

| G | Rows |
| ---: | --- |
| 2 | T(0) |
| 3 | H2(0,0), T(1) |
| 4 | C(0) |
| 5 | H4(0,0), C(1) |
| 6 | H5(0,0), H1(2,2), L1(1,3), L5(3,1), T(4) |
| 7 | H6(0,0), H4(1,1), H2(2,2), C(3) |
| 8 | H1(0,6), H4(1,2), L5(2,0), L2(3,4), L6(4,1), L1(5,7), L4(6,5), L7(7,3) |

For G≤7 the fixed high coordinates complement the displayed low cycles/swaps and satisfy twice the coordinate equals G−1−k. For G=8 the ordered output list is 6,2,0,4,1,7,5,3 and the high sums are 6 and 3. All shifts and both permutations follow. Applying once to D256 UNIT gives exact n=7+G with G triples, solving all seven requested systems. Repetition raises the same support by any common even gap. The shell works also on the independent D256 H3 ray, so the selected pair counts need no growth marks and H3 is independently arbitrary. The G=12 paired baseline shell handles uniform higher quotas.

D255's retained projected operand 617-24 at G=6 also transfers. It uses L1(3,5),L2(2,3),L4(5,4),H1(4,0),H2(1,2),H4(0,1). Both coordinates permute 0,…,5, with high sums 4,3,1 and low shifts 2,1,−1. It elevates three complete pairs. Its *projected rows* transfer, with the size-seven reflected conversion above.

## Exact physical matching

Given actual cap H3 and the remaining paired names, choose a mask of r whole left pairs. The ordered pair-elevation vectors (offsets 1,2,4,5,6,7) for Menu A k=1,…,8 are 001000,101000,101100,111100,111110,112110,112111,112211. The seven G=2,…,8 selective shell vectors are 011000,021000,111100,112100,211200,122110,212111. The complete-pair G=6 is 222000. The required left elevated count must be the sum at the selected pair positions. This is necessary and sufficient for the displayed supports: assign actual elevated and base names to their matching slots on their own sides. For Menu B first assign a paired minimum to H1 on its own side. Then sort remaining thresholds and actual relative quotas **separately on each side** for a fixed mask. Coordinatewise dominance is necessary by rank counting and sufficient by sorted assignment. This test never splits a real whole pair or moves an original name across the spine.

## Two left names and 21 rights

Place the smaller actual left quota at H3 and the other at core L2. All paired cap demands are right. If the 21 right names share minimum v outside at most eight elevations at least v+4, choose nine base names for the three free core pairs and right singles. D248 and D249 common free growth supply that named core. Menu A applies for u≤v, with the spur for u>v and at least two elevations. For a sole elevation, put it among the three right core singles, choose six free core names at v, and use uniform cap pairs with the D256 H3 ray. This proves the sparse result for arbitrary odd left quotas and flanks.

If the right names take two levels v<w, write E for their count at w. For 4≤E≤8 choose nine lower core names. For E=9 choose nine upper names. For E=10 choose six upper free names and two upper plus one lower right core single, leaving two elevations in the cap. For 11≤E≤17 choose nine upper names, leaving E−9. For E≤3 or E≥18 place all names of the rarer level among the three right core singles and choose six free names from the other level. The needed cores have homogeneous free demands and arbitrary singleton and exterior quota by D248/D249. Every nonuniform cap uses a width G=2,…,8 projected shell repeated (w−v)/2 times. Every uniform cap uses its own paired baseline. The H3 ray and baseline shells give any left quotas including u>v. This covers every odd two-level right set, adjacent or wider, without relying on a one-elevated higher-H3 seed.

If all 21 rights have pairwise gaps at least four, the relative sorted demands of any twelve paired cap names are at least 1,5,9,…,45. D251 may choose the core at a legal reduced split by withholding actual pairs. Alternatively choose its nine smallest right names first. At least seven of the nine are ≥9, so use six such names in the three free core pairs for D251's guarded bank, and assign the other three to the arbitrary compulsory roles. The sorted Menu B thresholds are 1,1,1,3,5,5,5,5,7,7,9,23, or 1,1,1,3,5,5,5,7,7,7,9,23 with the H3 spur. Both lists are dominated by the spacing lower bounds. Assign a smallest paired name to H1 and use the actual sorted assignment for all other paired names. This proves the spaced result without a restriction on the left quotas.

## All splits in one adjacent-odd alphabet

Suppose all 23 actual interior quotas belong to {v,v+2}, with arbitrary odd flanks. Let C_L=(ℓ−2)/2 and C_R=(j−3)/2, sum nine. First select six actual cap pairs inside the side capacities. If either level supplies six homogeneous same-side pairs, use it as the uniform cap pair baseline. This holds when the other level has ≤5 names: at least eighteen names give at least eight pairs before capping, and capping loses at most one on each side.

Otherwise both levels have at least six names. To choose six cap names at one level, the possible left count lies in [max(0,6−R),min(6,L)] for the level's actual counts L,R. The sum of the two integer intervals must meet the capacity interval [max(0,12−2C_R),min(12,2C_L)]. If the minimum donation on one side exceeds its capacity, the opposite side cannot be deficient below six at both levels: if it were, its excess bound would require 12−(2C_opp+d)>18−2C_opp with d=2 or 3, impossible. If it is deficient at exactly one level, writing C for the donating side's capacity, the excess requires 6−R_def>2C and hence C≤2. The opposite side's other level has at least 2(9−C)+d−(5−2C)=13+d names. With capacity at least seven, it already supplies six homogeneous pairs, contrary to the case assumption. The other capacity bound is symmetric.

The capacity interval has even endpoints. If its intersection with the sum interval contains no even integer, both donation intervals must be singletons with odd sum. For a level of total >6, a singleton means all such names are on one side, contributing 0 or 6 to the left. If both totals are >6 the sum is even. Otherwise the other level has 17 names on one side and supplies the homogeneous cap. Thus there is an even allocation.

For r left pairs and x left highs its feasible range is max(0,6−2(6−r))≤x≤min(6,2r). The mixed G=6 pair multiset 0,0,1,1,2,2 gives sums for r=0,…,6 of 0; 0…2; 0…4; 1…5; 2…6; 4…6; 6. Adjacent sorted subset moves from the smallest to the largest sum change it by at most one, so no intermediate integer is skipped. The only missing geometric extremes r=3,x=0,6 use the G=6 complete-pair operand instead. Match actual names by level and side and place one remaining left name at H3. The remaining side capacities for core pairs sum to three. Choose those three actual core pairs on their own sides, then D250 supplies their exact demands in the common adjacent alphabet with arbitrary actual compulsory and exterior demands. This proves the theorem at every split. A general heterogeneous wider gap away from the two-left-name case does not follow.

## Exact named reconstruction and residual scope

Each construction reserves a real g=6 returning core with three whole pairs, one left and three right singles, and the actual right exterior. Temporarily withhold any three of the already selected cap pairs to meet the h=10 side geometry. Restore a D236 log before the size-seven cap, preserving actual parents and indices, then shift inherited offsets by seven. The exact L10/L11 replacements restore both designated indices. The translated old rows and the cap fill disjoint portions of each raw palette. D241 gives the skeleton and terminal label/difference bands, actual exterior exchange, literal reversal, and independent left flank growth. Every local increase and restored group is finite. Thus the stated kernels extend by D236 to larger registered h≡13 mod 4 whose reductions lie in the proved domains. Universal h*=13 and the standalone dense whole types remain separate. No D256 capped disposition is changed.
