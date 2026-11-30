# D271 — Parity-complete local shells and uniform dense-quota supply

**Pending Director review.** Every registered positive four-section original at height h≥10 is graceful, with literal reversal, if every quota is at least **57**. This is independent of height, physical split and parity pattern, and proves the proposed threshold 362. For each of the four anchored exchange source rosters the corresponding moment condition is sufficient at 57. For canonical even-total caps of widths four through seven, their three exact parity conditions are sufficient at 34. General sparse coverage remains open.

## 1. Exact local splice and its invariants

Let d(L_k)=k−δ and d(H_k)=k. For the generic D270 tagged rows, the lower-target displacement is −d and the upper-target displacement is +d. Lows keep the tag and highs switch it. At a real uniform cut c at state S_(-r), the lower outputs already used by the old prefix are exactly the available slots below c−r, and the upper outputs already used are those below c+r. This describes earlier free outputs and future scheduled claims at the same time. For signed r the ranges still describe the state, including positive shifts.

Insert g columns. Leave earlier input rows untouched; shift both reflected endpoints of every suffix row by g, including suffix rows targeting old earlier outputs. On the lower lane the old suffix used everything from c−r onward. The carried suffix now begins at c−r+g. The corresponding upper start is c+r+g. Thus the added inputs are two copies of [c,c+g−1] and the precise unfilled outputs are L[c−r,c−r+g−1] and U[c+r,c+r+g−1]. There is no g≥|r| condition. In a uniform shell the state has only actual slots, and this complement follows from the prefix and suffix sets, not from treating the old crossings as vacant. An exceptional center row in the shifted suffix preserves its sum law under the full width increase, as in D270. The cut after the block has the old relative state, earlier marks retain their prefix and later marks translate.

Use input coordinate x relative to c and normalize each output interval by its own start. Then the normalized displacements are r−d to L and d−r to U. Any exact two-lane permutation in this normalization is a returning block at the mark. For its host counts modulo two, denoted p, the following are necessary:

~~~text
sum p = 0,   sum_H p = 0,   sum d p = 0  (mod 2).
~~~

There are 2g rows. There are equally many crossings in each direction since both tagged input and output alphabets have g slots per lane. Finally the total normalized coordinate displacement is zero. Either tag contributes r+d modulo two per row and the 2g terms in r cancel. These give precisely the three equations.

## 2. A local basis for every listed roster

In this section L_d denotes the low of index d (actual offset δ+d). At an available neutral r, put identity rows of L_r on every tagged slot outside the specified cycle. A cycle is written in normalized input/output coordinates. It has distinct tagged vertices and uses an input and an output at each, so the filler completes both alphabets.

### Low chains

In each parity of the low indices, connect consecutive present indices d<e.

- For e=d+2 with midpoint r=d+1 present, the lower cycle L0→L1→L0 uses L_d,L_e. Its displacements are +1,−1, width two and two neutral fillers.
- For e=d+4 across an omitted low, use r=d+1. The lower cycle L0→L1→L2→L3→L0 uses three L_d displacements +1 and one L_e displacement −3. Its width is four and the four neutral fillers are on U.
- If the midpoint λ=d+1 is omitted, use r=λ−2 and L0→U2→U5→L3→L2→L1→L0. The roles are H_λ,L_(λ+1),H_λ,L_(λ−1),L_(λ−1),L_(λ−1). The first three signed displacements are +2,+3,−2, and the last three −1. The width is six with six fillers. At preservation λ=1 the proposed r=−1 is outside the roster. Use r=3, exchange L and U in that cycle, and interchange the two low endpoint roles. This negates all the signed row displacements while maintaining the displayed coordinates and directions.

The first and last low roles have odd multiplicity in each case. Other roles contribute even parity, so the vector is exactly e_(L_d)+e_(L_e). The registries are:

| Family | Low indices | High indices |
|---|---|---|
| Preservation | [0,h] except λ=2x−1 | [1,h] except µ=2y |
| Full exchange | [−2,h−1] except λ=b−3 | [1,h−1] except µ=d_reserve |
| Exchange source g=6 | [−2,5] except λ=b₀−3 | [1,5] except µ=d₀ |
| Cap a | [−2,a−3] | [1,a] |

In preservation the omissions have opposite parity, and in both exchange cases λ−µ=2x−3 is odd. Thus H_λ exists whenever the low midpoint is omitted and its endpoints are present. The exceptional neutral λ−2 is in bounds except for the stated preservation mirror. In full exchange λ≥h−3, and in the four actual cores λ∈{3,4,5}. A gap four only occurs with both endpoints present, so its neutral d+1 is neither the omission nor out of range. Caps have no omissions. Both low parity chains are nonempty in every case.

### High chains

For consecutive present highs k<l with available lows r,r+l−k and r≤k, use L0→U(k−r)→U(l−r)→L0, with H_k,L_(r+l−k),H_l. The three displacements are k−r,l−k,r−l in the required lanes. The width is l−r+1, with 2g−3 neutral fillers, an odd number. The parity vector is e_(H_k)+e_(H_l)+e_(L_r)+e_(L_(r+l−k)). For the mirrored case r≥l, use U0→L(r−l)→L(r−k)→U0 with H_l,L_(r−(l−k)),H_k. The high order reverses in this mirror.

For a high gap two take r=k−1. Both low indices r,r+2 have the same parity as the omitted high k+1, so neither is the low omission. They are in range even when k=1 or l is the last high. For a gap one outside the cap, use r=k if k,l both exist as lows. If low l is omitted use k−1, and if low k is omitted use k−2. These keep both needed lows in range, except preservation k=1 with low 1 omitted. There use the mirrored r=3 and other low 2, imposing actual order H2,L2,H1 in the shifted-index notation. In the cap take r=min(k,a−4). Then r and r+1 lie within [−2,a−3], r≤k, and l−r≤4. The ordinary and adjusted noncap high widths are at most four, and cap widths at most five. In every construction the width is at most six and every used role index is within four of its neutral. Both high endpoints individually satisfy this distance bound.

### Span and extraction

The edges along the two low chains have independent binary incidence vectors and rank #L−2. This follows by removing chain endpoints one at a time. The high-chain images under projection to high coordinates are independent and of rank #H−1 for the same reason. Consequently the full list has R−3 independent vectors for R active hosts. The three linear constraints are independent: test a low with even d, a low with odd d and then any high. The generators therefore span the full invariant kernel, using each generator at most once. Binary elimination yields an explicit subset. Equivalently take prefix XOR coefficients on the high chain, subtract their full vectors, then take prefix XOR independently on the two remaining low chains. No parity key enumeration is needed.

Each neutral is an actual present low index. D270 supplies an independently constructed returning outer bridge visiting its mark, including both positive states and the negative skip when H1 is absent. Insert the chosen blocks at the corresponding actual marks. Their state returns retain subsequent marks, so the order of independent increments is immaterial to feasibility. In anchored sources the three-column anchor prefix precedes all insertions.

## 3. Uniform cost and direct dense construction

Here is a per-host count independent of height.

1. Ordinary low gap-two blocks use an endpoint at most twice with one row each, and a given neutral in at most one such block with two fillers. Their cost per low is at most four. There is at most one gap-four block and at most one missing-midpoint block in an omitted-low roster. Their maximum per-role costs are four and six. All low-chain consumption is at most 14 per low. A high can appear only in the missing-midpoint block, with two rows.
2. For high neighbors outside a cap, the unadjusted gap-one block with r=k has one neutral filler and one other low, and each low participates in at most two such blocks. There is at most one high gap-two block and at most two high gap-one blocks touching the omitted low. Each of these has at most five rows at a given low, since its width is at most four and two entries are high and one is a different low. This totals at most 17 per low. A high appears exactly once in each incident high-chain block, at most twice.
3. For a cap the lows have no exceptional links, so the low-chain cost is at most four. Apart from unadjusted high neighbors the last at most three blocks use the same r=a−4, with filler counts at most 3,5,7 or one row at the other low. The cap high-chain cost per low is at most 2+3+5+7=17. Thus the cap maximum correction cost is 21.

