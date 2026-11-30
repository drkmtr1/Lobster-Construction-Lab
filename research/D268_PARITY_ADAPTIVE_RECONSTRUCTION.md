# D268 — Parity-adaptive skeleton and exact reconstruction

**Pending Director review.** For the D241 complementary-pair exchange skeleton, necessary parity admits an actual named placement except for two explicitly described classes. A second skeleton with individually preserved exterior weights admits parity for both. This makes parity admission unconditional in the union of the two architectures. It does not supply terminal allocations in the union. An independent ordinary construction solves the four hard controls and all registered splits with unit interiors and two quota-two flanks. Exact D267 packet transport also works at all four exchange topologies below when the independent core and cap are supplied.

## 1. Exchange skeleton and actual side assignments

Take even ℓ≥2, odd j≥3 and ℓ+j=2h−3, with all quotas positive and h≥10. Use D217's fold on the same named vertices, changing only the two exterior attachment edges. Write F for the total number of terminals and m=2h+2+F. Roots s:1,s:2 have labels 0,m. For marks x<y, d=y−x and b=x+y in {h,h+1,h+2}, take x,d,y distinct in [1,h−1]. Put the complementary pairs x,d wholly at the left root and pair y wholly at the right root. Assign

```text
exterior centers   x, y
spine ends         m−d, b
left compulsory    H_x, L_d
right compulsory   H_y, and the two unpaired L_k in {h,h+1,h+2} minus b
```

There are C_L=(ℓ−2)/2 and C_R=(j−3)/2 remaining whole pairs for actual interiors, summing to h−4. Any orientations of those physical pairs and any matching of the compulsory names are permitted as exact side assignments. The pair contributions are {k,m−k}, independent of the side. All three unpaired low slots are on the right including the spine end. Together with the middle spine edge this gives the folded spectrum [1,h−1] and [m−h−2,m]. Skeleton vertices consume the two roots and [1,h+2] and [m−h+1,m−1]. The folded exterior differences x,m−y become m−d−x=m−y and b−y=x. All labels and all other endpoint differences are unchanged. The remaining terminal labels are h+3+i and differences h+w, each with coordinate range [0,F−1]. Absolute differences give w−i=3−k on L_k, i+w=F−1−k on H_k. The reserves are H_d,L_b. Actual branch and terminal indices are unchanged by folding, exact reconstruction or literal section reversal.

## 2. Exact necessary parity classification

Let e be the count of even demands, e_L the count among low roles, e_H=e−e_L, and K the sum of their offsets. F≡1−e. Equality of the input and output sums modulo two gives

```text
sum over L of q(3−k) + sum over H of q(F−1−k) ≡ 0.
```

The unit-role contribution when F is odd is zero. The paired contributions from 1 through h−1 are h−1 modulo two, and the three extra low constants sum to 9−(3h+3)≡h. Removing L_b subtracts 1−b and removing H_d subtracts d, with subtraction equivalent to addition modulo two. Hence the full parity is (h−1)+h+(1−b)+d≡d+b=0. For even e, replacing the even-host contributions subtracts e_L−K, giving K≡e_L. For odd e, the change of F adds h−2−e_H from the odd high hosts. The resulting condition is K≡h−1.

Equivalently let E be the sum of the actual labels at even-quota centers, and C the sum of all nonroot skeleton labels. Necessarily E≡C. The terminal-label interval is the terminal-difference interval translated by three, so their aggregate sums differ by 3F≡F. Reducing the actual absolute differences modulo two gives sum of q times center labels ≡F. The spine ends sum to m modulo two because d+b=2y. The sum over all active center labels is C−m modulo two, and m≡F. This yields E≡C. Here C≡(h−1)m+3(h+1), recovering the two formulas.

On a physical side with n_s names, a_s even quotas and α_s odd-labeled interior slots, the possible counts of even quotas on odd labels are exactly the integer interval

```text
[ max(0,a_s−n_s+α_s), min(a_s,α_s) ].
```

