# D349 heterogeneous odd-corridor multi-port renewal

## 1. Exact geometry and two independent permutations

Use the genuine p-low sweep. Process the P actual off-path core leaves b_i at p, follow the bare path of length 2v+1 to q, then process the D actual off-path core leaves d_j at q. The remaining actual k-edge suffix has an internal packing with T holes. All other prefix receipts are zero. Set s=2v+1+P+D+k, U=s−P and W=ΣA_i=ΣB_j, with positive actual quotas.

The b_i are removed high at raw ranks s−i+1. From [0,U] the path has v+1 low moves and v high moves, ending at active-high q=U−v. Therefore the d_j are removed low at v+j. The retained interval is [v+1+D,U−v] of length k. Each corridor low gap g∈[1,v+1] is at event P+2g−1 with old difference D_g=U+2−2g. Each high gap h∈[U−v+1,U] is at event P+2(U−h+1) with D_h=2h−U−1. Both sets strictly precede the suffix in removal order. The gaps straddle its retained interval.

Use width W in each selected gap and require D_h>D_g. The two missing bands start at D_g+T and D_h+T+W. The low source is g+t−1 and high source h+W+T+t−1 for t=1,…,W. The stretched labels of b_i and d_j are s−i+1+T+2W and v+j+W. The suffix is translated by W, preserving its internal differences. Subtract the source from b_i, or d_j from the high source, then subtract the target band's first value and add one. Routing low sources to b_i in the high target band and high sources to d_j in the low target band gives respective relative indices
\[
 W+1-t+\alpha-i,\quad t+\beta-j,\qquad
 \alpha=s+U+3-g-2h,\quad \beta=h+2g-U-v-2.
\]
Reverse the first source index. The remaining questions are two separate exact translation permutations on [1,W]. Summing each permutation gives αW=ΣiA_i and βW=ΣjB_j; both means must be integral. Put y=h−U. The equations then give
\[
 3g=2v+1-P+\alpha+2\beta,\qquad 3y=2P+4-v-2\alpha-\beta.
\]
Their common integrality condition is v≡1−P+α−β modulo three. The physical guards are v≥1, 1≤g≤v+1 and 1−v≤y≤0. Equivalently these are v≥1 and
\[
 2v\ge P+2-\alpha-2\beta,\quad v\ge\alpha+2\beta-P-2,\quad
 v\ge2P+4-2\alpha-\beta,\quad 2v\ge2\alpha+\beta-2P-1.
\]
The strict target ordering follows when these integers exist: D_h−D_g=2(g+y)−3 and 3(g+y)=v+P+5−α+β≥7. Every sufficiently large v in the indicated congruence class satisfies the physical guards for fixed port counts and means.

This proves necessity and sufficiency of the two actual quota permutations and the gap guards in the declared two-band architecture. The reconstruction gives both complete earlier bands and the unchanged downstream inventory, with each sibling assigned only at its actual physical host. Complementing the local retained interval gives the other polarity. Neither equal totals nor the moments alone prove permutation feasibility. For exactly two positive hosts on either side, their weighted mean is strictly between 1 and 2 in either order, so the two-band scheme fails at every physical length for that arity.

## 2. Translation packets, fixed-shape dilation and a reserve

A consecutive block of length p+q realizes q uses of step +p and p uses of −q. Rotate its first q positions forward by p and its final p positions back by q. Such blocks can be placed disjointly and the actual identity color fills unused positions. D345's normalized residue rotations give stronger exact capacity for just those two nonzero steps with optional identity. Its minimal zero-sum packets handle additional signed steps under actual width and reserve conditions.

For arbitrary fixed positive quota profiles on each side, assume integral means and equal totals. On one side transport positive integer step masses p a_p to negative masses q b_q, with nonnegative integer flows γ_(p,q). Greedily debit two remaining margins to obtain the exact row and column sums. Choose a common integer λ divisible by each p q from both sides, using λ=1 for empty supports. Take λγ_(p,q)/(pq) rotations of that type, and fill the scaled identity quota by fixed points. The two translated inventories use precisely the scaled quotas, since the frequencies of +p and −q come from their row and column masses. Scaling preserves both means and the physical gap equations. This is an independent supply for the actual dilated proportions, with no surplus-width requirement.

