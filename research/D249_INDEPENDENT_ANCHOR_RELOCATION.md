# D249 — Independent anchor-relocation shells on the movable g=6 core

**Complete rigid binary-shell classification.** The zero shell and eight nonempty masks are supplied. They cover 28 of 44 physical binary free keys, with arbitrary D248 compulsory-single and exterior demands. The all-three mask is positive. The independent one-triple construction raises the combined proved coverage to 34 of 44 physical keys. Ten keys remain outside the supplied relation.

## 1. Exact separation and relocation

Start with an independently supplied D248 allocation A at F≥11 and both actual S2 rows, namely L4(2,1) and L3(F−1,F−1). Let b_h be nonnegative integer half-increments at the six free hosts in order L1,H1,L3,H3,L4,H4, and G their sum. Write O=F+G for the upper shell origin. For G=0 do nothing. For G>0 carry all old rows by (G,G), except the two actual designated anchor terminals. Put their labels at the new defining coordinates L4(2,1) and L3(F+2G−1,F+2G−1), retaining their parents and identities. For G=1,2 old input 2−G is neither designated anchor and already occupies the new anchor input 2. Thus this particular rigid operation cannot proceed.

For G≥3 the ordinary outer vacancies would be [0,G−1] and [O,O+G−1] in each palette. Relocating the two anchors removes lower input 2, lower weight 1 and the two outer maximum coordinates. It leaves the translated anchor slots at lower input G+2, lower weight G+1 and upper offset −1 in both palettes. The resulting exact sets are

```text
IL = ([0,G−1] minus {2}) union {G+2}
WL = ([0,G−1] minus {1}) union {G+1}
IU = WU = [−1,G−2]
```

All have cardinality G. Within each alphabet all lower slots precede the upper slots. The unused absolute upper minimum is O−1. An opposite-tag low has displacement at least F−3 upwards or at most 2−F downwards, outside [−1,2]. Two lower coordinates sum at most 2G+3, smaller than the least required high sum F+2G−5. Two upper coordinates sum at least 2(F+G−1), larger than the greatest required high sum F+2G−2. Thus no tagged equations have been lost: lows must be equal-tag with y−x=3−k, and highs opposite-tag with x+y=G−1−k. Ordinary carried lows retain their displacement and highs gain 2G in their sum. Both designated anchors are lows; restoring their positions automatically satisfies their respective displacement equations.

It follows that an exact shell cover with 2b_h rows at each free host is necessary and sufficient within this fixed transport, irrespective of the incoming actual quota magnitudes. No singleton or exterior receives a row. It is an independent supplier, requiring no marked cut. If the incoming array also has an exact raw right-growth cut I≥4, W=I−2 and I,W≤F−1, then the shell preserves it at (I+G,W+G). All lower positions, including the exceptional coordinates, are strictly below its respective thresholds and all upper positions are at or above them. The two restored anchors are on the correct sides. A shared sum I+W=F−5 likewise transports if present.

The exceptional lower input G+2 cannot have a high partner, since its opposite-tag output would be −3−k<−1. At the two other free lows the required weight exceeds G+1. Thus LL L4(G+2,G+1) is forced and b_L4≥1 is necessary. At G=3, H4's required sum −2 is below the minimum opposite-tag sum −1, so H4 is unavailable. These exclusions refer to the rigid transport.

## 2. Complete symbolic mask proof

Use the six-host order of §1. Each mask has two rows at every selected host. There are 64 masks with G equal to the number selected. The identity has G=0. Widths one and two exclude 6+15 masks by collision. The absence of L4 excludes 16 more masks of width at least three: ten of width three, five of width four and one of width five. Of the remaining 26 masks, four width-three masks contain H4. The last 22 have widths three through six with counts 6,10,5,1.

In all these cases remove the forced L4 row first. If H high hosts are selected, exactly H high rows run LU and H run UL, since the lower palette sizes agree and the high count is 2H. This is a count identity, not a symmetry quotient. The positive witness table includes the forced row in each item. Use the displayed tag order to distinguish identical numerical values.