Every subset of the prescribed blocks therefore costs at most 31 at a low and four at a high. This proves in particular a stronger uniform bound than summing twelve rows over all possible neighboring blocks. Each D270 bridge costs at most 14 per active host in these complete and anchored exchange rosters, and at most four in preservation. Its cap bridge costs at most 12. The same cost bounds include the actual three-column S2 reanchor when used. Exact costs for a selected parity vector are often lower, and the construction applies whenever each actual demand dominates its seed-plus-bridge-plus-correction coordinate.

For a complete roster with desired total F and high total Q_H, let D=sum d(j)q_j. The actual raw first moment requires D≡(F−1)Q_H. Independently choose width F₀=11 if F odd, else 12. Start with identity rows of neutral low L_δ. When Q_H odd, replace one identity by the diagonal high H_k((F₀−1−k)/2,(F₀−1−k)/2). When F₀ odd choose a present k from {2,4}; when even choose one from {1,3,5}. At most one high is absent. All these offsets lie within each roster range and the resulting coordinate is at least 3 and below F₀−1. For anchored δ=3 also replace the two identity rows at inputs 1 and 2 by L2(1,2), L4(2,1), keeping L3(F₀−1,F₀−1). This exact swap adds zero modulo two to D and avoids the high diagonal. The seed need not supply all active hosts by itself.

Seed and target have equal total parity and high parity. Both satisfy the same moment parity, so their difference lies in the full binary shell kernel. Use the selected local corrections in the bridge above. At most 12 seed rows, 14 bridge rows and 31 correction rows are used at any one host. With q_j≥57 every remaining increment is nonnegative and even. Add it by the single-host +2 loop at that host's mark. This is a deterministic extraction of exact rows.

If the full shell has g columns, translate every old raw endpoint by g. Decode its upper lane against the new maximum F₀+2g−1. The fresh shell fills the two complementary raw intervals in each resource. Old high sums increase by 2g, low differences persist, and all new equations hold by decoding. This proves both complete raw palettes. In the anchored case assign the literal new L4(2,1) and maximal L3 to the old designated index-zero recipients. Give the shifted former designated coordinate rows fresh indices at the same two parents and keep all other old indices. Every added row uses a fresh same-parent label index. The result is independent for every moment-admitted dense demand vector on these rosters.

### Universal ordinary theorem in the registered geometry

The registered four-section geometry has even ℓ≥2 left interiors, odd j≥3 right interiors, ℓ+j=2h−3 and h≥10. Both flanks are actual branches. D268 proves that its exchange markings admit a lawful actual placement of every parity pattern except its two exact classes. Their preservation marking (x,y)=(1,4) admits both of those. For each numerical placement the D268 parity test is exactly the raw moment condition above, so with all quotas at least 57 the corresponding numeric roster is independently supplied by the construction. Each whole complementary pair and compulsory role retains its actual physical side and is assigned to distinct named branches. Both original skeletons fill their own exact vertex and edge bands, and either preserve the two exterior weights individually or exchange them. The two raw terminal alphabets fill just the unused bands. Assign all terminal rows bijectively to the actual indexed terminals at each host, then reverse the original indexed names to obtain the literal reversal. No removal log or cap is needed for this all-height ordinary theorem.

## 4. Compatible dense sources and caps

