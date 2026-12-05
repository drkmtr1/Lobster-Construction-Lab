# Independent mathematical challenge of the layered selector

## Disposition

The minimum-support three-arm subdivided star \(U_3\) excludes the D362 common-order affine selector in every named quota-order chamber. The obstruction permits any normalized core ordering, either host orientation, all nonnegative base and prefix coefficients in the packet, and a cell with zero base width. The proof uses necessary coefficient identities on the six actual base edges. It requires no candidate traversal, computation of any science predicate, or assumption that the larger original is in the anchored residual.

## Exterior and orientation

Write \(H\) for the hub of this core. Each of its three actual neighbors has quota one at the base and \(H\) has quota zero. For each labeling under discussion, write \(A,B,C\) for the three centers in increasing numerical order, and \(a,b,c\) for their actual respective pendant names. These names designate the label order of the physical centers throughout the chosen object order, independently of their position in the named quota chamber.

The accepted exterior debit assigns every label above the maximum retained core coordinate to the actual zero host. For monotone allocation, any such tail would follow all other positive hosts while belonging to the smallest-coordinate host. Since there are three occupied hosts, a monotone base has no exterior. Thus the hub is at a core extreme, by the actual core-extrema edge criterion, and complementation arranges hub zero. In fact this argument excludes monotone minimum-support bases on every \(p\)-arm subdivided star with \(p\ge2\). The increasing center coordinates \(h_i\) and increasing pendant labels \(x_i\) partition \([1,2p]\). Monotonicity assigns \(x_i\) to \(h_i\), and
\[
h_i=i+\#\{j:x_j<h_i\},\qquad x_i=i+\#\{j:h_j<x_i\}.
\]
Hence every pendant weight is at most \(p\). The core-edge weights are exactly the center coordinates, so the \(p\) pendant weights must equal \(\{x_i\}=[1,p]\). This forces \(h_i=p+i\), making every pendant weight \(p\), a contradiction.

## Exhausting antitone base forms by hand

If the base has no exterior, complementation arranges hub zero and maximum center coordinate six. Let \(R\) be the three pendant labels in increasing order, so the first belongs to \(C\). Its weight \(6-\min R\) belongs to \(R\), since the hub edges already use the center coordinates. For \(\min R=1\), the only candidates are \(\{1,x,5\}\) with \(x=2,3,4\). The other two literal weights give full equality precisely at \(x=3\). For \(\min R=2\), \(4\) must belong to \(R\); among \(\{2,3,4\}\) and \(\{2,4,5\}\), only the first gives the pendant spectrum \(R\). For \(\min R=3\), \(R=\{3,4,5\}\) gives weights \(3,2,4\), which fails. These exhaust the possible minima.

If the base has a positive exterior, the tail is one label at its actual zero center. Debit that label and complement the retained alphabet so the hub is zero and the old donor center has coordinate five and no remaining pendant. The other two centers lie in \([1,4]\). For pairs \((1,2),(1,3),(1,4),(2,3),(2,4),(3,4)\), the residual pendant multisets in the antitone assignment are respectively \(\{1,3\},\{1,3\},\{2,2\},\{2,2\},\{1,3\},\{1,3\}\). Only the pair \((2,4)\) matches its two unused coordinates, \(\{1,3\}\). Equivalently complement the original seven labels, add one to the retained labels just described, and restore the debited \(c\) at zero.

The resulting complete base list and literal old weight order are as follows. Each word lists labels zero through six, and each edge list is in increasing weight order.

| Type | Label word | Actual base edges of weights \(1,\ldots,6\) |
|---|---|---|
| I | \(H,c,A,b,B,a,C\) | \(Bb,HA,Aa,HB,Cc,HC\) |
| II | \(H,A,c,b,a,B,C\) | \(HA,Bb,Aa,Cc,HB,HC\) |
| III | \(c,H,b,A,a,B,C\) | \(Aa,HA,Bb,HB,HC,Cc\) |

Complementing the whole family reverses its label object order and its host order, retaining the antitone orientation and the exact weight block order. A type I or II display can therefore come from an originally hub-zero family or from complementing an originally outer-zero family that had zero exterior width at the base. In the latter case a latent exterior at \(C\) before displayed label zero can become positive. This slot is included in both types, even when a particular original rank choice forbids it. In the displayed families any low exterior must belong to \(C\), by the complemented exterior debit. No high exterior is possible: in the original hub-zero case its actual host has zero quota, and in the originally outer-zero case the displayed \(C\) is the complement of the fixed actual zero-coordinate core vertex and remains at the maximum alphabet label.

## Necessary coefficient test on actual base edges

Let \(e_d\) be the \(d\)-weight base edge, with old endpoints \(\ell_d<r_d\). For a proposed growing cell, denote by \(V_d\) the geometric minimum-difference coefficient on row \(e_d\) minus the weight-order prefix coefficient on that row. The vector \(V\) is computed on all six base edges, whether or not other latent rows vanish at the base.

For an existing leaf slot with old label \(x\) and old pendant weight \(W\), the vector is D281's exact strict-span column,
\[
V_d=\mathbf 1[\ell_d<x<r_d]-\mathbf 1[W<d].
\]
In particular the slot's own edge has canceled endpoint growth in its minimum even if the expanded slot is below its host. Geometrical minimum-difference coefficients count only objects strictly interior to the endpoint objects. Precedence of present edge blocks follows the base spectrum.

