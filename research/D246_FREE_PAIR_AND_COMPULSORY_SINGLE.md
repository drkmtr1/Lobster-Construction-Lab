# D246 — Bounded free-pair reduction and independent L2/right-flank supply

**The selected compulsory-single problem is solved constructively.** On the D241 g=6 roles, the six free hosts and H5,L6,L7 may all remain unit while the actual L2 and L5 quotas are independently arbitrary positive odd. Both exact S2 anchors return. Separately, h=10 arbitrary-odd physical supply reduces to the six free-host quotas bounded by 39, with four arbitrary compulsory singles and an arbitrary right exterior. Universal bounded-free supply remains open.

## 1. Selective outer additions

Use lows L1 through L7 and highs H1,H3,H4,H5. Free pairs are (L1,H1),(L3,H3),(L4,H4). L2 is the core left single, H5,L6,L7 are its right singles, and L5 is the inherited right flank. S2 means L4(2,1) and L3(F−1,F−1) in both raw palettes [0,F−1]. Hosts have equations w−i=3−k at low k and i+w=F−1−k at high k.

| Host | Width 12 auxiliary | Width 6 auxiliary |
|---|---|---|
| L1 | (8,10),(4,6) | (2,4) |
| L3 | (11,11),(9,9) | (5,5) |
| L4 | (2,1),(6,5) | (4,3) |
| H1 | (10,0),(7,3) | (3,1) |
| H3 | (0,8),(1,7) | (0,2) |
| H4 | (3,4),(5,2) | (1,0) |

At width 12 the low input set is {2,4,6,8,9,11}, the low weight set {1,5,6,9,10,11}, and the corresponding high sets are their complements in [0,11]. Low shifts are +2,0,−1 and high sums 10,8,7. Both designated anchors occur. At width six the listed inputs are 2,5,4,3,0,1 and outputs 4,5,3,1,2,0. High sums are 4,2,1. The low anchors at width six would force L3(5,5), L4(2,1), H4(1,0) and H3(0,2), leaving i,w both {3,4}; L1 cannot shift +2. That excludes a width-six anchored unit-per-free-host operand, while the displayed unanchored operand is positive.

D227 outer addition translates the full old array by (G,G). It copies each width-G low row into the two matching outer blocks, and each high row across them. The three blocks partition each palette; low shifts persist and new high sums are F+2G−1−k. Width 12 adds four to every free host only, with the exact lower anchor from the lower copy and the actual new maximum identity from the upper copy. Width six adds two to every free host. Apply any number of width-six additions, then width 12 once; no returning transport occurs between them. Thus any common even amount at least four can be restored at only the six free hosts. If their original minimum is at least five, subtracting that minimum minus one and later applying this operation is sufficient whenever the reduced operand exists. This does not assert feasibility of all reduced operands or an outgoing state at an intermediate array.

## 2. Reservoir construction and exact physical reduction

Grow the exterior to its actual odd value by the D241 cut on the g=6 unit source. Reserve the final width-12 outer addition in the quota budget. The effective base B is five at free hosts and one at all singles and the exterior is already correct. Require target quotas at least B. Let J consist of the nonidentity low hosts L1,L2,L4,L6,L7 with positive requested increments beyond B. For a requested increment 2δ at Lk, put s=3−k and G=δ+|s|+1. On [0,G−2] use the δ valid consecutive i→i+s rows. The leftover |s| inputs and weights are opposite end intervals and the H1 reflection of sum G−2 pairs them exactly. The last coordinate is an L3 identity. This adds 2δ to Lk, 2|s| to H1 and two to L3. In particular L5 need never receive a packet row.

Require Q(H1)≥5+2 sum_{k∈J}|3−k|. Subtract the above payments and each effective high base. Let K contain the highs with positive remaining demands 2δ. For Hk use width k+δ, taking Hk reflection i→δ−1−i on the initial δ slots and k L3 identities afterward. This pays 2k at L3. Require Q(L3)≥5+2|J|+2 sum_{k∈K} k. These inequalities are sufficient. Produce any residual L3 increase by identity auxiliaries and finish with the anchored width-12 addition. This leaves all compulsory singles independently arbitrary positive odd; their own increments use the indicated helpers. Since the five low magnitudes sum to 11 and the four high offsets to 13, the simpler guards H1≥27 and L3≥41 suffice with every other free quota at least five. Earlier D245 costs still hold with its different effective base and anchors.