| G | Selected hosts | Exact rows |
|---:|---|---|
| 3 | L1,H1,L4 | LL L4(5,4),L1(0,2); UU L1(−1,1),L4(0,−1); LU H1(1,0); UL H1(1,0) |
| 3 | H1,L3,L4 | LL L4(5,4),L3(0,0); UU L3(1,1),L4(0,−1); LU H1(1,0); UL H1(−1,2) |
| 4 | L1,H1,L3,L4 | LL L4(6,5),L1(0,2),L3(3,3); UU L1(0,2),L3(−1,−1),L4(1,0); LU H1(1,1); UL H1(2,0) |
| 4 | L1,L3,H3,L4 | LL L4(6,5),L1(0,2),L3(3,3); UU L1(−1,1),L3(2,2),L4(1,0); LU H3(1,−1); UL H3(0,0) |
| 4 | H1,L3,L4,H4 | LL L4(6,5),L3(3,3); UU L3(2,2),L4(1,0); LU H4(0,−1),H1(1,1); UL H4(−1,0),H1(0,2) |
| 5 | L1,H1,L3,H3,L4 | LL L4(7,6),L1(1,3),L3(4,4); UU L4(0,−1),L1(1,3),L3(2,2); LU H3(0,1),H1(3,0); UL H3(−1,2),H1(3,0) |
| 5 | L1,H1,L3,L4,H4 | LL L4(7,6),L4(3,2),L3(4,4); UU L1(−1,1),L1(1,3),L3(2,2); LU H4(0,0),H4(1,−1); UL H1(3,0),H1(0,3) |
| 6 | all six | LL L4(8,7),L1(1,3),L3(5,5); UU L1(1,3),L4(3,2),L3(4,4); LU H4(0,1),H3(3,−1),H1(4,0); UL H4(−1,2),H3(2,0),H1(0,4) |

Each row directly satisfies its signed tagged equation, and each witness uses every tagged slot once and its selected hosts twice. In particular the width-six shell avoids D246's different anchored-auxiliary obstruction. The following finite arguments independently exclude all 14 remaining masks after the mandatory geometric checks.

### Width three

Only L1,H1,L3,H3 are eligible alongside L4. The two legal rows for H3 would be LU(0,−1) and UL(−1,0). For the pair L1,H3, L1's only two legal rows are LL(0,2) and UU(−1,1), colliding at lower input 0. For L3,H3 the remaining lower input 1 cannot fill remaining lower weight 2. For H1,H3 the lower weight 2 needs UL H1(−1,2), colliding with H3. For the pair L1,L3 no high crosses: LL L4(1,0), LL L1(0,2), UU L1(−1,1) are forced, and the residual identity at upper input 1 is unavailable. The other two pairs are the displayed positives.

### Width four

After the forced row the lower sets are {0,1,3} and {0,2,3}, upper sets [−1,2]. H4, when selected, uses exactly LU(0,−1) and UL(−1,0). These preclude H3: both of its possible LU choices (0,0),(1,−1) are blocked and its only UL(0,0) has weight already used. This covers the subsets with both H3 and H4, including the three-high case.

With both L1 and L3 and only H4, their forced lower completion uses LL L1(1,3) and LL L4(3,2). The remaining upper palettes are [0,2] and the L1 shift +2 cannot coexist with the remaining two identities on those identical palettes. With H1,H4, H1's LU input must be 1 and its UL output 2: the alternatives would use H4's upper output −1 or input −1 respectively. The remaining lower 3→3 forces L3, rejecting the case with L1 instead.

For H1,H3 with either one of L1 or L3, the regular lower completion has just one LL row. H3 either takes both LU rows, or its sole UL(0,0) and one LU.

- With two LU, the remaining LL input is 3. It can only be L4→2 or L3→3. These force the H1 UL weights to be {0,3} or {0,2}, respectively. In the first case the remaining UU is two rows of the same other low on input {0,1} and weight {1,2}, impossible for either shift +2 or identity. In the second case UU has input −1 and weights {1,2}; the remaining L4 and L3 shifts cannot map that input to either weight.
- With H3 UL(0,0), H1 must use UL(−1,3), leaving LL weight 2. If LL is L1(0,2) then H3 LU(1,−1) and H1 LU(3,−1) collide. Otherwise LL is L4(3,2). Either H3 LU choice leaves the UU input {1,2} and needs two L1 or two L3. L1 exceeds the weight range, and two L3 would need both LU outputs {−1,0}. The actual complementary LU pairs give outputs {0,1} or {−1,2}.

