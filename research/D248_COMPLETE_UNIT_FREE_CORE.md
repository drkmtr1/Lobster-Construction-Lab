# D248 — Complete unit-free g=6 core supply

**Proved.** The six free hosts can stay unit while the actual L2, H5, L6, L7 and L5 demands are independently positive odd. Assign the three actual right-singleton quotas in nonincreasing order to H5,L6,L7. Both exact S2 anchors return. The bounded 1,155-type crosswalk leaves 81 after the proposed menu; explicit further constructions supply all 81, each with an exterior ray starting at t=1.

## 1. Adjacent-row reservoir and renewed cut

Retain the D246 unit core and raw skew (I,W)=(4,2). Low Lk has w−i=3−k; high Hk has i+w=F−1−k. In the ordinary D247 shared-gap translation by G=2n, the old H5(3,2) becomes (3,2+G), and the unoccupied interval pair starts at (4,2). The enlarged gap together with that old row is exactly a reflection x→2n−x on [0,2n] in local coordinates based at (3,2). Its raw sum is 5+2n, exactly the new H5 sum. The other old rows use the complementary palettes. The L4 anchor lies below the shifted intervals, and the maximum L3 identity is at the new maximum.

For q=L2, v=H5, a=L6, b=L7, put X=(q−1)/2, Y=(a−1)/2, Z=(b−1)/2, D=(v−1)/2, A=X+Y+Z, n=A+D. Initially leave t=L5 unit. For each distinct pair of matching indices e∈[0,n], f∈[0,n−1], swap the reflected weights at inputs e and 2n−f. The resulting local rows e→f and 2n−f→2n−e both have raw displacement −1+f−e. Thus e−f is −2,+2,+3 for L2,L6,L7. Distinctness within each set and disjointness of the two input halves make the exchange a permutation of exactly the same output slots.

In the sorted construction, let the ordered shifts be r_j and c=max(0,−min r_j), p=max(0,max r_j), with f_j=c+j and e_j=f_j+r_j. They are distinct and nonnegative: f_j increments by one, and e_j increments by at least one. Their respective maxima are at most c+A−1 and c+p+A−1. They fit precisely under the stated sufficient inequalities D≥c and D≥c+p−1. Empty support needs no inequalities. The 2A conversions give the requested low increments and leave 2n+1−2A=v real H5 rows. The inherited H5 terminal is assigned a remaining row at its original parent.

At the renewed local cut (n+1,n) lows remain within their corresponding intervals. An unused reflection from x≤n goes to y≥n, and one from x≥n+1 goes to y≤n−1. All other old rows retain their threshold signs outside the enlarged gap. The raw cut is (4+n,2+n), with displacement −2 and sum 6+2n=F_new−5. The two anchors survive. Thus D241 permits independently arbitrary subsequent positive odd t by inserting t−1 L5 rows at this cut. The even D247 reservoir uses origins (4,2) and length 2n, cut (n,n) locally, and displacements −3,+1,+2; its same-side and opposite-side checks apply in the same way.

## 2. Balanced blocks and arithmetic crosswalk

A block is a partial bijection f→e on an interval of width w in both matching halves. The following rows list the cycles or rotation, exact shift counts X,Y,Z, and reserve w−X−Y−Z.

| Reservoir | Map | X,Y,Z | Width | Reserve |
|---|---|---|---:|---:|
| Even | f+1 mod 4 | 1,3,0 | 4 | 0 |
| Even | f+2 mod 5 | 2,0,3 | 5 | 0 |
| Even | (0,1,3),(2,4,5) | 2,2,2 | 6 | 0 |
| Even | (0,1,3), unused 2 | 1,1,1 | 4 | 1 |
| Odd | f+2 mod 4 | 2,2,0 | 4 | 0 |
| Odd | f+3 mod 5 | 3,0,2 | 5 | 0 |
| Odd | (0,2), unused 1 | 1,1,0 | 3 | 1 |

For example the even six-cycle decomposition has shifts (1,2,−3) and (2,1,−3). The odd width-five rotation has two +3 shifts and three −2 shifts. The other entries follow by taking each actual successor minus its predecessor, including the wrap. Translating both index lists by the same amount preserves these shifts. Concatenate chosen blocks in consecutive disjoint intervals, deducting their counts and reserve costs. Run the sorted guard in the remaining intervals and keep the odd reservoir's extra e-position at the remaining end. The occupied half width is exactly the sum of the block widths and remaining count plus reserve. Since each f→e pair is used at distinct physical inputs, unused matching positions leave actual H5 rows. The even or odd renewed cut argument from §1 applies to every packed map, regardless of the distance of its component intervals from the cut.