To realize a chosen count, independently fill that many odd slots and the remaining even-demand places, then fill the unused slots with the actual odd-quota names. Hence if a side has both demand parities and both label parities, either parity of E can be obtained. When m is odd, the left compulsory H_x,L_d have opposite parities iff y is even. When m is even they have opposite parities iff y is odd. At either end choice b=h or h+2 the two free unpaired right slots already have opposite parity. Use x=2,b=h or x=3,b=h+2, whose y parities are opposite for each h. Thus any mixed interior side can be used, even at its minimum capacity, with the flank names fixed.

For homogeneous parities on each interior side write A,B for the indicators that all left or all right interiors are even, and P,T for the even indicators of the flanks. Then

```text
e ≡ B+P+T
K ≡ (A+T)y+(B+P)x+B(h+1)
e_L ≡ A(C_L+1)+B(C_R+2)+P+T.
```

The first equality uses the actual side lengths. Whole pairs contribute zero to K and one low per pair to e_L. The compulsory offsets sum to y on the left and to h+1+x modulo two on the right. All four parity combinations (x,y) occur among (x,b−h)=(2,0),(2,1),(3,1),(3,2). Consequently any nonzero coefficient in K can be set as required. If both vanish, P=B and T=A, so e≡A. When A=0 and B=0 this is all odd and admissible. When A=0 and B=1, solvability requires C_L even. When A=1 and B=1 this is all even and admissible. When A=1 and B=0 solvability requires h odd. Therefore the exact restricted failures for this menu are:

- Left interiors odd, right interiors even, left flank even, right flank odd, and C_L odd.
- Left interiors even, right interiors odd, left flank odd, right flank even, and h even.

These obstructions are unchanged if the exterior exchange uses arbitrary signs while keeping the same extreme roots, whole complementary pairs and all three unpaired lows on the right. Write c_L,c_R for flank labels and u_L,u_R for spine-end labels. Exchange implies u_L+c_L≡m+c_R and u_R+c_R≡c_L, independently of the signs. In the first exception, the right paired slots and the three unpaired lows contribute (C_R+1)m+(h+1) modulo two. Removing u_R,c_R and adding the even left flank cancels c_L, leaving E≡C_R+h≡1, while C≡0. In the second, left paired slots contribute (C_L+2)m≡0. Removing u_L,c_L and adding the even right flank gives E≡0, while C≡1. Thus it is the band/side and exchange architecture that causes these failures. The alternative below changes a substantive hypothesis.

For odd h and unit interiors, the two stated original adverse flank patterns fail at x=3,y=h−1. Both pass at x=2,y=h−1. This is a statement about the parity equation, not an allocation certificate. Magnitudes other than parity do not enter this admission result.

## 3. Exact second marking for both parity obstructions

Use D222's imbalance-one bands: pairs 1 through h, with one unpaired low h+1 on the right. Put both roots at 0,m with

```text
left flank 1, s:0=2, right flank m−4, s:3=m−8.
```

Pairs 1,2 are wholly left and 4,8 wholly right. The paired partners of the two left reserves/exteriors consume the two left compulsory interiors. The right partners and the unpaired low consume exactly three right compulsory interiors. Pair capacities are again C_L,C_R. The exterior differences keep their individual values 1,4 on the literal original. Complete skeleton labels consume [1,h+1],[m−h,m−1] and the roots. Its differences are [1,h] and [m−h−1,m]. The remaining labels are h+2+i and differences h+1+w. Lows require w−i=1−k and highs i+w=F−1−k. Here C≡hm+h+1 and the two spine ends still sum to m modulo two. Therefore E≡C by the same exact parity argument.

In the first exception, m is odd. The right even interiors have label sum congruent to (C_R+2)m+(h+1) after deleting spine and flank labels whose sum is even. Adding the left even flank of label 1 gives E≡C_R+h≡1 when C_L is odd, and C≡1. In the second exception, m is even and h is even. The even left interiors have label sum congruent to 1 after deleting spine label 2 and flank label 1 from the left paired slots of even total. The even right flank contributes zero. Then E≡1≡C. Together the two skeletons admit all named parity counts, including both flank parities at every reduced height. This gives exact second-band partitions and parity admission only. Its different low intercept does not inherit D267's packet table by assertion.

## 4. Returning compatibility in the exchange architecture

