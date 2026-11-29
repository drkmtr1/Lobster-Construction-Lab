# D247 — Shared high reservoir and compulsory-single magnitude reduction

**Proved.** The g=6 core supplies independently arbitrary positive odd L2, H5 and L5 with every other host unit and both exact S2 anchors. It also supplies all three arbitrary right singles with L2 and the six free hosts unit, after assigning the largest right quota to H5. With those free hosts unit, the remaining four-single obligation reduces to L2≤65 and every right single≤9. General bounded-free supply remains open.

## 1. Shared H5 reservoir and exact exchange

Use the raw equations on [0,F−1]: low Lk has w−i=3−k, and high Hk has i+w=F−1−k. The exact S2 anchors are L4(2,1) and L3(F−1,F−1). A shared cut has low rows with equal threshold signs, high rows with opposite signs, and W−I=−2, I+W=F−5. Consequently I=(F−3)/2 and W=(F−7)/2; at F≥11 the lower anchor lies below both thresholds and the upper anchor at or above both. The D246 unit source has (I,W)=(4,2).

For nonnegative desired even low increases 2a_k and H5 increase 2D, let A=sum a_k, n=A+D and G=2n. Shift all old coordinates at or above their respective thresholds by G. The old lows shift at both ends or neither; each high shifts at exactly one end. Each palette leaves a gap of width G. In the gap set local coordinates relative to I,W, and initially take H5 reflection e→G−1−e. It has actual sum I+W+G−1=F+G−6, exactly the enlarged H5 sum.

Pair input e in the first half with G−1−f in the second half. Exchange their two reflected outputs. The rows become e→f and G−1−f→G−1−e. Both have raw weight-minus-input −2+f−e. They belong to Lk exactly when e−f=k−5. Sort the requested shifts r_j=k−5 with multiplicities a_k, j=0,…,A−1. For nonempty support set

```text
b = max(0, −min r_j)
f_j = b+j
e_j = f_j+r_j
D ≥ b+max(0,max r_j).
```

The f_j increase strictly and the e_j do also since the r_j are nondecreasing. They are nonnegative by the choice of b. Their maxima are at most b+A−1+max(0,max r_j)≤n−1. Thus the two halves give disjoint conversion pairs and exchange a permutation of the exact weights. The unconverted rows give exactly 2D additional H5 and the converted rows give exactly each prescribed low increase. If A=0 no pairs and no shift bound are required; G=0 is the identity. The two inherited anchors retain their defining coordinates at the new width.

The shared cut persists at (I+n,W+n). Old row signs remain the same. The new converted low rows are within matching half-blocks, and all remaining reflected highs use opposite halves. The displacement and shared sum follow by adding n to both thresholds. The bound is sufficient for the displayed matching, with no assertion of necessity for other exchange geometries.

From the unit seed, L5,L6,L7 have shift support in {0,1,2}, giving v=H5≥5. For L2,L5 the support is in {−3,0}, giving v≥7. For L2,L5,L6,L7 it is in {−3,0,1,2}, giving v≥11. For all seven lows it is in [−4,2], giving v≥13. If some increments vanish, use the smaller actual support. For arbitrary right singles, assign the largest actual one to H5. If it is at least five, this theorem covers the other two, and the right exterior grows independently. Below five the right singles are all binary. The independent D242 binary-interior keys with the other interior hosts unit, followed by their right exterior growth cut, give the remaining cases.

### Preservation under D227 outer addition

Given any exact shared source A and any independently supplied width-G_aux outer operand with the D227 equations, translate the cut by (G_aux,G_aux). The middle inherits every sign and both outer blocks lie on their proper sides of both cut coordinates. Matching blocks for lows and opposite blocks for highs preserve the predicate. The width increases by 2G_aux, so both the displacement and shared sum are exact. Returning S2 additionally requires the actual anchors, for example when the last operand is D246 B12. Thus on the shared unit seed one may first give all six free hosts a common even increment s≥4 by B6 copies followed by B12, or use s=0. The high free quotas then stay 1+s under the reservoir exchange, each low free quota starts at 1+s and may grow further, and all singles and exterior start at one. Apply the actual support guard to the subsequent increments. This is an additional supplied domain under those explicit base and shared-cut premises.

## 2. Exact midpoint supply for arbitrary q≥11

Put q=L2, t=L5 and v=H5, with every other g=6 host unit. The total width is F=q+t+v+8. The D246 closed ten-row prefix consumes both tags in both palettes at reflected columns 0 through 4, including both actual anchors. Its other rows are

```text
LU H4(0,4)  UL H1(1,0)
LL L1(1,3)  LL L2(3,4)  LL L5(4,2)
UU L2(2,1),(3,2),(4,3)
```

The remaining raw interval, shifted down by five in each coordinate, has width f=q+t+v−2. It needs q−4 at L2, t−1 at L5, v at H5 and one at each of L6,L7,H3. Translating by five restores the old raw high sum with the width difference ten, and both exact palette complements rejoin. A change of f here changes the raw upper coordinates of the prefix while leaving its reflected coordinates and incidence assignments fixed.