For an original h=10 split the paired capacities are C_L=(ℓ−2)/2 and C_R=(j−3)/2, summing to six. There are two physical left singles (L2 in the core and H3 in the cap) and three right singles (H5,L6,L7 in the core); these names are chosen from the actual corresponding side. Let M_s count quotas at least 41 on side s and U_s=min(C_s,floor(M_s/2)). If the sum of U_s is at least three, select three whole large-large pairs within those side capacities for the core before choosing the five singles. Enough actual names remain for the singles, since no capacity was exceeded. Choose the singles and pair the remaining six paired names on their own sides, for the three cap pairs. All six core free quotas are at least 41, so the reservoir theorem applies regardless of their magnitudes or orientation. D244 supplies the actual cap.

Otherwise let r_L=2,r_R=3, and reserve up to r_s large names among the singles. After filling the other singles, pair the remaining large names together, using one smaller partner if odd; an odd number of remaining large names is strictly smaller than the even paired population, so a smaller partner exists. This gives exactly K_s=ceil(max(0,M_s−r_s)/2) large-bearing pairs. Since M_s≤2C_s+r_s, K_s≤C_s. Since r_s≥2, K_s≤floor(M_s/2), even when M_s is odd. Thus K_L+K_R≤2. Assign all these to the cap and pad to three from the remaining pairs. Exactly three free pairs remain for the core, and every quota in them is positive odd at most 39. Within this construction the free magnitudes are exact, with no growth marks required there. It is also possible to choose K_s large-large pairs first and put their surplus large names in the singleton slots. Neither selection crosses actual sides or renames branches or indexed terminals. The resulting problem still has four independent single demands and the inherited right flank beyond the six bounded free values. This is a sufficient reduction rather than universal bounded-free supply.

## 3. Shared-gap fixed control

Take the following independent unit source:

```text
L1(4,6) L2(8,9) L3(10,10) L4(2,1) L5(5,3) L6(7,4) L7(9,5)
H1(1,8) H3(0,7) H4(6,0) H5(3,2)
```

The exact input and weight sets are [0,10]. At (I,W)=(4,2) low rows are both below or both at/above their cuts, and high rows cross. W−I=−2 and I+W=6=11−5. For G=2(α+β), increase F by G, shifting each old coordinate at or above its threshold by G. A low row shifts both or neither; a high row shifts exactly one. Fill the gaps using pairs {e,G−1−e} of offsets: choose α whole pairs for L5 with w=W+e and β for H5 with w=W+G−1−e (i=I+e in both). The pairs guarantee exact interval bijections and give independent increments 2α,2β. Empty gaps give the starting source. L4 stays below both cuts, and L3 is moved to the new maximum. In the original, H5 of the core becomes the compulsory right interior H9, whereas L5 becomes the right flank L9. This is a different two-host problem from L2/L5.

## 4. Why the proposed marked discriminator stops

With exactly four unit highs, a raw L2 cut W−I=1 is impossible. In a raw compatible skew cut, let P count highs with input before I and Q those after. Their weights occupy the opposite sides. Comparing earlier input and earlier weight counts gives I−W=P−Q. With W−I=1 the difference is odd while P+Q=4 is even. This proves a single-cut limitation.

For the reflected model remove just the two D245 anchors. The lower alphabets are [0,N] with input 2 and output 1 deleted, and the upper alphabets [0,N−1] with both 0 slots deleted. Here F=q+t+9=2N+1. All exceptional sum-row sources are at or after N−5, so none starts before any admissible uniform c in [3,N−5]. At such a cut, earlier lower input and output counts agree. Thus the earlier high imbalance #UL−#LU equals the extra lower weight usage from the state, namely s at Σ_s.

Some high LU must start in that prefix: otherwise inputs L0,L1 both need LL outputs. L0 can only go to L2 as an output coordinate via host L1; output 1 is removed and L3/L4 have already spent their sole rows as anchors. Then lower input 1 can only reach that same output 2 via host L2. So at Σ1 at least one LU and at least two UL have already occurred. A later Σ_−2 requires at least three more highs. In the reverse order Σ_−2 requires at least two highs first, and the change to Σ1 requires at least three later. Both orders exceed four. Consequently the simultaneous marks cannot exist at (9,9) or at any magnitudes in this exact unit-other-host profile.

Moreover, before c=3 any UL can reach only lower output 0 (lower output 1 is absent). Before c=4 the two needed UL would have to use 0 and 2. Output 2 requires H1 from U3, and the only ways to reach 0 are H1 from U1 or H3 from U3. This repeats a host or an input. At (9,1), F=19,N=9 and c=3,4 are the only allowed cuts, so Σ1 alone fails there. The marked exclusions do not exclude unmarked S2. Sections 5–6 give a wholly constructive alternate for both gate targets and all larger magnitudes. No computational discriminator, broad traversal or production qualification is needed.