Let a=h_*−6 for h_* in {10,11,12,13}. For any of the four marks in §2, use an independent incoming g=6 allocation with reserves H_(6+b−h_*−2x), L_(6+b−h_*), and inherited right exterior at L_(6+b−h_*−x). These are numerical offsets and require no valid physical marking at g=6. Use both designated S2 rows. The four reserve/exterior types (d_0,y_0,b_0) are (2,4,6),(3,5,7),(1,4,7),(2,5,8). The literal unit sources in the implementation have full palettes of width eleven and the two exact anchors; when y_0=4 its physical right-exterior terminal can itself be the L4 designation.

During a return of size four move all old role offsets by four. For q_i fresh terminal demands of total 2n, move each nonanchor row by (n,n−4) and reintroduce the old two index-zero names via L7,L8. This preserves each low equation after the shift and adds precisely 2n−4 to each old high sum. The four residual tagged inventories of D267 depend on old F and n alone. The source reserves and old right exterior all move by four, with no collision with the eight fresh roles. Fresh pairs are wholly assigned to the actual sides in the restoration log. With a final cap of width a, shift those inherited offsets and all old rows by a and (n,n−a), respectively, replacing just the two designated terminals at L_(a+3),L_(a+4). The new flank L_x and its compulsory partner H_x lie within the fresh cap. Final marks satisfy y→y+4,d→d+4,b→b+4 with x fixed for every additional restored four-pair group. Thus x,d,y are distinct, b belongs to the right three-slot band, and the first-stage reserve and singleton maps are exactly those of §1. Every added group raises the pair capacity by its actual counts, without changing either flank name. Independent odd caps with a matched actual demand vector use the retained raw equations; choosing L_x instead of L3 as the flank is harmless for a unit cap, but does not carry a nonunit cap supply by renaming.

For unit cap and initial source demands this construction admits any D267 restoration log of independently supplied packets assigned to the new actual pair slots. It works for each listed topology, with an independently supplied unit cap of the indicated width. A separate shorter incoming seed for h*=13 with x=2,b=h+1 is the following g=5 numerical source.

```text
L1 (4,6) L2 (3,4) L3 (8,8) L4 (2,1) L5 (7,5) L7 (6,2)
H1 (0,7) H3 (5,0) H4 (1,3)
```

It omits H2 and L6, has both permutations [0,8], and admits thresholds I=3,W=2 with low rows on matching sides and highs crossing. Insert a gap of any integer length G≥0, translating inputs at or above I and outputs at or above W by G. Old lows shift both endpoints or neither, old highs exactly one. Fill the gaps with L4 rows (3+e,2+e) for 0≤e<G. This independently supplies every positive right exterior at the same parent, including both parities, while L4 index zero remains at (2,1) and the top L3 designation moves to the new maximum. Follow by any independently supplied width-four return, including D267 even packets, then the unit cap. h=13 and x=2,y=12,d=10,b=14. Additional admitted logs give the same exact domain at h+4r. Assign the fixed core and cap pairs to their actual named sides, leaving each packet's four sides as recorded. At width nine the D267 positive vacancy proof still holds. If a designation is on the exterior itself, its one displaced terminal receives the replacement row and all other exterior terminal indices carry normally.

A raw skew with every low matching and high crossing satisfies W=I+H−2a_H, where H is the total high quota and a_H the high-input prefix count. This follows by comparing the input and weight prefix counts. In the unit g=6 types with y_0=4, H=4, so the required W−I=−1 for right-exterior growth cannot occur in that sufficient skew architecture. The seeds, cap, and exact return remain valid. No ordinary or other growth interface is excluded.

### Independent exterior suppliers at g=6

For (x,b−h_*)=(2,1), use

```text
L1 (4,6) L2 (7,8) L3 (10,10) L4 (2,1) L5 (5,3) L6 (8,5) L8 (9,4)
H1 (0,9) H2 (1,7) H4 (6,0) H5 (3,2)
```

