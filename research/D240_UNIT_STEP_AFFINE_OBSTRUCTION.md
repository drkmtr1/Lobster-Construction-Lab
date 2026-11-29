# D240 — Obstruction to the registered unit-step affine core

**SYMBOLICALLY PROVED.** No core in the exact D239 order-stable, constant-parity, integer unit-step affine hub-zero model supplies the entire ray \(T_k=[[5],[1,1],[1]^{17+2k},[5]]\), \(k\ge 0\). This resolves the proposed D239 coefficient search negatively within its registered model. The original proposal is preserved. It was never implemented or executed. Project instructions remain v17.

## 1. Reduce the named target to the two exact inventories

At each \(k\), use the D237 genuine pairs on the two spine ends and at every branch center with its first terminal. Each flank's other four terminals form its two named sibling pairs. The two genuine spine pairs give the two auxiliary hubs. There are two flank-parent vertices, two even-side unit branch vertices, \(17+2k\) odd-side unit branch vertices and four extras. Each extra has its own actual flank-parent edge. Thus there are \(27+2k\) auxiliary vertices and \(n=26+2k\) edges, and \(m=2n+1=53+4k\) original edges.

Give auxiliary hub zero to the physical odd side, and denoted index \(H\) to the physical even hub. Write \(a,b\) for the actual even and odd flank parents and \(x_1,x_2\) for the two even-side unit indices. Let \(S=\{a,x_1,x_2\}\). Let \(E\) be the four extra indices and \(D_E\) the multiset of their four actual auxiliary differences to their own parents. The nine positive indices for \(H,a,b,x_1,x_2,E\) are distinct and exhaust the fixed positive roles. The remaining \(n-9=17+2k\) positive indices can be assigned in increasing order to the named odd-side unit branches. Those attachments and the attachment of \(b\) at hub zero use the indices themselves as differences. The hub edge uses \(H\). The other genuine auxiliary attachments use \(H-x\) at \(x\in S\), since the model places all three below \(H\). Exact difference exhaustion is therefore equivalent to
\[
\{H-x:x\in S\}\uplus D_E=S\uplus E.
\tag{1}
\]
This equation is a multiset equality, so a repeated actual pendant difference cannot be hidden. Its right-hand labels are distinct.