For a zero-base slot inserted before the old label \(y\), let \(h\) be its actual host's old coordinate. The formal base minimum for its empty weight interval is
\[
M=
\begin{cases}
y-h,&h<y,\\
h-y+1,&h\ge y.
\end{cases}
\qquad
V_d=\mathbf 1[\ell_d<y\le r_d]-\mathbf 1[M\le d].
\]
The first indicator counts the slit before the old label, including an upper endpoint tied with \(y\) and excluding a lower endpoint tied with \(y\). The second indicator includes equality because a zero-length interval with start \(M=d\) must appear before the old positive interval starting there. For \(M=7\) it follows all six old weights. Equal starts of two latent edges have no effect on these six rows. The formula therefore leaves all permitted orders of formal empty blocks available.

Each chosen prefix layer has coefficient one in exactly one cell per included host. Thus its columns must sum to zero on the base rows. This necessary test allows different cells of the same host in different layers.

## Literal column table and layer failures

Let \(E_d\) denote coordinate \(d\) on the six-row vector. In the table \(x\) indicates an existing leaf at label \(x\), and \(y\) indicates a latent slit before label \(y\). The fixed antitone order limits a given host to the region between its preceding and following compulsory base host blocks. Within any one physical gap and actual host there is exactly one cell, so inserting on either side of its own leaf inside that gap is the same existing block. The table lists every remaining position after this restriction and the exterior rule. It even retains the optional low exterior in both no-tail forms.

| Type | Actual host | Existing cell and base-row column | Latent cells and base-row columns |
|---|---|---|---|
| I | \(C\) | \(x=1:\ E_2+E_4\) | \(y=0:\ 0\), \(y=3:\ E_3\) |
| I | \(B\) | \(x=3:\ -E_2\) | \(y=2:\ E_2-E_3\), \(y=5:\ -E_1-E_2-E_4\) |
| I | \(A\) | \(x=5:\ -E_4\) | \(y=4:\ E_1-E_2\) |
| II | \(C\) | \(x=2:\ E_3\) | \(y=0:\ 0\), \(y=1:\ E_1+E_5\) |
| II | \(B\) | \(x=3:\ 0\) | None |
| II | \(A\) | \(x=4:\ E_2\) | \(y=6:\ E_4-E_5\) |
| III | \(C\) | \(x=0:\ 0\) | \(y=2:\ E_2+E_4\) |
| III | \(B\) | \(x=2:\ E_2\) | \(y=4:\ E_1-E_2\) |
| III | \(A\) | \(x=4:\ -E_2\) | \(y=3:\ -E_1\), \(y=6:\ -E_3-E_4\) |

For example, I's latent \(B\) before label five has \(h=4\) and \(M=1\). It crosses old weights \(3,5,6\), hence its column is minus the first, second and fourth coordinates. III's latent \(A\) before label three has \(h=y=3\) and \(M=1\). It crosses every old edge except weight one, hence its column is \(-E_1\). These examples include both host sides of the slit and a tie at the higher endpoint of a base edge.

In type I, the first layer can use only \(C\) at the zero exterior column. The two-host next layer includes \(C\) and one of \(A,B\). None of their available columns is the negative of any \(C\) column. In type II, the all-host layer already fails: \(B\)'s sole column is zero and no \(A\) column is the negative of a \(C\) column. In type III, the first layer must use \(C\)'s existing slot. The second includes \(C\) and one of \(A,B\), neither of which can cancel zero or \(E_2+E_4\). The failures cover every named ordering, even when a host may change cell between successive layers.

## Exact scope and relation to prior work

The obstruction permits both a split assignment between the base and layers and movement between layer cell choices. D281's obstruction concerned existing representatives with pure independent growth, and D282's one-block obstruction used separated quotas. The weighted minimum identities here are the D282/D281 identities, with an empty-boundary convention for additional latent runs. The D332 all-root obstruction assumes an alternating descending-schedule architecture. This argument uses the assigned G3 orientations and the affine common edge order from the packet, with no descending-schedule hypothesis. It does not establish even a single quota vector without a G3 labeling, a fixed-core parity negative, or an ordinary counterexample. The accepted D281 and D282 independent alternative constructions keep their original domains.

The independent proof refutes universal supply by the specified minimum-base common-order layer system, including its first diagnostic structure. It supports a symbolic exit while leaving more general guarded unions, nonminimal sources, general G3 and wider odd-coefficient selection open. This challenge is symbolic. No science candidates were generated or replayed.

[D281 exact physical columns](../../../research/D281_SIBLING_KERNEL_INFLATION.md#1-exact-named-rank-inflation) · [D282 weighted blocks](../../../research/D282_WEIGHTED_BLOCK_RECONSTRUCTION.md#1-exact-weighted-label-and-difference-blocks) · [D332 exact restriction](../D332_DESCENDING_SPECTRUM_INSERTION/LIMITATION.md) · [D361 normalized exterior and adjacency](../D361_AFFINE_BOUNDARY_MATCHING_SELECTION/PROOFS.md#exterior-debit-and-literal-maximum-core-edge)