### Axis t=1

Then f=q+v−1 is odd and q≥11. At f≥13 let z=(f−1)/2. Keep the D246 special rows

```text
L7(f−1,f−5)  H5(f−6,0)  L6(z,z−3)  H3(z−4,z+1).
```

In the output coordinate p=w−1 modulo f these are the two disjoint swaps (f−1,f−6),(z,z−4). Their disjointness for f≥13 follows from z<f−6 and z−4≥0. In [0,f−7] there are (f−7)/2 distinct-index pairs summing to f−7, since f−7 is even and the central fixed point is omitted. Exclude pairs meeting z or z−4; the other special indices are outside the range. At least (f−11)/2=(q+v−12)/2 pairs remain, at least (v−1)/2. Take the first required number in increasing smaller endpoint order. Each selected pair (i,j) gives w=j+1 at i and w=i+1 at j, both H5 because i+j+1=f−6. These disjoint swaps preserve the full permutation. Default L2 then uses i→i+1 elsewhere, with no wrap because f−1 is special. The counts are v at H5 and q−4 at L2. The finite pair list terminates after its prescribed count. For f=11 precisely q=11,v=1, D246's cycle with raw rows L6(3,0), L7(10,6), H3(5,2), H5(1,4) and default L2 gives the exact exception.

### Two shared central rays

At q=11,t=3,v=1 the D246 width-13 midpoint uses H3(2,7), H5(4,3), L6(3,0), L7(12,8), L5(6,4),(7,5), and default L2 elsewhere. Its (5,3) cut has I+W=8=f−5. At q=13,t=3,v=1 take width 15:

```text
L6(3,0)  H5(4,5)  H3(5,6)
L7(14,10)  L5(6,4),(9,7).
```

Use L2(i,i+1) at the remaining inputs. Their outputs complement {0,5,6,10,4,7}. The highs sum to 9 and 11, and the low shifts are −3,−4,−2. At cut (6,4), the low rows below the input threshold give weights 1,2,3,0 below four, the highs have inputs 4,5 and weights 5,6, and all later lows give weights at least four. Thus I+W=10=f−5 and W−I=−2. In each central interval apply the D246 shared gap: use any whole reflection pairs for L5 and assign the other pairs to H5. This gives the chosen q_0 with arbitrary odd t_0≥3 and v≥1. Shared cuts here concern the independently closed midpoint, and the exact outer anchors stay in the prefix.

### Complete combination

At the closed prefix insert the D246 block of three reflected columns, using LL L2(0,1),(1,2), L5(2,0) and UU L2(1,0),(2,1), L5(0,2). Each lane consumes every slot. This adds four to q and two to t, preserves v, and translates all later reflected coordinates by three. The width grows by six and every later exceptional sum rises by six. The anchors remain fixed in reflected coordinates. This direct interval insertion does not require a conservative uniform frontier cut.

For q≥11 let q_0=11 or 13 with q≡q_0 mod four, r=(q−q_0)/4. If t≥3+2r, use the q_0 ray at t_0=t−2r with actual v, then add r blocks. Otherwise t≤1+2r, so q'=q−2(t−1)≥q_0. Use the axis at q',t=1,actual v and add (t−1)/2 blocks. All exponents are nonnegative integers, and these guards exhaust the odd demands.

## 3. Symbolic closure of the seven residual pairs

The seven pairs are (q,v)=(3,5),(5,3),(5,5),(7,3),(7,5),(9,3),(9,5). The construction below supplies their whole exterior rays, including the gate (9,5), and also gives a separate proof for other cases already supplied.

### t=1 via the adjacent old H5 row

In the D246 shared unit source the old H5 row is (I−1,W)=(3,2). Start exactly as in §1 with G=2(a+D), where a=(q−1)/2 and D=(v−1)/2≥1, keeping t=1. The ordinary translation puts that particular old H5 row at (3,2+G). Combine it with the H5-only gap. In local coordinates based at (3,2), the combined reflection is x→G−x on [0,G], including the x=0 old row. Every other old row remains unchanged after its ordinary translation. These two enlarged intervals have one additional slot in each palette from the removed image of the old row, so the remaining old rows and the combined reflection partition the full palettes.

For j=0,…,a−1 swap the weights at inputs j and G−2−j. The partner ranges from G−a−1≥a+1 to G−2, so the pairs are disjoint and fit. The local output minus input is +2 at both swapped inputs because their sum is G−2. The raw displacement is +1 since the local origins differ by −1. Assign both rows to L2. The remaining H5 count is G+1−2a=1+2D=v, with its exact high sum. Its retained original terminal may be assigned to one of those H5 rows; none changes physical parent. The affected region uses no anchor input or weight. Both anchors remain exact and all other demands, including L5=1, are unchanged. This supplies every q when t=1 and v≥3. v=1 is already D246.