Auxiliary gracefulness and exact closure of \(E\) under the four maps \(\tau\) are jointly necessary and sufficient for the D237 complementary-pair lift. The indices \(i\) lift to \(2i\) and \(m-2i\), and each auxiliary edge gives one doubled difference. The remaining odd differences from the extra attachments supply precisely those missing from the genuine matching if and only if their \(\tau\)-indices permute \(E\). This retains the actual sibling attachments, genuine edges and unit counts. Reversing the physical section names with the labels carried along preserves every named edge difference. No auxiliary edge is allowed to stand for a further operation on the target. [D237 exact lift](PAIRED_MATCHING_ODD_INVENTORY_CLOSURE.md#2-exact-lift-and-converse) · [D239 original proposal](../evidence/validation/D239_STRUCTURAL_SUPPLY_AND_RELIABILITY/DISCRIMINATOR_PROPOSAL.md).

## 2. Coefficients and an exhaustive slope classification

Each fixed index is \(ck+d\). Its values at \(0,1\) imply \(c,d\in\mathbb Z\). Boundedness by \(1\) below and \(26+2k\) above for all integer \(k\ge 0\) gives \(c\in\{0,1,2\}\). The fixed relative order makes all signed differences in (1) affine, including the actual absolute pendant differences. Constant parity of each extra/parent sum makes its \(\tau\)-image affine as well.

For two finite lists of affine functions, pointwise multiset equality on the whole integer ray is equivalent to equality of the multisets of slope/intercept pairs. For large enough \(k\), sorting either list agrees with lexicographic sorting by slope and then intercept. Equal ranks agree at all sufficiently large integers and therefore have the same two coefficients. The converse is immediate. This applies to both (1) and the four \(\tau\)-images. In particular closure gives a single permutation of the four extra functions. An index permutation chosen separately at each order cannot evade the argument, since the four extra functions are distinct and every one of their coefficient pairs occurs once.

Let \(\eta,\alpha,\beta,\xi,\zeta\) be the slopes of \(H,a,b,x_1,x_2\), respectively. An extra with slope \(e\) at a parent of slope \(p\) has \(e+p\) even, by constant parity. Its image slope is either \((e+p)/2\) or \(2-(e+p)/2\). Exactly the extras at slope-one parents have slope one: odd \(p\) forces \(e=1\), and even \(p\) forces \(e\) even. Each slope-one extra feeds a slope-one image. These already fill all slope-one image slots of the permutation, including the case of no such extras. An even parent and extra with different slopes would also feed a slope-one image, which is impossible. Thus every extra has its own parent's slope, and all four pendant differences are constant.

Taking slopes and then sums in (1) gives
\[
\{\eta-\alpha,\eta-\xi,\eta-\zeta,0,0,0,0\}
=\{\alpha,\alpha,\alpha,\beta,\beta,\xi,\zeta\},
\qquad
3\eta=4\alpha+2\beta+2\xi+2\zeta .
\tag{2}
\]
The fixed placement below \(H\) implies \(\eta\ge \alpha,\xi,\zeta\). The sum equation forces even \(\eta\). If \(\eta=0\), nonnegativity in the sum equation forces all other slopes to be zero. If \(\eta=2\), compare the multiplicities of slope one in (2). The contributions from \(\xi,\zeta\) cancel, since \(2-\xi=1\) exactly when \(\xi=1\), and likewise for \(\zeta\). The remaining equality is
\[
\mathbf 1_{\alpha=1}=3\mathbf 1_{\alpha=1}+2\mathbf 1_{\beta=1}.
\]
Neither parent has slope one. The option \(\alpha=2\) exceeds the sum budget of 6. Hence \(\alpha=0\) and \(\beta+\xi+\zeta=3\). The only options are \(\beta=0,\{\xi,\zeta\}=\{1,2\}\) or \(\beta=2,\{\xi,\zeta\}=\{0,1\}\). Both meet the entire slope multiset, so the precise possibilities are:

| Parent slope case | Remaining possibilities |
| --- | --- |
| Both parents constant | All slopes zero, or \(\eta=2\) and the unit slopes are 1 and 2 |
| Right parent slope two | \(\eta=2,\ \alpha=0,\ \beta=2,\ \{\xi,\zeta\}=\{0,1\}\) |

The two constant-parent subcases use the same elimination below. This refinement of the slope classification adds no assumption.

## 3. Eliminate the constant-parent case

Every extra and both parents are constant. A reflected image has slope two and cannot occur. Direct closure at parent \(p\) is the map \(F_p(u)=(u+p)/2\). A fixed point is \(u=p\), forbidden by distinctness. The cycle types \(1+1+1+1,\ 2+1+1,\ 3+1\) all include a fixed point. In a same-parent two-cycle, \(F_p\) would preserve the distance between two distinct indices while halving it. In a mixed-parent two-cycle \(u\to v\to u\) with parents \(p,q\), the equations give \(u-p=2(u-v)\) and \(v-q=2(v-u)\). The two actual pendant differences both equal \(2|u-v|\). Thus type \(2+2\) is impossible regardless of how the parents are distributed.

The remaining cycle type is a four-cycle and the parent word is \(ABAB\) or \(AABB\) up to rotation. In the alternating word, the same composition \(F_B\circ F_A\) permutes the two indices with parent \(A\). It multiplies distances by \(1/4\), which precludes preserving the distance of that pair. In the clustered word, subtract the first parent \(a\) from every index and both parents. This preserves differences and commutes with direct averaging. The translated parents are \(0\) and \(B=b-a\ne0\), of either sign. The first index \(u\) in the word \(AABB\) returns under the four steps as \(u/16+3B/4\). Therefore the four translated indices in cycle order are \(4B/5,2B/5,B/5,3B/5\). Subtracting the actual translated parents gives signed pendant differences \(4B/5,2B/5,-4B/5,-2B/5\). The absolute differences repeat. If any of the required indices is nonintegral the model has already failed, and the repeat argument excludes all integral instances. This completes the constant-parent case independently of the hub or unit intercepts.

## 4. The remaining slope pattern forces an exact core

Continue with \(\eta=2,\alpha=0,\beta=2,\{\xi,\zeta\}=\{0,1\}\). Put \(A=a\), write \(X\) for the constant left unit index and \(Y\) for the slope-one left unit index. The only slope-one term on the left of (1) is \(H-Y\), and the only slope-one term on the right is \(Y\). Thus \(Y=H/2\), including its intercept. An odd intercept of \(H\) would already fail integrality. The two slope-two terms on the left are \(H-A,H-X\), and the only slope-two terms on the right are the two right extras. Hence the right extras have exactly those two functions, without prescribing their order. Write the slope-two right parent as \(H+D\) for a constant integer \(D\), of either sign. Write \(m=2H+K\). The slope cancels, so \(K\) is a constant integer. Since \(H\le n=(m-1)/2\) and \(m\) is odd, \(K\ge1\) is odd.

A direct image stays in its parent group, with slope zero on the left and two on the right. A reflected image changes the group. Equal group sizes and bijectivity require the same cross count in each direction. With zero crosses, the direct contraction at each parent would permute its two distinct extras. With two crosses in each direction, the same composition of the two reflected maps would permute the two left extras. At each fixed \(k\) it multiplies distances by \(1/4\). Both are impossible. With one cross in each direction, a fixed point would be internal and direct, hence equal to its own parent. A mixed two-cycle would use the only outgoing and incoming crossing in each group. The two leftover indices, one in each group, would then have to be fixed. Likewise a three-cycle leaves a fixed point, and there is no other fixed-point-free cycle type on four points except \(2+2\) or a four-cycle. Thus a single four-cycle survives, with the word \(AABB\).

## 5. Close the four-cycle

Start at the left extra whose image is direct at \(A\). Denote the two left extras in cycle order by \(A+2s,A+s\). This form follows from the actual averaging equation. Here \(s\) is a nonzero integer of either sign. Denote the two right extras in cycle order by \(H-C_1,H-C_2\), so \(\{C_1,C_2\}=\{A,X\}\) and \(A\ne X\). Substitute the actual parents \(A,H+D\) and \(m=2H+K\) in the three remaining transitions:
\[
\begin{aligned}
H-C_1 &= (2H+K-(A+s)-A)/2,\\
H-C_2 &= ((H-C_1)+(H+D))/2,\\
A+2s &= (2H+K-(H-C_2)-(H+D))/2 .
\end{aligned}
\]
Equivalently,
\[
K=2A+s-2C_1,\qquad C_1=2C_2+D,\qquad K-D+C_2=2A+4s .
\]
There are two assignments.

- For \(C_1=A,C_2=X\), the first equation gives \(s=K\), the second gives \(D=A-2X\), and the third gives \(3X=3A+4s-K\). Hence \(X=A+K=A+s\). The actual left unit and the left extra are distinct vertices forced to have the same index.
- For \(C_1=X,C_2=A\), one gets \(X=A+(s-K)/2\) from the first equation, \(D=X-2A\) from the second, and \(X=A+K-4s\) from the third. Hence \(3s=K\) and \(X=A-s\). If \(3\) does not divide \(K\), there is no integral \(s\). Otherwise the edge from the left extra \(A+s\) to \(A\) has difference \(|s|\), while the edge from the right extra \(H-A\) to \(H+D\) has difference \(|D+A|=|X-A|=|s|\). These pendant edges have different actual endpoints. This repeats an auxiliary difference.

Both contradictions are necessary consequences before any extra parity or endpoint filter can save the pattern. In particular the derivation never assumes \(s>0\) or \(D\ge0\). The equations happen to force positive \(s\), since \(K>0\). Together with the previous cases this excludes every registered core. The Director's candidate has no material error. The fixed-permutation argument, multiplicity count, constant-parent subcases and explicit cycle partitions above supply the details needed for independent completeness.

An independent check of the grouped four-cycle eliminates it even before the intercept matching of §4. Name the left extras \(a+2r,a+r\) and the right extras \(b+2t,b+t\), in direct-image order at their own parents. The two reflected crossings give \(m=2a+2b+r+4t=2a+2b+4r+t\), so \(r=t\) pointwise. The two pendant differences \(|r|\) and \(|t|\) coincide on distinct actual edges. This check uses the same forced sign pattern and provides a separate test of the final contradiction.

## 6. Disposition and mathematical leverage

The obstruction concerns the conjunction of unit-step integer affineness, fixed order, constant parity, the prescribed hub placement and exact D239 companion framework. Affine step sizes other than one, residue-dependent or piecewise-affine designs, other hub placements or closure models, and ordinary nonpaired designs remain outside this conclusion. No individual original \(T_k\) has been excluded from gracefulness. The accepted D239 larger-order results, arithmetic progressions and their unresolved complements are unchanged. In particular, an integral affine design on an arithmetic progression has different permissible slopes, so D239's progression is not a counterexample to (2).

For an exact scope control, take \(u=1+4q\), \(h=26+113q\) for integer \(q\ge0\), from the accepted D239 progression. Here \(m=113u\), \(H=n=(113u-1)/2\), \(a=41u\), \(b=50u\), \(E=(24u,17u;21u,29u)\), \(x_1=(31u-1)/2\) and \(x_2=H/2\). These have the strict order \(x_1<17u<21u<24u<x_2<29u<a<b<H\). The four sums at the actual parents are \(65u,58u,71u,79u\), giving fixed \(24u,21u\) and the swap of \(17u,29u\). The pendant differences as a set equal \(E\). Reflection under \(H\) exchanges \(a,x_1\) and fixes \(x_2\), so (1) holds. This is an order-stable affine design on step \(113\), with slopes relative to \(q\) outside the unit-step box. As a check of the separate spectrum condition, replace \(x_2\) by \(x_2-1\) in these formulas. The strict order and closure remain, but the left side of (1) increases its sum by one and the right side decreases its sum by one. This altered allocation fails (1). [D239 scale families](D239_BOTH_FLANK_FIVE_STRUCTURAL_SUPPLY.md).

D236 removes four pairs of actual branch groups at a time, preserving side, quota, identities and both flanks, until the remaining order parameter is in \(\{10,11,12,13\}\). Its proved restoration inserts the logged groups into an independently supplied returning S2 core before a compatible cap. The exact standard cap already has an independent obstruction for this both-five profile. Its final-P3 donor alternative requires four actual triple pairs, unavailable with unit interiors. D240 rules out a proposed supplier in a different architecture and gives no new obstruction at the D236 interface. An ordinary paired solution of a small kernel likewise provides no S2 return by itself. D239's \(h\ge78,\ell\ge4\) coverage lies outside the reduced kernel and supplies no such interface. [D236 reduction](ARBITRARY_ODD_PHYSICAL_REDUCTION_AND_COMPATIBLE_KERNEL.md#3-arbitrary-positive-odd-reduction-with-both-flanks-retained) · [D236 cap obstruction and donor premises](ARBITRARY_ODD_PHYSICAL_REDUCTION_AND_COMPATIBLE_KERNEL.md#7-exact-terminal-cap-obstruction-and-retained-alternatives).

The available paired operations do not currently restore the D236 deletion log. D237 gives an exact lift for a supplied auxiliary with closed extra indices. D239 transfers already present quota-one branch roles at fixed \(n,m\), supplies specific repeated families, and can dilate at an actual zero flank by adding sibling pairs to that branch. Neither transfer nor that dilation inserts the eight missing branch groups with their independent odd quotas, named sides and terminals. Such an insertion would have to establish the enlarged auxiliary difference inventory, maintain or reprove closure at the new \(m\), and attach every old and new role at the correct vertex. These are open obligations for a paired restoration. The obstruction shows no impossibility for those operations beyond the specified affine model.

The available operands remain the D229 compatible binary S2 supply, D230 returning homogeneous packets and common augmentation, the heterogeneous admitted packet suppliers combined in D236, the exact same-side deletion log and named fold/exterior restoration, and the proved compatible subfamilies under their own cap conditions. D236's chosen pairing avoids the six deferred D235 types without resolving them. The independently supplied D237/D239 ordinary constructions remain usable at their exact domains. A general compatible kernel supplier with a returning interface and exact alternate finisher, or a different representation with its own named branch restoration, could use the reduction. A direct graceful construction covering the large original targets themselves could bypass the need for that reduction altogether. A direct construction covering kernels only would still need a proved bridge or reconstruction for the removed groups.

The both-flank-five narrow stratum has leverage as a deliberately scoped control if it discriminates a reusable carrier, extendible boundary state or nonaffine restoration law. Settling more isolated orders or increasingly fine affine subclasses would have limited leverage on arbitrary-odd lifting. The present coefficient question is settled and its proposed enumeration is superseded. The principal dependency remains independent arbitrary-odd original-target supply and reconstruction. The wider progression toward arbitrary parity, multiplicity, direct leaves, empty sections and finite spine words remains beyond this result. No successor or execution is selected.
