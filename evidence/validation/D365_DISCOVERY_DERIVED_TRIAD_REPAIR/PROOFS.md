# D365 exact three-host exchanges and balanced discrepancy

## 1. Physical move and exact sign conditions

Let the selected labels be x<y<z. Put p=y−x and q=z−y. The actual host coordinates are u=a, w=a+q+δ, v=a+p+q+δ+ε. The six coordinates must lie in [0,m] and be pairwise distinct. Besides p,q>0, the host-only conditions are q+δ≠0, p+ε≠0, and p+q+δ+ε≠0. If u<w<v is desired, require q+δ>0 and p+ε>0. The cross conditions are exactly that none of the nine differences from the three host coordinates to the three selected label coordinates is zero. Each host owns the stated real pendant position in the input. Rotate the labels on those positions to send x,y,z from (u,v,w) to (w,u,v). No edge is rewired. The labels are permuted and each host keeps the number and the names of its original leaves.

With τ=a−x the signed differences, indexed by free label, are

```text
O = (τ,       τ+q+δ+ε, τ−p+δ)
N = (τ+q+δ,   τ−p,     τ+δ+ε)
N − (O₂,O₃,O₁) = (−ε,−δ,δ+ε).
```

All six used differences have one common positive sign exactly when τ is strictly above the greatest element of {0, −q−δ−ε, p−δ, −q−δ, p, −δ−ε}. They have one common negative sign exactly when τ is strictly below the least element. Under either common sign the sum of absolute weights is unchanged, and the absolute weight multiset is unchanged exactly when δ=ε=0. To see necessity, coincidence of signed weights cannot match used old and new incidences sharing a host or sharing a label. In each case equality would identify two distinct coordinates. Thus the only possible signed matching for (N₁,N₂,N₃) is (O₂,O₃,O₁), even if the old weights repeat. Equal magnitudes under one common sign give that same signed matching. The three displayed corrections then vanish. Sufficiency follows from the cyclic identity. D363's subtraction grade is unchanged in the common-sign regimes. Positive signed differences contribute zero grade. Negative signed differences contribute exactly one at each participating positive-coordinate host and none at a zero host, with the same three hosts in both states. [D363 grade and exterior convention](../D363_REFLECTION_INVOLUTION_NONVANISHING/PROOFS.md)

Numerical complementation preserves actual absolute differences and turns every signed difference into its negative. Reversing the increasing order of selected labels exchanges the orientations of the three-cycle. More explicitly the reflected inverse, read in increasing reflected labels, exchanges p and q and δ and ε, and has new offset −(τ+δ+ε). The formulas can be used in either orientation. The positive-host restriction in the subtraction grade still applies after complementation.

With mixed signs, signed total equality holds in every case. The absolute total is preserved exactly when the sum of negative parts max(0,−d) is the same for O and N. This follows from |d|=d+2 max(0,−d) termwise. The signed matching argument no longer applies to absolute multiset equality. For fixed local coordinates (x,y,z)=(0,2,6), (u,v,w)=(1,4,3), signed triples (1,2,−3) and (3,−1,−2) have equal absolute spectra and different negative counts, with δ=−2 and ε=−1. With (u,v,w)=(1,5,3) the signed triples are (1,3,−3) and (3,−1,−1). Their signed totals agree while their absolute totals are seven and five. These are local arithmetic examples on distinct positions and establish no all-original supply.

When δ=ε=0 and the six used signs agree, there are exactly two acceptable assignments on these three labels and these three slots with the outside fixed. The three unused incidences have signed differences x→v at τ+p+q, y→w at τ+q−p, and z→u at τ−p−q. For τ>p, x→v is larger than any required magnitude. If z→u is used, x→w and y→v are forced and duplicate τ+q. For τ<−q, z→u exceeds every required magnitude in absolute value. If x→v is used, y→u and z→w are forced and duplicate |τ−p|. In either sign, after excluding x→v and z→u, choosing y→w forces x→u and z→v and duplicates |τ|. The remaining six allowed incidences have precisely the two rotating assignments, with identical spectra and grades. This proves a fixed-outside factor of two. It supplies no pairing of an entire fiber unless all its other allocations also fall into such paired classes.

## 2. Physical split and merge

Take p=1, δ=1, ε=0. Under the same physical distinctness and range conditions,

```text
O = (τ, τ+q+1, τ)
N = (τ+q+1, τ−1, τ+1).
```

Distinctness rules out τ=−1,0,1 and any cross coincidence. In this specialization the full list of excluded offsets is {0,1,q+1,−1,−q,−q−1,−q−2}, with repetitions identified. Indeed the free offsets are 0,1,1+q and the host offsets are 0,q+1,q+2. Their difference set is the stated list. Thus k=|τ|≥2, the third weight |τ+q+1| is preserved, and the two changed copies of k become k−1,k+1. The third weight may equal one of the displayed weights and still contributes its unchanged occurrence. The physical range gives k+1≤m. The inverse label rotation merges k−1,k+1 into two copies of k. The sign of the third difference is irrelevant to this exact split because its signed value is unchanged. Every changed letter still occupies one of the same three real pendant positions.

## 3. Zero boundaries and the potential