Both permutations are [0,10] and the literal right L5 skew is (I,W)=(4,2). Grow its right exterior by any positive or zero gap length as above. In the standard (3,2) topology the D241 g=6 seed uses (5,3) for arbitrary positive right quota, even or odd. Both statements transfer through any matching cap width in {4,5,6,7} with unit cap, or with independently supplied cap carrying the actual flank demanded there. The alternate skew sum is F−5, so an even reflection gap of width 2n consists of H5 rows: the raw sum is I+W+2n−1=F+2n−1−5. To convert pairs to low offset k, exchange the outputs of lower-half input e and upper-half input 2n−1−f with e−f=k−5. If the requested number of conversions is A and n=A+D, the sorted-shift construction f_j=max(0,−min r)+j, e_j=f_j+r_j fits whenever D≥max(0,−min r)+max(0,max r). Both lists strictly increase and lie between zero and A−1 plus the right-hand side of the guard. With no conversions the guard is vacuous. The shifts are within [−4,3], so final H5≥15 is sufficient to raise the other low demands independently in steps of two, leaving H1,H2,H4 unit. The conversions remain on their own threshold sides, the renewed skew shifts both thresholds by n, and the old anchors remain outside the gap. This establishes an independent heterogeneous returning subdomain, with the same actual side assignments and independently supplied cap premise.

The other two g=6 types have an elementary odd exterior ray without a global skew. Let t be positive odd and M=t+9. Assign all ordinary default inputs to L4 with output i−1, put the designated L4 row at (2,1), and end the exceptional path at L3=(M,M). On all other exceptional path and cyclic edges from i to i' put output i'−1; a low host k then requires i'=i+4−k, a high requires i'=M+1−k−i. Use the following literal path and cycles (subscripts are the inputs).

```text
(2,0):
H5_0 → L1_(M−4) → L5_(M−1) → L2_(M−2) → L3_M
H3_x → L8_(M−2−x) → H4_(M−6−x) → L7_(x+3) → H3_x
H1_(M/2) → H1_(M/2),  x=3 if M=14, otherwise x=1

(3,1):
H2_0 → L8_(M−1) → H5_(M−5) → H3_1 → L1_(M−3) → L3_M
H4_(M/2−2) → L5_(M/2−1) → H4_(M/2−2)
L2_y → L6_(y+2) → L2_y,  y=6 at M=10,12; y=8 at M=14; y=3 at M≥16
```

Each edge satisfies its stated recurrence. For (2,0) at M≥16 the cycle positions 1,4,M−7,M−3 are distinct from the path, and M/2 meets neither set; the only collision M−7=M/2 would require M=14. At M=10,12,14 the exact substituted sets are separately distinct. For (3,1) at M≥16 the free cycle 3,5 lies below the fixed pair starting at M/2−2, and the fixed pair and free cycle avoid 0,1,M−5,M−3,M−1,M. The three exceptional small widths use the stated y. In both rays all exceptional inputs avoid 2, the only input zero is the path start, and the only boundary output M belongs to the terminal L3. All other exceptional outputs are the shifted noninitial path inputs and all cycle inputs, each once. Hence the default rows supply the exact complement, with t rows at L4. The inherited exterior index zero remains literal. With all other demands unit, even t is impossible in these two *numerical* g=6 topologies already modulo two: the moment equation (sum_L q(3-k)+sum_H q(M-k)equiv0) evaluates to 1+t in either type (the high count is four). Thus the odd ray gives the exact exterior range for this unit-other interface, rather than merely a cut restriction.

## 5. Exact ordinary bypass for the adverse controls

With unit interiors, the unit-flank original has a perfect matching consisting of the two outer spine edges and each branch center's terminal-zero edge. Contract these pairs. The contree is a double star on 2h+1 nodes with leaf counts ℓ+1,j+1. For a double star with r,s leaves, take its hubs at s,r+s+1, leaves at the first hub from s+1 through r+s and at the second hub from 0 through s−1. This exhausts the labels and partitions the weights into [1,r], {r+1}, [r+2,r+s+1]. Choose the second hub on the side of any nominated center and assign that pendant contree vertex zero. For any graceful contree labeling z, give each matched pair labels 2z and M−2z with M=2(2h+1)−1. Across every nonmatching edge choose endpoints of the same parity, propagating from a freely chosen orientation at one pair along the contree tree. The even differences are twice the contree spectrum. The matched weights |4z−M| are distinct odd weights, since equality with opposite signs would require 4(z+z')=2M, impossible for odd M. Choose the nominated actual center to have label zero and append as many new terminals as needed at successive fresh maximum labels. These give precisely the successive missing differences. This supplies the (2,1) controls, in an ordinary unbounded one-enlargement domain already implicit in D222's matched-source argument.

