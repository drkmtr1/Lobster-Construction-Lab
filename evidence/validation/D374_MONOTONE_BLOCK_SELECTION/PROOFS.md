# Exact arbitrary-quota monotone block

Use actual host coordinates on an original with alphabet \([0,m]\), consecutive free labels \(R=[r,r+Q-1]\), consecutive required weights \(D=[d,d+Q-1]\) and \(k\) positive-quota hosts. Require \(0\le r,\ r+Q-1\le m\) and \(1\le d,\ d+Q-1\le m\). For positive quotas \(q_i\), let \(P_0=0,\ P_i=\sum_{j\leq i}q_j,\ Q=P_k\). Increasing physical host order and increasing contiguous allocation of labels are the designated monotone architecture. Quota-zero hosts contribute no block and are omitted from the active order. Their physical labels and incidences remain in the original. The all-zero residual is the empty allocation exactly when both resource inventories are empty.

## Lower and upper formulas with necessity and sufficiency

For actual lower-side hosts, assign
\[
h_i=r-d-Q+2P_{i-1}+q_i,\qquad
R_i=[r+P_{i-1},r+P_i-1].
\]
Every host is within the alphabet and strictly below \(r\) iff \(h_1\geq0\) and \(d>Q-q_k\), with the global interval guards above. In fact \(h_{i+1}-h_i=q_i+q_{i+1}\), so the positions are distinct and increasing. Then \(x-h_i\) maps \(R_i\) bijectively onto
\[
D_i=[d+Q-P_i,d+Q-P_{i-1}-1].
\]
These \(k\) pairwise disjoint intervals partition \(D\) from high to low.

Conversely, for lower-side increasing hosts \(h_i<h_{i+1}\) and any successful monotone own-block assignment, the next difference interval's minimum minus the current maximum is \(1-(h_{i+1}-h_i)\leq0\). Because the intervals are nonempty and disjoint they must descend. Their union is the consecutive \(D\), so they have exactly the displayed endpoints and force the displayed coordinates. Thus actual coordinate occurrence, side guards and exact formulas give an if-and-only-if for the specified architecture.

For actual upper-side hosts indexed in increasing order, assign the same label chunks and use
\[
h_i=r+d-1+2P_{i-1}+q_i,\qquad
D_i=[d+P_{i-1},d+P_i-1].
\]
Now \(h_i-x\) maps the label chunk in reverse numerical order to its weight interval. The side and alphabet guards reduce to \(d>Q-q_1\) and \(h_k\le m\). The adjacent height difference is again \(q_i+q_{i+1}\). For necessity the next maximum minus the current minimum is \(h_{i+1}-h_i-1\geq0\), so disjoint weight intervals must ascend and hence be adjacent in that order. This also follows by physical complement and reversing the host list.

## Full block uniqueness and exact geometry interfaces

In any compatible pool word, regardless of its order, the literal squared-difference inventory fixes
\[
2\sum_{x\in R}xh(u_x)=\sum_{x\in R}x^2+\sum_i q_i h_i^2-\sum_{d'\in D}{d'}^2.
\]
For distinct free labels and actual host coordinates, exchanging an inversion of the host word strictly increases the dot product. The sorted host word (each host repeated exactly \(q_i\) times) uniquely attains the maximum; ties inside the same host do not change its pool. If the above monotone assignment works, its dot product is that maximum. Every compatible word must equal it, without a monotonicity premise on the competing words. Thus the exact block pool count and its parity are both one. This counts actual host pools. Named sibling bijections realize the same pool and have the usual factorial multiplicity. No previous or other-band allocation is included in that count unless the full fiber has been separated or its joint coefficient computed symbolically.

A useful weighted mean is \(\sum_i q_i h_i/Q=r-d\) for the lower version, and \(r+d+Q-1\) for the upper. Indeed \(\sum_i q_i(2P_{i-1}+q_i)=Q^2\). With several positive quotas the actual support strictly straddles this mean. If the required mean is extremal among eligible actual hosts on that side, only the actual host at the mean can receive the whole block. With fixed ordered hosts, \(P_i=h_i-A-P_{i-1}\) uniquely recovers possible consecutive quotas from geometry, with \(A=r-d-Q\) below and \(A=r+d-1\) above. The final checks require positive increments, \(P_k=Q\), exact actual incidences and both literal inventories. [Given-original application](INVERSE.md)

D344 already represents arbitrary literal interval programs, and its one-anchor band is the one-host endpoint of this geometry. D357 and D360 already supply the moment identity and extremal uniqueness. D361 provides affine endpoint guards for fixed architectural templates. D371 uses antitone largest-first forcing and binary support, while D373 uses reflected parity and precise cut expansion. The contribution here is the exact converse and closed coordinate formulas for this same-side monotone interface, plus independently built and inverse-selected placements at the proved scopes. No historical novelty or ordinary-union enlargement is asserted. [D344](../D344_NESTED_CORE_GAP_ALLOCATION/PROOFS.md) [D357](../D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md) [D360](../D360_QUOTA_AWARE_RANK_GAP_SELECTION/PROOFS.md) [D361](../D361_AFFINE_BOUNDARY_MATCHING_SELECTION/PROOFS.md) [D371](../D371_JOINT_MOMENT_BINARY_SPECTRA/SUPPLY.md) [D373](../D373_REFLECTED_CUT_EXPANSION/SUPPLY.md)