D247 leaves q odd in [1,65] and right quotas odd with 1≤b≤a≤v≤9 after placing the maximum at H5. These are 33 choices times C(7,3)=35 unordered triples with repetition. For each canonical key, successively record the first witness among:

1. Retained D247/D242: q=1; a=b=1; q≤3 and v≤3; the even sorted guard; or q≥11+3(a−1)+4(b−1).
2. Odd sorted guard.
3. Nonnegative combinations of the stated blocks in either reservoir, followed by the corresponding remaining guard.

For the third test, arithmetic enumeration descends through the finite lists of block multiplicities, rejecting any count exceeding residual increments or reserve. Every block consumes a positive total increment count, so simply testing multiplicities from zero up to the componentwise quotient is finite and exhaustive for **this menu**. No graph rows are sought in this census. The successive new counts are 733, 240 and 101, leaving 81. With x=(q−1)/2, the initial stage has 195 keys from the q=1 or a=b=1 conditions, 128 more from the even sorted guard, 408 more from dominance, and two binary keys left over. The archived crosswalk also tests the distinct role permutations arithmetically; 21 additional physical types thereby have a menu witness. The completion below uses the canonical order itself.

The exact initial residual groups are:

| v,a,b | Residual odd q |
|---|---|
| 3,3,1 | 5 through 15 |
| 3,3,3 | 5 through 23 |
| 5,3,1 | 5 through 15 |
| 5,3,3 | 5 through 23 |
| 5,5,3 | 7 through 29 |
| 5,5,5 | 3 |
| 7,3,3 | 5 through 23 |
| 7,5,3 | 7 through 29 |
| 7,7,3 | 9 through 35 |

This gives 16, 29 and 36 keys with v=3,5,7. The classification so far concerns sufficient suppliers only.

## 3. Closing the residuals with v≥5

For an odd reservoir put R=Y+Z. If D≥2, R≤min(4,D+1), and A≥5 (or A≥4 when Z=0), place the R positive shifts r_j in decreasing order, first +3 and then +2, at targets e=A+j. Their sources f=e−r_j are strictly increasing. They lie in [2,A+1] since A clears the largest shift by at least two, j≤3, and each positive shift is at least two. This fits [0,n−1] because D≥2. Targets fit [0,n] by R≤D+1. Now use the negative shift at every remaining target e∈[0,A−1] except the R positions f−2 of those positive sources. Its source is e+2. Thus all X remaining pairs have shift −2 and no collision. Both actual halves and the exterior ray follow from §1.

These guards cover the displayed v=5,7 groups except small cases or the all-five right gate. For q=5 with (a,b)=(3,1) use f→e pairs 0→2, 2→0, 3→1. For q=5,(a,b)=(3,3) use 0→2, 1→4, 2→0, 3→1. They fit even at v=3. At the gate (q,v,a,b)=(3,5,5,5), use 1→4, 2→5, 0→2, 4→6, 3→1. Here A=5,D=2,n=7, giving exactly one −2, two +2 and two +3. Each of these fixed maps starts at t=1 and renews a real cut.

## 4. Closing the residuals with v=3

When (a,b)=(3,1), the previous three-pair map supplies q=5; for q=7 use 1→3 and f→f−2 at f=2,3,4. When (a,b)=(3,3), write X=(q−1)/2. For X≤3 in the residual range put +2 at 0→2 and +3 at 1→4. Select X of the f in [2,X+2] for −2, excluding output collisions: at most one is lost. For 4≤X≤6 use +2 at 0→2 and +3 at 4→7, and −2 on all f in [2,X+2] except 4. For X=7 use +2 at 1→3, +3 at 5→8 and −2 on [2,9] except 5. In each range the negative outputs stay distinct, avoid the two positive targets and the bounds e≤n, f≤n−1 hold. This includes the first gate (5,3,3,3) at t=1 with the same four pairs as above, giving its entire exterior ray.

For the remaining larger q use the following raw three-band construction. Let M=F−1=2u+8. Use input bands [0,u−1], [u,u+2], [u+3,M] and weight bands [0,u], [u+1,u+3], [u+4,M]. At the three middle inputs u+j, j=0,1,2, use H5 weights u+3−j, so their sum is 2u+3=M−5. Initially t=1. In the last-band low rules below, write z=M−i and p=M−w+1; thus default L2 is z→z and an actual displacement d is represented by p−z=1−d. The low L3 anchor has z0→p1.