For two quota-two flanks, add one unmatched terminal at each. Let k=2h+1 and m=2k+1=4h+3. Take q=h−1, a=2q=2h−2, c=m−3q=h+6, H=2h. First construct a graceful auxiliary on labels [0,k]. Put the hub of the smaller branch-count side at H and the other at zero. Keep all leaf labels attached to zero except the smaller side's A=min(ℓ+1,j+1) labels, which form a reflection-invariant subset of [1,H−1] under z→H−z, contain a and omit q,c. The omitted labels and their mates block exactly the two disjoint orbits {h−1,h+1},{h−6,h+6}. They miss {2,2h−2} and the midpoint h for all h≥10. There are h−3 whole orbits available, enough for floor(A/2) with the orbit at a included. Use midpoint h iff A is odd. Assign a to the small-side flank, c to the other flank. All auxiliary labels are exhausted, initially with q a leaf at zero. The reflected set contributes its own weight set, all other weights equal their labels. Move q from zero to the vertex a=2q. Its weight stays q. The auxiliary now contains the genuine contree and the even unmatched edge to q.

Expand each genuine contracted pair z≠q to complementary labels 2z and m−2z. Give the physical spine ends even labels, the inner roots odd labels, flank centers even labels and interior centers odd labels. Give each terminal-zero mate the opposite parity. On genuine nonmatching edges the endpoints have the same parity. Put even label 2q at the small-side unmatched terminal and odd label m−2q at the other. This is a bijection onto [0,m]. Genuine nonmatching differences together with the even unmatched edge partition all even weights because they are twice the auxiliary spectrum. Every matched edge gives |4z−m| and the other unmatched terminal gives |m−2q−2c|=|4q−m|. As before the absolute values over all z in [0,k] are precisely the odd weights. All original endpoints, including the two actual extra terminals, were used. Physical reversal conjugates the same labeling. This supplies every registered split at every h≥10 with unit interiors and two quota-two flanks, uniformly. It is an exact ordinary construction with no prescribed D268 folded marks or packet interface.

## 6. Coverage, compatibility and generalization exit

The four hard originals have exact symbolic supplies and require no numerical discovery. Their matching all-odd controls and the alternate S2 return control distinguish ordinary supply from the stronger interface. Section 2 removes parity as a general obstruction for most placements; §3 eliminates the remaining parity failures only at the admission layer. Section 4 makes preservation of actual names and index-zero designations an independent algebraic statement. A compatible ordinary supplier such as §5 cannot be consumed by §4 unless a separate reconstruction establishes that interface.

The general bridge is now explicit: D267 reduces all registered positive-quota multiplicities to four heights; solve joint terminal supply at a parity-admitted exchange marking and an independently compatible cap, or provide an exact reconstruction that absorbs the actual removal log. For the two exceptional parity-count classes, a changed skeleton (or a different exact architecture) is necessary within the stated exchange menu. The second skeleton resolves the parity equation but needs its own terminal supply and return or exact back-translation. The all-unit control result does not establish arbitrary two-flank or mixed-interior magnitudes. Even all-even ordinary supply in D221 does not imply those mixed compatible cores. Literature transfer and matching theorems keep their exact input and marking restrictions. The D268 bounded exit is the symbolic resolution of the four gate originals and exact identification of the general interface and exceptions. A further isolated numerical witness would not bridge general simultaneous magnitude supply or show compatibility at the exceptional count classes. Those are the remaining theorem-level tasks, not a list of authorized successor searches.

The strategic disposition is to retain the exchange architecture as a consumer where its parity and independently supplied inputs permit it, and to consider a different terminal partition or an ordinary reconstruction for the two excluded count classes. D266 completed the odd physical theorem, D267 supplied the parity-specific packet and multiplicity reduction, and D268 reassesses the intervening skeleton itself. Repeating fixed-flank terminal targets would leave the same structural implication unproved.

These statements concern the registered four-section geometry, positive quotas, one exterior branch per end, and the indicated ℓ,j minima and parities. They retain the larger gaps for arbitrary finite lobsters: other multiplicities/geometries, zero quotas/direct leaves, empty sections, and arbitrary spine words. No ordinary nongracefulness is inferred from a restricted parity or skew failure.