For a canonical final cap of width a let its fresh total be 2n, and let F₀ be the incoming width with the two D270 anchor names. In D270's full-maximum reflected cap masks the lower input and output sizes are n+1 and n−a+1. Thus at a canonical allocation the number of LU highs minus UL highs equals a. Both inherited replacements are lows; canonical lows keep tags. The sum of reflected output coordinates minus input coordinates, using the exact four masks, is a²−1. In a canonical row this displacement is d modulo two. The replacements L_(a+3),L_(a+4) contribute a+(a+1), so the fresh contribution is congruent to a. The three fresh conditions are therefore

~~~text
sum fresh q ≡ 0,   Q_H,fresh ≡ a,   sum fresh d q ≡ a  (mod 2).
~~~

For completeness the displacement sum uses T(n)+n+2+T(n+1) on inputs and T(n−a)+n−a+1+T(n+a+1) on outputs, with T(m)=m(m−1)/2. The total parity test is intrinsic to the rigid two-coordinate old-row translation: from lows and highs it must translate by (n,n−a) with 2n equal to the fresh total. At F₀≥a+6 all cap rows are canonical by D270. At smaller allowed F₀, opposite-tag LU lows remain a separate exact exception class. If their count is E, crossing balance gives Q_H,fresh+E≡a. Their exceptional sum adds M E to the mod-two comparison (M=F₀+2n−1), so sum fresh d q≡a+M E. This does not drop the literal row equations or imply positivity on the small-source exceptional branch.

The independently supplied canonical D268 unit cap exists for a=4,5,6,7 at either incoming-width parity, satisfies all three conditions, and supplies the two replacement rows. Correct the fresh host parity difference by the cap basis inside the explicit D270 cap outer bridge. No local state in the original unit cap has to be guessed. For each fresh host the unit seed costs one, the bridge at most 12 and the correction at most 21. Hence 34 at every fresh host suffices whenever the conditions hold. Independently fill the even residuals with loops. Translate the old cap operand by the shell width in raw coordinates, including each inherited replacement at its same role and actual index. The shell's fresh rows occupy the complementary four raw intervals, never the shifted old replacements. This supplies exact even-total cap reconstruction for either incoming parity.

For each h* from 10 through 13 take a=h*−6. Choose one of the four D268 exchange topologies and distribute both core and cap free pairs as actual whole same-side pairs, within the physical capacities. The cap contains the actual left exterior at L_x, its left partner H_x and a−1 cap free pairs. The source contains the inherited right exterior, one left compulsory interior, three right compulsory interiors, and three source free pairs. Use actual bijections of names on the respective sides. Test the anchored numerical core moment and all three fresh cap invariants. For a core with each quota ≥57 and a cap with each quota ≥34, these tests are necessary and sufficient within that canonical core/cap architecture and choice of placement. The condition for an actual profile is the finite disjunction over eligible choices. With an independently supplied D267 log, restore its actual pairs in reverse chronological order before attaching the cap. Every shifted offset and ordinary indexed terminal carries by D268, and the two affected designated rows are supplied at their exact replacement identities. The topology and selectors retain the source and final actual flanks.

An odd-total cap cannot use that uniform carry, and the two exchange-obstruction classes can require the preservation skeleton. The direct ordinary theorem covers both because it builds a complete allocation without a cap or a log. For sparse profiles, neither the uniform cap criterion nor the preservation route supplies a return through every mixed log. Use the exact componentwise cost test and previously accepted suppliers where applicable. The remaining complement consists of unsettled sparse physical choices and return/reconstruction interfaces after those proved domains, plus geometries outside the registered four sections.

## 5. Gate and S07 scope

Both the parity-generating operand and uniform bound are symbolic. The fixed controls certify predetermined blocks, named reconstructions and actual compatible returns, without acting as evidence for untested parity patterns. No scientific discovery was required.

This removes the all-height, all-parity dense obligation by a uniform construction. A bridge to all positive registered quotas must now address the sparse complement, such as an exact transformation that reduces it to this dense supply while preserving physical positions or an independent supplier for those roles. General spine words, absent branches, zero quotas and direct leaves remain separate geometric obligations toward every finite lobster.