**One other triple (a,b)=(3,1), q≥9.** Set u=(q+5)/2≥7. At the early inputs take H3(0,M−3), L4(2,1), and L6(3,0),(6,3); use L2(i,i+1) otherwise in that band. Their early weights together with the two late highs H1(M−5,4), H4(M−11,7) fill [0,u]. In the last band the two high input holes are z=5,11, and the early H3 uses the weight p=4. Use the paths

```text
0 → 1 → 5         L3, L6
4 → 7 → 12 → 11  L5, L7, L1
```

on the remaining low slots and default L2 on every other z. All path inputs exist because u+5≥12. The path targets consume the special slots; remaining input and output indices agree. The early and late L2 counts are u−4 and u−1, totaling q. L6 has three rows, and L7,L5 and the free lows are unit.

**Two other triples (a,b)=(3,3), q≥13.** Set u=(q+7)/2≥10. At early inputs take H1(0,M−1), L4(2,1), L6(3,0),(9,6), L5(5,3) and default L2 elsewhere. Early weights are filled together with the late highs H3(M−7,4), H4(M−14,10). In the last band the high input holes are z=7,14 and the early H1 uses p=2. Use the paths

```text
0 → 1 → 5 → 10 → 15 → 14  L3, L6, L7, L7, L1
2 → 7                      L7
```

and default L2 elsewhere. Bounds follow from u+5≥15. The early and late L2 counts u−5 and u−2 total q, L6 and L7 each receive three rows, and L5 remains unit.

In both constructions the late paths end at the two input holes, their start indices have no same-number available outputs: z=0 has no such output, and the other is already claimed by the early high. Thus the default completion is bijective. Every actual high sum, low displacement and S2 anchor follows from the listed equations. The raw cut (u+3,u+1) has all early lows below both coordinates, all late lows above both, the middle and early highs going from early to late, and the two late highs returning to early weights. Specifically the latter weights 4,7 or 4,10 are strictly below u+1, and both anchors are on their proper sides. Grow t−1 independently by D241. These two families and the small odd matches exhaust the v=3 rows of the crosswalk. There is no required mark at an inadmissible boundary and no relabeling of an actual branch to a different side.

## 5. Exact named reconstruction and extensions

The crosswalk and §3–4 cover all types within the D247 bound, and D247 supplies outside it. Hence any positive odd compulsory demands and exterior are supplied with six unit free hosts, using the canonical permutation of actual right singles by quota. For h=10 write C_L=(ℓ−2)/2 and C_R=(j−3)/2. If the actual numbers U_s of unit interiors satisfy sum_s min(C_s,floor(U_s/2))≥3, select three actual unit pairs within the two side capacities. The pair cap ensures enough actual names remain for two left singles and three right singles, chosen on their own sides. Assign the left singles to L2 in the core and H3 in the cap. Match the three right names to H5,L6,L7, taking their actual quotas. The six unused paired names go to the cap. D244 chooses its three lawful same-side pairs and supplies their arbitrary odd demands in the actual odd-left/even-right split. The names retained in the core and in the cap are disjoint and exhaustive. D241 carries both anchors and then replaces exactly their terminal identities at L7 and L8 in the final cap, while L5 shifts to the actual right exterior. D241's final left-exterior operation, literal difference exchange and physical reversal apply.

In particular, at h=10+4r with up to two designated left and three designated right exceptions and all other interior quotas unit, reserve those five slots using actual padding names if necessary. Keep both flanks arbitrary odd. Remove four lawful whole unit pairs at a time while maintaining the two/three side minima and retaining those names. Each removal is reversible at exact S2 by the accepted P1 supply. At h=10 six whole unit pairs remain; choose three for the supplied core. Restore all removed names before the cap and then complete the exterior. This construction also composes with any independently admitted D236 log ending in a supplied kernel.

For the same numerical core, D246's width-six and anchored width-twelve outer operands permit a common positive odd free quota g≥5 while the four arbitrary singles and exterior remain unchanged: give each unit free host the even increase g−1, with the anchored operand last. More generally any independently supplied compatible core may receive a common even interior increment by D243's width-ten exterior-neutral addition, keeping its actual arbitrary exterior and both exact anchors. This includes the common free quota three when all requested compulsory interiors are at least three and can first be reduced by two to the unit-free case. The arbitrary cap is still supplied separately at its actual side counts. None of these results supplies six independently arbitrary bounded-free quotas in general, expands D245's historical coverage, or establishes supply in other kernel sizes.

Both architectural gates have whole exterior rays from t=1 by explicit proofs, and all 81 residual types are resolved. The bounded hybrid branch was therefore unnecessary. Only predetermined formula and named endpoint verification was used.
