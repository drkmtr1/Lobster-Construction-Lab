# D379 symmetric compression and ordinary positivity

## Supplied-frame theorem

Let the actual original base have m edges, and let B contain the actual nonleaf core C and any designated retained actual pendants. Each vertex outside B is a pendant of its actual host u, with old physical quota q_u. Let h be injective into [0,m] on B with positive distinct actual B-edge differences. Choose an integer cut p in [1,m] and a receiver U in C with h(U)≥p. Adjoin L actual named pendants at U and retain the other vertices and incidences. Define h_L by shifting old coordinates ≥p by L. Write a=h(U)−p, K=Σ_{u≠U}q_u and H=8(m+1)(K+2). Then for every integer L≥H,

```
N_L>0  iff  N_(L+2)>0,
```

where N counts allocations of the entire free label and difference inventories to actual host pools. A base solution at L=0 is not a premise. The cut need not cross a terminal suffix. There is no assumption of band separation, prior positivity, oddness, or a prescribed numerical coordinate for U within its bank.

### Literal normalized geometry

The shifted old coordinates and [p,p+L−1] partition [0,m+L]. The old unused labels retain their identities under the shift, and the new rows have x=p+s with 0≤s<L. For any two old coordinates with old distance w, the new distance is w on the same side, L+w across the cut. In particular all B differences remain distinct for L≥m, as each class is internally injective and the crossed minimum is at least L+1>m. The residual difference alphabet is [1,m+L] minus these actual B differences. With k=L+a−d it becomes [a−m,L+a−1] minus their normalized holes.

For a new row s, its normalized column at a high-side host u is s+η_u, where η_u=h(U)−h(u). At a low-side host it is L−1−s+β_u, where β_u=a−p+h(u)+1. This follows by using the actual host-minus-label distance on the high side and the label-minus-host distance on the low side. For U, η_U=0. We have |η_u|≤m and 1−m≤β_u≤m−p, since 0≤a≤m−p and h(u)≤p−1 on the low side.

For an old row assigned to any actual host, and for each actual B hole, the normalized column is a−w for a crossed old distance w and L+a−w otherwise. Therefore all of these lie in [a−m,a−1] or [L+a−m,L+a−1], respectively. The old rows are reasoned about by their original labels x, even when the chosen old receipt goes to a different side under a different allocation. There are at most K non-U receipts among the new rows.

### Compression and finite margins

Take deletion indices c, c'=L−1−c with m+1≤c≤floor((L−2)/2). They lie strictly between the old column end regions: the lower region ends at a−1≤m−2, and the upper region begins at L+a−m≥L−m, whereas c'≤L−m−2. Forbid |s−c|≤m or |s−c'|≤m for each non-U new-row index s. Each such row forbids at most 4m+2 values of c. The admissible interval contains floor((L−2)/2)−m candidates, at least 4(m+1)(K+2)−1−m=(4m+4)K+7(m+1) when L≥H. The clean pair is distinct and both rows are U receipts with normalized columns c,c'.

On the normalized column interval and new row interval delete c,c' and apply F(t)=t−1[t>c]−1[t>c']. This gives the complete corresponding interval for length L−2. The low end is unchanged and the high end moves down by two. In particular all literal B exclusions and old-receipt columns correspond by their old distances, and the shifted old unused labels use the same original labels with shift L−2. The U identity survives. For each remaining high-side non-U arc, s and k=s+η_u are on the same side of each deletion boundary because |η_u|≤m and s is clean. Thus F(k)−F(s)=η_u.

For a low-side arc put s*=L−1−s, which is also clean. The deleted pair is a reflected pair. The indicators for the two deletions evaluated at s and s* sum to two, since neither index equals a deletion. Consequently F(s)+F(s*)=L−3. Since k=s*+β_u and |β_u|≤m, F(k)−F(s*)=β_u even if k is outside the new row interval. This proves F(s)+F(k)=L−3+β_u, precisely the new reflected relation. Every remaining arc is literal and both inventories are used once. The U pool loses two receipts and all other physical quotas are preserved. This works whenever the chosen clean pair exists and L−2≥m. In the stated equivalence use it from L+2 to L.

### Insertion and reconstruction