## 5. Closed midpoint and independent exterior rays

For q=1 and q=3 use the retained D241 unit and D242 candidate-024 sources with cuts (5,3) and (6,4). The following independent special arrays give q=5 and q=7 at t=1. In each use L2(i,i+1) at the listed inputs.

| q | L2 inputs | Other lows (L1,L3,L4,L5,L6,L7) | Highs (H1,H3,H4,H5) | Exterior cut |
|---|---|---|---|---|
| 5 | 3,7,10,11,12 | (1,3),(14,14),(2,1),(8,6),(13,10),(4,0) | (6,7),(9,2),(5,5),(0,9) | (7,5) |
| 7 | 3,4,8,9,11,13,14 | (1,3),(16,16),(2,1),(15,13),(5,2),(10,6) | (7,8),(6,7),(12,0),(0,11) | (8,6) |

These exhaust both palettes. Each satisfies the signed equations and both anchors. At q=5 the early lows have inputs 1,2,3,4 and weights 3,1,4,0, and late-input H3 fills weight 2; at q=7 early lows have inputs 1 through 5 and weights 3,1,4,5,2, and late-input H4 fills weight 0. All other highs cross in the other direction, and the remaining lows stay above both thresholds. The D241 raw insertion therefore grows t independently at each of q=1,3,5,7.

For every larger q start with a fixed closed reflected prefix occupying x<5, with both anchors. Use the following residual prefix in tagged coordinates:

```text
LU H4(0,4)   UL H1(1,0)
LL L1(1,3)   LL L2(3,4)   LL L5(4,2)
UU L2(2,1),(3,2),(4,3)
```

Including L4 at lower (2,1) and L3 at upper (0,0) gives both five-column prefix palettes, once each. The prefix uses four L2, one L5 and one each of L1,L3,L4,H1,H4. The remaining raw interval in each palette is [5,F−6] with f=F−10=q+t−1 entries. Subtract five from its coordinates. Low shifts are unchanged and its high sums become f−1−k. It needs q−4 rows at L2, t−1 at L5 and one each L6,L7,H3,H5. Any supplied exact raw allocation of this interval closes the core with the prefix and anchors.

Between prefix and midpoint insert any finite number r of closed three-column blocks. In relative coordinates 0,1,2 use LL L2(0,1),(1,2), L5(2,0), and UU L2(1,0),(2,1), L5(0,2). These consume both palettes in both tracks entirely within the block. All later rows shift reflected endpoints by three and N increases by three, matching every later sum relation. The same argument in raw coordinates keeps the enlarged central interval independently valid. The insertion adds four L2 and two L5, leaving every other quota and both anchors. The closed boundary need not lie before the conservative uniform suffix bound. Its validity follows from actual closed inventories and full shift of the remaining block, rather than from imposing a uniform mark.

At t=1, f=q. For f odd ≥9 except 11, put z=(f−1)/2 and take four special midpoint rows

```text
L7(f−1,f−5)   H5(f−6,0)   L6(z,z−3)   H3(z−4,z+1).
```

All remaining inputs use L2(i,i+1). To see exactness, let p=w−1 mod f. Relative to L2's default identity on p, these four rows are the two swaps (f−1, f−6) and (z,z−4). The sole collision in the stated range is z=f−6 at f=11. There instead use the cycle 3→10→5→1→3 in p, with hosts L6,L7,H3,H5 in order. Raw outputs there are 0,6,2,4. The low displacements and high sums check directly. This supplies every q≥9 at t=1 with the closed prefix. Inserting (4,2) blocks therefore supplies every odd q,t with d=q−2t≥7, by starting at q_0=d+2,t_0=1.

For q=9 and arbitrary t, start with the closed prefix and this f=9 midpoint at t=1:

```text
L6(3,0) L7(8,4) H3(2,3) H5(1,2)
L2(0,1),(4,5),(5,6),(6,7),(7,8).
```

All palettes are [0,8]. The exact raw cut (4,2) has lows same-side and both highs early-input to late-weight. Its skew is −2, so D241's raw gap calculation applies to the *central interval*, independent of any whole-core skew cut. Adding t−1 L5 rows there leaves the outer prefix unchanged in reflected coordinates. Combining this ray with the (4,2) insertion covers q=9+4r at every t≥1+2r, equivalently d≤7 on that residue. Together with the preceding t=1 rays, this supplies every q≡1 mod 4 with q≥9.

## 6. Remaining residue and full classification