### t≥3 by calibrating the retained exterior cuts

For q=3,5,7 take D246's v=t=1 sources with cuts (6,4),(7,5),(8,6), respectively. In all three W−I=−2 and I+W=F−3. For q=9 use D246's width-nine midpoint ray operand at t=1 and v=1, enclosed by the exact prefix in §2. Its central cut (4,2) becomes the raw core cut (9,7). At full F=19, the prefix H4 row (0,14) crosses early to late and the H1 row (17,0) crosses late to early; the prefix lower and upper low rows, including the anchors, obey the equal-sign rule. Thus this fourth cut has the same displacement and I+W=F−3.

On any of these four sources, first grow L5 by two alone at its raw cut, using D241. The original thresholds still give low-same and high-opposite: the new L5 rows are on or above both and all old signs persist. With new F'=F+2 one now has I+W=F'−5. The renewed shared condition permits arbitrary further even L5 and H5 growth by the reflection-pair construction, preserving both anchors. This supplies every t≥3 and every odd v for these four q values.

Together with the shared unit source for q=1 and §2 for q≥11, both paths prove complete independent q,v,t supply. In particular each of the seven residual pairs is supplied at t=1 by the adjacent-row construction and at t=3,5 and every larger odd exterior by the calibrated cut. No bounded discriminator, scientific search or release is needed.

## 4. Other compulsory singles and exact remaining bound

For k=6 or 7, put d=k−3 and insert a closed reflected block of d+1 columns between the prefix and midpoint of §2. On the lower lane use L2 i→i+1 for i=0,…,d−1 and Lk d→0. On the upper lane use L2 i→i−1 for i=1,…,d and Lk 0→d. Exact within-lane permutations and all signed equations hold. The same closed-block translation as above keeps the midpoint valid, increases F by 2(d+1), and preserves both reflected anchors. It adds 2d at L2 and two at Lk, with all other counts unchanged. Thus with target demands q_k at L6 and L7, the arbitrary q,v,t supplied by §2 yields the target whenever

```text
q' = q(L2) − 3(q_6−1) − 4(q_7−1) ≥ 11.
```

Apply (q_k−1)/2 copies of each indicated block. The L2 increase is exactly the budgeted amount. One may put the larger of the other right values at L6 to minimize this budget when their names can be lawfully interchanged. No separate growth condition is imposed at a free host.

For the unit-free interface, assign the maximum actual right singleton to H5. If this maximum is at least 11 then §1 supplies any four single demands and the exterior. Otherwise all three right quotas are at most nine. Their L2 payment in the displayed guard is at most 3·8+4·8=56, so every q≥67 satisfies it. Any unclassified unit-free case therefore has positive odd left single≤65 and right singles≤9, with the actual exterior still arbitrary odd. The actual support guard, the complete selected triple supplier, and the full right-singleton result give further exact positive domains inside these sufficient bounds. This is a magnitude reduction and no assertion of universal supply of all bounded singleton cases.

## 5. Physical scope and retained boundaries

Keep the selected actual left single for core L2 and the actual three right singles for H5,L6,L7, assigning the maximum as above when using that rule. The three unit free pairs occupy whole lawful same-side slots, and the independently selected seven cap interiors have odd left and even right count. D244 supplies their actual demands regardless of the supplied core size or the chosen growth method. The D241 shifted slots carry every core name, ordinary row and indexed terminal; the exact L3 and L4 anchor identities are inherited by the corresponding L7 and L8 cap replacement rows. An odd left exterior grows at the end without an outgoing S2 condition. Physical reversal transports all literal edges and the exterior exchange 3↔m−9 at h=10. Admitted D236 groups are restored before the cap from the independently supplied S2 kernel.

For example at any lawful h=10 split, if the only nonunit interiors are at up to three specified right branches, keep those as right singles, padding their three slots by actual unit names as needed. All core left and free demands can then be unit, so arbitrary odd right exceptions and both arbitrary odd flanks are supplied. More generally keep up to two specified left and up to three specified right exceptions, with other interiors unit. Assign one left to cap H3 and the other to core L2, padding by unit names as necessary, and put the right exceptions at the three actual right single slots. This is supplied whenever the core demands meet §1 or §4, the left core is unit, or both L6 and L7 are unit under the complete three-variable theorem. The cap left single can have arbitrary odd quota independently. In each such subfamily at h=10+4r, retain the fixed two left and three right names and both flanks while removing groups of four actual unit pairs within the available side capacities until h=10. The accepted P1 transitions supply the recorded restoration. Other admissible logs use their own accepted D236 packets.

D225's shared displacement and sum give the reflection gap used here; D227 outer addition and D246 anchor operands give the shared-cut preservation above. The new reservoir exchanges and adjacent-row absorption change the supplied joint demand domains on the actual movable-mark g=6 core. The reduction with unit free hosts does not settle general bounded-free supply from D246. No D245 coverage count, prior marked exclusion or other kernel residue is recalculated.