At length L choose r from the same candidate interval and insert before r and L−r. Forbid non-U s at distance at most m from either boundary, ruling out at most (4m+2)K choices by the same count. Use G(t)=t+1[t≥r]+1[t≥L−r]. The two unused positions in the enlarged index ranges are r and L−r+1. Lower end columns are unchanged, upper end columns increase by two, and old labels use the shift L+2. High-side offsets are unchanged because no relevant arc crosses an insertion boundary. For s*=L−1−s, the identities 1[s≥r]+1[s*≥L−r]=1 and 1[s≥L−r]+1[s*≥r]=1 give G(s)+G(s*)=L+1. Cleanliness of s* and |β_u|≤m give G(k)−G(s*)=β_u, so the required new reflected sum is L+1+β_u. Insert the two identity arcs at the vacant positions, both with actual color U. All quotas and literal resources are correct at length L+2.

For each pool assign its surviving labels bijectively to the named unassigned siblings of that actual host. The previously designated pendants keep their shifted labels and are never reassigned. The deleted receipts need not previously have been assigned to the particular two appended names being removed. The arithmetic produces the right pool sizes for those actual remaining names. At every step the two inventories and the unchanged B incidences give an ordinary graceful certificate by D357. A concrete representative is L if L<H, otherwise H+((L−H) mod 2). Lifting a positive representative needs only repeated insertion and actual named reconstruction. The reverse direction uses repeated deletion. Choice depends on the word, so these are existence transports and do not assert count equality, parity transport, or a bijection of entire solution sets.

If U lies below p, reflect the base through x↦m−x, take the cut m+1−p, and apply the high-side result. Reflection through x↦m+L−x conjugates the stretched labelings exactly. No new side constraint is needed if p=1 or p=m. K=0 gives no exceptional rows. Hosts with no old quota other than U never occur as residual colors. A cut through an unsuitable supplied placement may give inadmissible small L and says nothing about untested placements of the original.

Period two can be needed for existence on the chosen frame. Start with a double star of size three, put its two core centers at 0 and 3, give both one pendant, and stretch the upper center at any cut between them. For M=3+L the free label and weight sets are [1,M−1]. The single low-center receipt x can replace the high-center weight M−x only if x=M−x. Thus the fiber is positive precisely when M is even. This scoped obstruction follows from the two-host reflection used in D357.

### Exact fixed control

On the specified double star at L=20 the centers are 0 and 24. The low host takes 3 and 21, which are complementary through 24. Those two low weights replace the same two omitted high weights, leaving every difference 1,…,24 exactly once across the actual original edges. The non-U new rows are 1 and 19. Deletion at 8 and 11 removes U labels 10 and 13 and their weights 14 and 11. The compressed centers are 0 and 22 and the low pool is {3,19}. Insertion before 8 and 10 restores the two corresponding slots and the literal original frame.

## Prior scope and implication toward M01

[D296 §§1–3](../../../research/D296_NONUNIFORM_AFFINE_STRIPS.md) gives effective semilinearity for supplied affine templates via finite folded strips. Here the elementary symmetric deletion/insertion proves an explicit period dividing two for positivity, with H a closed-form bound for fixed off-receiver quotas. D296 also gives examples of independent paired growth in its declared geometry. [D345 §§1–4](../D345_SIGNED_DISPLACEMENT_CYCLES/PROOFS.md) establishes actual colored resource permutations and quota-dependent signed translation packets. Here the proof transports literal assignments including reflected arcs, cross-band use and old end receipts. [D355](../D355_ADAPTIVE_RANK_GAP_INDUCTION/PROOFS.md) characterizes indexed lifts from supplied sources and records the adaptive selection gap. D379 does not require a graceful solution in an earlier stretching stage if a positive representative can independently be supplied. [D357](../D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md) supplies the exact named allocation-to-certificate implication. [D378](../D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/PROOFS.md) gives stronger count and parity information for its guarded separated geometry. The conclusion here is weaker in evidence type and applies to a wider class of fixed frames. No historical priority claim follows.

For a given original, remove some actual receiver pendants to make a recognizably smaller base with the same core. Supply B, its ranks, and the cut independently. If a positive representative is established, the theorem supplies the exact target along this one-coordinate ray. Joint availability of the actual cut, physical receiver, representatives, and compatible allocations across arbitrary cores and independently varying quotas remains the barrier. The bounded comparison tests this missing geometric selection relationship at small widths. It does not test the tail theorem.