For q=11,t=3 the closed prefix accepts the following independently supplied width-13 midpoint. Use L2(i,i+1) on inputs 0,1,5,8,9,10,11.

```text
H3(2,7)  H5(4,3)  L6(3,0)  L7(12,8)  L5(6,4),(7,5).
```

The six special inputs and outputs complement the seven default inputs and outputs exactly. H3 sums to 9 and H5 to 7; low shifts are −3,−4,−2. The exact raw cut (5,3) has the two high inputs 2,4 below its input threshold and their outputs 7,3 at or above its weight threshold. The low inputs below 5 give weights 1,2,0, and every later low output is at least 3. Its independent L5 insertions therefore supply q=11 and every odd t_0≥3 while maintaining a closed prefix boundary.

For q≡3 mod 4 and q≥11, write q=11+4r. Then d=q−2t≡1 mod 4. If d≤5, put t_0=t−2r=(11−d)/2, which is odd and at least three. Use the q=11 midpoint with this exterior magnitude and insert r closed triples. The result supplies q,t. If d≥9, the t=1 family and its closed triples in §5 apply. These cases exhaust that residue. The q≡1 mod 4 cases and the four small rays in §5 therefore prove the full independent q,t theorem.

The central width and gross parity are exact throughout. The common closed prefix consumes ten rows and needs (q−4,t−1) at the two distinguished lows in the midpoint. No pure, independently growable uniform states at the bounded-free hosts are needed. The auxiliary central skew never has to act as a whole-core cut. The formulas solve the 15 proposed cases and all their larger quota realizations, including the two tests where the registered marks fail. They do not rely on an enumeration of those cases.

## 7. Named join, retained overlap and limits

For ℓ=2,j=15 retain the first actual left interior as L2 of the core, hence L6 in the h=10 join. The second becomes cap H3. The cap uses six actual right interiors, and the core uses the other nine, with every free pair on the right. Thus the two left quotas can be **independent** positive odd q and b. D244 supplies the actual cap with sole nonunit interior H3=b or with different admitted cap assignments, and D241 gives arbitrary odd left flank p after the cap. This proves compatible supply for the full named h=10 family `[[p],[q,b],[1]*15,[t]]`, with all four displayed quotas independently positive odd. The H3 singleton cap may use the retained unit/triple caps and the exact D244 large H3 allocation. More generally one may assign the three unit core free pairs on either side wherever actual names, quotas and side counts permit. The exact core and D244 then give compatible supply for that assignment.

If a lawful cap selection leaves nine core interiors at one common positive odd a and the actual core left single at odd q≥a, start with numerical L2=q−a+1 and actual right flank t. Repeat the D243 width-ten exterior-neutral outer addition (a−1)/2 times. Its outer copies supply both anchors and add two at each interior regardless of the middle's cuts. The exterior has already been supplied and is unchanged. This proves the common-baseline extension even when t<a. It puts no adjacent-odd constraint on q or on the independently selected seven cap demands.

As an explicit D236 application, at every h=10+4r and lawful split, retain any two specified actual left interiors with independently odd quotas and both independently odd flanks, and let every other interior be unit. At h≥14, exactly ℓ−2 left units and at least j−3 right units can be removed in pairs, giving combined capacity h−4≥10. Remove four such actual pairs at each step, keeping the two names and the side minima, then apply the h=10 unit-other-interior result with any lawful arrangement of the free pairs. Restore the recorded P1 groups before the cap. This conclusion concerns this subfamily in the one stated residue.

The cap translates every ordinary core row by (n,n−4) at host offset +4, and replaces exactly the removed L4 and L3 anchor terminals at L8 and L7, respectively. The filled terminal palettes combine with the D241 skeleton. At final h=10, named labels on (s:1,s:2,s:0,s:3,b:0:0,b:3:0) are (0,m,m−6,12,3,9); the literal exterior attachment differences exchange 3 and m−9. All graphs retain original section, branch and terminal indices. Reversal maps each section index i to 3−i and carries the actual edges and labels. D236's accepted removal log restores before the same cap when the remaining core is supplied. Neither a free-pair count nor access to this L2/L5 proof supplies every choice of the other three compulsory singles and six bounded free demands.

D225 places the two ordinary left recipients on different numerical roles under its standard marks, and its shared gap and third-host enlargement have their own flank and return premises. Its ordinary overlap does not supply the movable L2/L5 S2 interface. D226's larger bank constructions also have different demand conditions, including simultaneous low-source guards. Here the exact cut-free interior blocks retain a genuine movable S2, with no ordinary-feasibility inference from the negative mark controls, no recalculation of D245 coverage, and no claim for other kernel residues.