The three positives in the table and these cases exhaust all ten mandatory-L4 masks.

### Width five

The lower regular sets are {0,1,3,4} and {0,2,3,4}, and U=[−1,3]. H3/H4 both use LU only at lower inputs 0,1. H4 has sole UL(0,0); H3 has UL(1,0) and (−1,2).

With all three highs (omitting L1 or omitting L3), suppose H4 uses two LU. It exhausts 0,1 and upper outputs 0,−1. Then H3 must use two UL, and the required H1 LU from lower input 3 or 4 would reuse upper output 0 or −1. If H4 uses one UL, it uses (0,0), forcing H3 to use exactly one UL, (−1,2). The remaining H1 UL possibilities all conflict: to weights 0,2 the weights are used; to 3,4 the inputs are used. Thus both masks fail.

Omitting H1 leaves H3/H4 together, and both LU slots use lower inputs 0,1. If H4 uses two LU, H3 UL consumes inputs 1,−1 and weights 0,2. If H4 uses one UL, the two UL inputs are 0,−1 and again their weights are 0,2. In both cases LL is on {3,4} to {3,4}. The lower input 3 forces identity, followed by input 4 identity, so both L3 rows are spent. The remaining UU inputs are {0,2,3} or {1,2,3}, and at most one of each can have shift +2. Both L1 rows would have to be UU, a contradiction. The remaining masks omit H3 or H4 and are positive as displayed.

Width six has just the all-host mask. Consequently the exact relation has nine positives including zero, 55 scoped exclusions, and no unresolved rigid masks. No computational discovery or solver exhaustion is needed.

## 3. Repetition and physical binary crosswalk

The first two rows of the table are Shell A and Shell B in the Director's order. Repeat A a times and B b times around the supplied source. Their increments add, so L1=1+2a, H1=L4=1+2a+2b, L3=1+2b and H3=H4=1; all actual singles and exterior persist. Each S2 identity follows its designated row, and fresh terminal indices are appended at their own hosts. The all-host shell gives common odd free quota g≥1 by independent repetition, including g=3 with arbitrary compulsory and exterior values. D246's selective common additions can also follow any supplied exact shell operand.

For completeness the monoid generated by the eight nonempty binary shells has an elementary criterion. For increments measured in twos write counts A,B,C,D,E,F for L1,H1,L3,H3,L4,H4. Set z=E, u=z−A, v=z−B, w=z−C and T=z−u−v−w. Feasibility for this monoid is u,v,w,T≥0, v≤D≤v+T and 0≤F≤u+T. Indeed every shell has L4. It either lacks one of L1,H1,L3 or has all three. The missing-L1 class permits H4 but not H3, missing-H1 always has H3 alone of the two, missing-L3 has neither, and the all-three class permits all four choices. Thus u,v,w,T are the class counts, and the two remaining demands can be allocated under precisely the displayed bounds. This is a criterion for repeated use of these eight operands, not for arbitrary larger shells. In particular two nonempty shells already make L4 at least five.

For s left core free pairs choose any of the eight side masks on the three actual numerical pairs; each pair's chosen side applies to both endpoints. The sum of the triples in the left pairs is x and that in the others is y. The total physical registry is

```text
sum_{s=0..3} (2s+1)(7−2s) = 7+15+15+7 = 44.
```

The positive masks give the following multisets of triples per pair: total zero (0,0,0), total three (0,1,2) and (1,1,1), total four (1,1,2), total five (1,2,2), total six (2,2,2). Taking all side subsets gives 4,8,6,6,4 physical keys by these respective totals, or **28** altogether. In particular identity and A/B give all 12 claimed initial keys, including every key of total three. The 16 missing keys are the six of total one, eight of total two, and two of total four, (s,x,y)=(1,0,4),(2,4,0). This is exact for the rigid shell and its binary compositions. The ordinary allocation and broader S2 questions remain outside the exclusions.

## 4. Exact conditional one-triple alternatives

The following independent arguments change only L3, by two, while preserving both anchors, actual singles and exterior. The first is a boundary-row repair. It applies to every given D248 shared-reservoir descendant of D246's UNIT_SHARED array, including the following D241 exterior growth. Put M=F−1. It retains these nine exact corners:

```text
H3(0,M−3), H1(1,M−2), H4(M−4,0), L4(2,1),
L1(M−6,M−4), L6(M−3,M−6), L2(M−2,M−1),
L7(M−1,M−5), L3(M,M).
```

The odd or even shared insertion only replaces the gap and possibly the old H5 row, so these nine have their displayed form. The raw exterior insertion at the inherited middle cut retains their distances from the corresponding ends. Translate all other rows by one in each coordinate, set M'=M+2, and replace the nine corners by these eleven rows, where early coordinates are raw and upper x means M'−x:

```text
LL L4(2,1), L6(3,0)
LU H3(0,3), H4(1,5)
UL H1(3,2)
UU L7(2,6), L3(0,0), L3(1,1), L3(7,7), L1(4,2), L2(5,4)
```

The exact released inputs after translation and addition of the two new ends are lower {0,1,2,3} and upper {0,1,2,3,4,5,7}; weights are lower {0,1,2} and upper {0,1,2,3,4,5,6,7}. Upper slots are disjoint from the early raw slots even at F=11 since M'−7≥5. The new rows fill these inventories once, have the indicated host equations, and give +2 at L3 only. Retain the L4 identity in its lower anchor and the old L3 terminal at the maximum. This supplies both prescribed singleton variants at every one-triple key, but its unbounded generalization has the stated incoming-corner premise.

Second, any D247 closed-prefix/midpoint supplier, including its compatible dominant-L2 blocks, admits an inserted closed reflected column at the actual prefix boundary. Use LL and UU L3(0,0) in the new column and translate the closed suffix. Both anchors are in the retained prefix and remain at their defining reflected coordinates. This is exact closed-band addition, without requiring a conservative mark at that cut.

Third, either D248 v=3 raw three-band source can change its central three H5 rows to a wider interval while giving L3 its two extra rows and t its full exterior demand. At t=2r+1, replace that central width three by w=2r+5; keep the early band fixed, translate the late band by w−3, and use origins (u,u+1) for the central input and weight. The middle starts as H5 reflection x→w−1−x, with sum 2u+w equal to the new raw H5 target. Apply output exchanges to the pairs (j,w+2−j) for j=4 through r+3, giving raw shift −2 at L5, and to the pair (1,w−1), giving raw shift zero at L3. These consume inputs 4..2r+3 and {1,2r+4}; only {0,2,3} remain H5. The two outer inventories are unchanged on the early side and equally shifted at both ends on the late side. Crossing high sums and both anchors are exact. This gives the two complete ranges of D248's raw-band suppliers with the additional one-triple free demand.

The three transports have those exact source conditions. The [one-triple supplement](D249_ONE_TRIPLE_SUPPLY.md) combines them with four calibrated hand operands and a closed-midpoint completion to cover every positive odd compulsory quota vector in a lawful right orientation. Thus all six one-triple physical keys are supplied independently of their rigid-shell exclusions. No broader singleton traversal was started.

## 5. Named joins and remaining obligation

At each supplied physical key use the actual free-pair choices on their own sides. D248 supplies the independent core singles L2,H5,L6,L7 and actual exterior L5, using the appropriate right order. The shell adds rows at only its specified actual free names. D244 supplies a named cap for the other seven actual interior demands; the cap side counts come from its left single plus its three whole pairs. In a verified h=10 representative the actual core slots move by +4 and both anchor identities are assigned to their respective replacement endpoints at L7 and L8, at their same actual branch parents. All terminal index sets remain exact. D241 gives the literal exterior exchange 3↔m−9 and physical reversal. Admitted D236 groups are restored before the cap through the same exact S2, with the actual removed names and pairs preserved.

For a full physical original choose any three actual binary free pairs within the left and right side capacities, reserve the two left and three right singles, and retain the chosen core physical key. The proved implication applies whenever that key is one of the 34 supplied keys, with each actual pair used wholly on one side. If all binary free physical keys were supplied, then the condition sum_s min(C_s,floor(B_s/2))≥3 would suffice: choose that many eligible actual binary names in pairs without exhausting singleton capacity, and let the complete relation realize their left and right counts. D244 then finishes all remaining cap demands. D249 leaves eight total-two keys and two total-four keys without a whole-type supplier from these proofs. General binary free supply, the proposed unrestricted physical capacity consequence, and general bounded-free supply remain open. Historical D245 coverage is unchanged.