Use arbitrary actual original-alphabet bijection f. Let M_j be the actual multiplicity of weight j, e_j=M_j−1, and extend e by zero outside [1,m]. Since the original tree has exactly m edges, Σe_j=0. The balanced total condition is Σj e_j=0. For every integer k define λ_k=Σ_(j<k)(k−j)e_j. Then λ_k=0 for k≤1 and, at balance, also for k≥m. The second statement follows by writing λ_k=kΣe−Σj e when k≥m, including the zero term j=k. A single summand (k−j)_+ has second difference one at k=j and zero at all other k. Therefore

```text
e_j = λ_(j−1)−2λ_j+λ_(j+1).
```

Conversely a finite sequence supported at k=2,…,m−1 yields a zero-mass and zero-first-moment vector by this identity. The summed constant and linear coefficients telescope. The inverse is unique, because a finite sequence of zero second difference is affine and hence zero. In addition e_j≥−1 is needed for nonnegative multiplicity. That numerical constraint entails neither a named labeling nor a legal move. For a balanced original `P=Σ_k |λ_k|` is a nonnegative integer and P=0 holds exactly when all actual weights occur once.

A split at k changes e by the second difference of a unit at k. Hence only λ_k increases by one. It strictly lowers P iff λ_k<0. A merge strictly lowers P iff λ_k>0. The exact change is one in magnitude and is never zero for an integer λ_k. Algebraically a split needs M_k≥2, and a merge needs M_(k−1) and M_(k+1) positive. The physical move additionally needs the actual leaf/host positions, all coordinates and the stated signed formulas. The quota count and both global alphabets remain within the original model. A closed independently initialized family of such strict moves would terminate after at most its initial P. No bounded-width or all-state closure is used here.

With D336's threshold discrepancy D_j=Σ_(i≤j)e_i, λ_(k+1)−λ_k=D_k. If an actual move has edge-threshold flux F, formed as old minus new cumulative multiplicity, then D'=D−F and λ'_k−λ_k=−Σ_(j<k)F_j. The sum of F is the change in total weight. This identifies the second integrated potential while preserving the exact scope of D336's first discrepancy norm. [D336 exact flux](../D336_TAIL_DEFECT_TRANSPORT/PROOFS.md#compression-discrepancy-and-exact-local-flux)

A broader equal-total two-weight operation also has an exact test. If the ordered used weights a≤b move to a−t,b+t for integer t>0, the change to λ_k is the nonnegative tent `T_k=max(0,min(t,k−(a−t),(b+t)−k))`. It follows by subtracting the four ramp functions in the definition of λ. The inward inverse subtracts this tent. In both directions the exact ΔP is the sum of the pointwise absolute-value changes; the change depends on the whole tent, not just its midpoint. A sufficient condition for strict decrease is that the signed tent oppose λ on its support, have magnitude at most twice |λ| at each site, and strictly decrease at least one of those magnitudes. For two actual leaf labels on the same side of two distinct hosts, their transposition has equal signed total and stays on that side. The two new absolute weights are an inward or outward redistribution of the same sum, or the same pair in another order. Thus its actual named incidence data and this tent test give an exact local consumer.

There is a different unconditional numerical descent for balanced weight lists. Match the sorted list w_i to i as in D336. If it differs from the target, equal total gives some occurrence w_i>i and another w_j<j. A numerical unit transfer reduces the cost of this matching by two. Monotone sorted matching minimizes Σ|w_i−i| by exchanging out-of-order matches, so the new sorted cost drops by at least two. This preserves positive weights in [1,m]. A physical sufficient condition is two same-side leaf labels on hosts whose coordinates differ by one, with their current ownership making the overweight occurrence decrease and the underweight occurrence increase. The swap realizes exactly the opposed unit changes. The condition demands selectable actual edge occurrences. Numerical descent alone cannot select those occurrences.

## 4. An independently initialized obstruction to elementary descent

For m≥5, take the named six-vertex path in order `4,0,5,1,2,3` and, if m>5, add one actual leaf named j at vertex 0 for each j=6,…,m. The names are used here also as the initial numerical coordinates. This is a caterpillar: the actual nonleaf path is 0–5–1–2. Every added leaf has weight j. The path weights are 4,5,4,1,1, so e=(1,−1,−1,1,0,…). The mass and first moment are both zero. The only nonzero λ are λ₂=λ₃=1. No split can improve P, since λ has no negative entry. A merge at 2 needs a weight 3, and a merge at 3 needs a weight 2. Both are missing. Hence there is no improving elementary step even at the numerical multiset level, and every legal elementary step raises P. This survives without any restriction on how a physical split or merge is realized.

There is an independent wider move on the same named original. Exchange the two actual pendant labels 4 and 3 at the endpoints named 4 and 3. Their hosts retain labels 0 and 2. The weights (4,1) become (3,2), with every other weight unchanged. The actual original is then graceful. The inward tent has height one at both 2 and 3. This is an obstruction to all-state elementary descent rather than to wider renewal. It occurs on an already supplied caterpillar domain and gives no residual exclusion. The independent balanced and triad-available supplies and a broader bank obstruction are developed separately. [Structural supply](SUPPLY.md)