An alternative undilated sufficient reserve depends only on step range. Let a be the largest positive step and b the largest negative magnitude on one side. In a nonempty balanced nonzero support both exist. The greedy transport has at most a+b−1 positive entries, since each move exhausts at least one remaining row or column. Take floor(γ/(pq)) rotations at each cell. The residual integer step multiset is balanced and its size E is strictly less than Σ_(γ>0)(p+q)≤(a+b−1)(a+b). Partition it into minimal zero-sum packets. Each has at least two steps and fits in at most a+b consecutive positions by D345. Thus the identity quota
\[
 (a+b-2)\left\lfloor\frac{(a+b-1)(a+b)-1}{2}\right\rfloor
\]
suffices to pay every unused position, with sharper actual packet spans also valid. An all-identity side needs no reserve beyond its own cells. Any added identity receipts must be the actual quotas, and equal totals on the two sides remain required.

## 3. Independent unbounded arities at fixed length

For the Director's candidate use P=1, D=2r+1, A_1=W, B_(r+1)=w0 and B_(r+1−d)=B_(r+1+d)=d c_d for 1≤d≤r, choosing every w0,c_d positive. Then α=1 and β=r+1. If v≥2r and L0=(v+r)/3 is integral, g=2L0+1 and y=1−L0. Since 1≤L0≤v and 2L0≤v, both physical ranges hold, and the old gap difference is 2L0+1>0. The earlier host takes the whole reversed block. Each ±d pair uses c_d disjoint width-2d rotations and the actual midpoint uses w0 fixed points. This proves the stated arbitrary-arity construction.

An asymmetric undilated family uses P=1, D≥3, β=2 and α=1. Choose B_2,…,B_D independently positive and set B_1=Σ_(j=3)^D(j−2)B_j. For each j≥3 use B_j width-(j−1) rotations with step +1 on j−2 cells and −(j−2) once. Use B_2 fixed positions. The whole moment-feasible positive profile set at mean two is supplied directly. The gaps g=(2v+5)/3 and y=(2−v)/3 are admissible for every v≥2, v≡2 modulo three, including the actual length five independently of D. Reversing the steps gives the mirror permutation construction at mean D−1, with the separate physical guards.

Both arities can be arbitrary at one fixed physical length. For P,D≥3 take α=P−1 and β=2. Require A_P=Σ_(i=1)^(P−2)(P−1−i)A_i and B_1=Σ_(j=3)^D(j−2)B_j. On the earlier side pair each +p with −1 via its width-(p+1) rotation. On the later side use the preceding +1 and −q construction. The identity quotas A_(P−1),B_2 fill their own cells, and may be chosen to balance totals if they are parameters of the original. Under actual equal totals, both full moment-feasible profiles are supplied. The gaps are g=(2v+4)/3 and y=(4−v)/3 for v≥4, v≡1 modulo three. In particular at corridor length **nine**, g=4,h=U for every P,D,k,T. This supplier accommodates independent heterogeneous nonpivot magnitudes with the two stated balances and no extra reserve or dilation.

These independently chosen modules renew the compatible internal suffix interface backwards through any finite list of eligible modules and bare zero-quota connectors. If an endpoint is shared, use distinct actual designated leaves in the stipulated event order. An initial actual core leaf requires its positive original quota, which can be an exterior receipt at the rank-zero host. The terminal base can be an empty suffix at quota-zero q, or a final bare path supplying its terminal host from the last gap. Every module retains its own two equal total demands and compatibility conditions. Arbitrary unequal totals and general independent suffix selection are outside this supplier.

Every displayed positive two-band exchange has no closed cut inside its own active span. The first b_1 triple crosses from its removal to just before the later of the two gaps, and the last d_D triple crosses from the earlier gap to just before its own removal. The intervals cover all intervening cuts. This forces one segment to carry all P+D actual positive module ports for the displayed witness. The separate adaptive obstruction applies to every N witness on its original family. [Boundaries](BOUNDARIES.md)

D348 is the P=D=1 equal-width specialization on its eligible lengths. D329/D330 use actual bank-color permutations, equal support or a compensating reserve. Here the physical nested gaps are selected on the same named corridor and the exchanged translation permutations use their own bands. D295/D296 retain their residue-layer, scale and bounded-frontier hypotheses. D345 supplies the elementary packet rotations and reserve methods. [D348](../D348_CHRONOLOGICAL_GAP_COMPRESSION/COVERAGE.md) · [D329](../D329_MIXED_QUOTA_RESOURCE_CYCLES/PROOFS.md) · [D330](../D330_CROSS_SECTION_RESOURCE_TRANSPORT/PROOFS.md) · [D295](../../../research/D295_RESIDUE_LAYER_INFLATION.md) · [D296](../../../research/D296_NONUNIFORM_AFFINE_STRIPS.md) · [D345](../D345_SIGNED_DISPLACEMENT_CYCLES/PROOFS.md)
