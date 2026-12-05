# D363 independent mathematical challenge

This challenge treats ordinary completions on the actual named originals. It does not require extremal ordering, balanced residual inventories, an alpha cut, or an initial matching. All comparisons below are symbolic. [Issued questions](ISSUED_PACKET.md) [D362 accepted scope](D362_ACCEPTANCE.md)

## Unbounded family with an all-placement exclusion of grade zero

For \(p\ge3\) and \(Q\ge1\), take the actual \(p\)-arm star core with hub \(u\), actual arm centers \(v_1,\ldots,v_p\), no pendant at \(u\), and \(Q\) distinct actual pendant names at every \(v_i\). The original is a lobster with a valid hub spine: the centers are at distance one and the pendants at distance two. Its edge count is \(m=p(Q+1)\). The positive subtraction grade \(r\) counts those pendant incidences \(x\to d\) with actual host label \(a>0\) and \(x>a\), so \(d=x-a\). Zero-host receipts are diagonal and are not counted in \(r\).

Analyze every normalized labeling compatible with both inventories, whether or not its parity is odd. At every admissible original the largest edge has a core endpoint, so any existing graceful solution can be complemented to this normalization if needed. The core consists exactly of the hub and the \(p\) arm centers. No pendant reclassification is made after exterior debit.

### Numerical zero at the actual hub

The hub has quota zero, so exterior debit leaves span \(m\). If the arm coordinates are \(c_i>0\), the actual core weights are exactly the \(c_i\). Thus \(R=D=[1,m]\setminus\{c_i:1\le i\le p\}\). When \(r=0\) all pendants use positive reflection and their signed budget is zero. The exact moment equation is
\[
(Q+2)\sum_i c_i=m(m+1).
\]
With \(m=p(Q+1)\), the right side modulo \(Q+2\) is \(p(p-1)\). Therefore a necessary condition for a compatible normalized hub-zero placement of grade zero is \(Q+2\mid p(p-1)\). This step does not restrict the arm order or preserve any previous labeling.

### Numerical zero at any actual arm

Let \(t\) be the forced high exterior count at that zero arm. Debit it from both inventories and from the actual zero-arm quota, writing \(q'=Q-t\). The surviving span is
\[
H=m-t=(p-1)Q+p+q'.
\]
Because the core extremal coordinates are adjacent, the hub has coordinate \(H\). The other \(p-1\) actual arm coordinates \(c_i\) are positive and below \(H\). Put \(\delta_i=H-c_i\), let \(c_*=\max_i c_i\), and put \(\delta_*=H-c_*\).

At each nonzero arm at most \(r\) of its \(Q\) receipts can be positive subtractions. Its other receipts require distinct positive labels strictly below \(c_i\). Thus \(c_i\ge Q-r+1\), with the same inequality following from \(c_i\ge1\) if \(r\ge Q\). If \(c_*\) is a core weight, it is \(H-c_j\) for an actual nonzero arm, since the root-arm core weight is \(H>c_*\). Consequently \(\delta_*=c_j\ge Q-r+1\). Otherwise \(c_*\) is a residual difference. A zero-host loop using it needs label \(c_*\), which is a core coordinate. A reflection needs a positive host greater than \(c_*\), which does not exist: the hub has quota zero. It must therefore be a positive subtraction at some \(c_j\), with source \(c_*+c_j\le H-1\). In this case \(\delta_*\ge c_j+1>Q-r+1\). Therefore the \(p-1\) distinct integer deficits give
\[
\sum_i\delta_i\ \ge\ (p-1)(Q-r+1)+\frac{(p-1)(p-2)}{2}.
\]
In particular these inequalities apply when there is no valid zero loop, when \(q'=0\), and when the candidate has mismatched \(R,D\).

The positive core labels sum to \(H+\sum_i c_i\); the core differences sum to \(pH-\sum_i c_i\). Residual positive-host quota sum weighted by host coordinate equals \(Q\sum_i c_i\). The resulting signed budget is
\[
2B_h=H(H-p)-Q\sum_i c_i=Hq'+Q\sum_i\delta_i.
\]
All \(q'\) zero-host receipts use distinct \(d=x\le H-1\), as \(H\) is already a core coordinate and weight. The monotone extremal sum of these weights is at most \(q'(2H-q'-1)/2\). For the \(r\) additional positive subtractions, the bound \(rH\) suffices. Since \(q'\le Q\) and \(H-q'-1=(p-1)(Q+1)\), this yields
\[
\frac{Q(p-1)(p-2)}2\ \le\ r\bigl((p-1)Q+2H\bigr).
\]
All above-host differences are distinct from one another, so taking the largest \(q'+r\) values of \([1,H-1]\) gives also the sharper bound
\[
\frac{Q(p-1)(p-2)}2\ \le\ r\bigl(3(p-1)Q+2p-1\bigr)-r^2.
\]
If \(r=0\), both contradict \(p\ge3\). As \(H\le p(Q+1)\) with \(Q\ge1\), the first bound gives \(r\ge(p-1)(p-2)/(2(5p-1))\) independently of \(Q\). The claim of unbounded true grade as \(p\) grows is limited to **arm-zero** normalizations; it does not imply such a bound at the hub.

This completes the all-root grade-zero exclusion whenever \(Q+2\nmid p(p-1)\), for example for all \(p\ge3\) and \(Q+2>p(p-1)\). On this unbounded domain no independently supplied compatible placement can be reflection-only after zero-host loops, even allowing asymmetric numeric row and column sets. The entire family has independent odd and ordinary supply at other grades by the accepted uniform star-core theorem: use hub zero, center coordinates \(i(Q+1)\) and the antitone block for center \(i\) on its reflected gap, with unique pools by the squared-moment identity. The refutation concerns pure reflection. General bounded positive-grade selection, general graded and ungraded nonvanishing, and the anchored A4 residual remain open. [D357 exact supply](../D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md#independent-odd-fibers-from-the-second-moment) [D361 exterior debit and core edge](../D361_AFFINE_BOUNDARY_MATCHING_SELECTION/PROOFS.md#exterior-debit-and-literal-maximum-core-edge)

## Tight budget can be unavailable even where grade zero is independently supplied

Take the actual three-vertex path core \(u-v-w\) with nonzero endpoint quotas, zero quota at the middle, and retain all named pendants by their actual endpoints. At an endpoint-zero placement after exterior debit, write \(b>0\) for the other endpoint and \(a\) for the middle. By actual extrema adjacency the middle has maximum coordinate \(H=a\). With no equality of its second weight \(a-b\) to \(b\), there is exactly one directed residual path, from \(a-b\) to \(b\). The actual colors along the path can only be the positive center \(b\), because a zero-host loop does not change the current numeric value. Reflection \(x\mapsto b-x\) stays strictly below \(b\); above \(b\), subtraction \(x\mapsto x-b\) strictly decreases. Accordingly the path must use only above-host arcs to reach \(b\). The source must be a nonzero multiple of \(b\). When \(a-b=b\), the residual sets agree and the same conclusion \(a=jb\) has \(j=2\). Thus \(j\ge2\) and the mandatory positive grade is \(r=j-2\) with T difference sum \(br(r+1)/2\). There are no other above-host positive arcs since every remaining component is a cycle, reflection cannot return from below \(b\), and all remaining above-\(b\) nonzero arcs would strictly decrease.

Let \(q\) be the other actual endpoint quota, and put \(z=q-r\). Every further positive receipt lies below \(b\) and is in a complete complementary pair or its midpoint, so \(0\le z\le b-1\) and the sum of their distinct source labels is \(bz/2\). The complement of those choices and the mandatory path is exactly the zero-host set. Every nonmultiple of \(b\) above \(b\) is a zero loop. In particular \(jb-1,\ldots,jb-z\) are \(z\) distinct zero-loop labels when \(z>0\); for \(z=0\) use the empty set. They can be replaced in the zero-loop set by the \(z\) actual reflected labels, all of which are distinct common values unused by zero. The resulting set still has its original cardinality in \(R\cap D\). Its sum bounds \(s_0\) from above. Since \(z+1\le b\),
\[
\sum_{\text{zero loops}}x-s_0
\ \ge\ zjb-z(z+1)/2-bz/2
\ \ge\ z(j-1)b.
\]
Combining with the path contribution gives
\[
B_h-s_0\ \ge\ b(r+1)(r/2+z)\ \ge\ q(q+1)/2.
\]
For the second inequality, use \(b\ge z+1\) and expand twice the difference from the target to obtain \(z(r^2+r+2rz+z+1)\ge0\). Thus every **endpoint-zero** compatible placement makes the issued triangular upper estimate at least the trivial number \(q\) of positive-host receipts. An estimate using stronger color and range conditions can still improve it. The stated slack bound is sharp: \(b=1\), \(a=q+2\), with all \(q\) other-end labels \(2,\ldots,q+1\) at \(1\), and the entire exterior at zero, gives unique grade \(q\). Grade zero is itself independently supplied by choosing the heavier actual endpoint zero, putting \(b=q+1\), \(a=2b\), assigning labels \(1,\ldots,q\) to \(b\), and spending all remaining labels at zero. Both exact literal witnesses respect the edge count because the heavier endpoint has quota at least \(q\).

For equal endpoint quotas \(Q\), this family excludes tight \(B_h=s_0\) at **all** placements even if the actual middle is zero. In that normalization \(s_0=0\), there is no exterior, the greatest endpoint has coordinate \(m=2Q+2\), and the smaller endpoint coordinate \(a\) gives
\[
2B_h=m(Q+1)-(Q+2)a.
\]
At \(a=m-1\) the budget is negative, so any compatible \(a\le m-2\) and \(B_h\ge1\). The endpoint quadratic lower bound must not be extended to this normalization: at \(a=m-2=2Q\), use the mixed cycle \((2Q+1)\to1\to(2Q+1)\) colored by \(a,m\), respectively. The two endpoints each have \(Q-1\) further pendants. Give \(a\) the even labels \(2,4,\ldots,2Q-2\), closed under reflection about \(a/2\); give \(m\) the odd labels \(3,5,\ldots,2Q-1\), closed under reflection about \(m/2\). This is a full compatible literal word of grade one with \(B_h=1\). It proves the exact sharp boundary even when \(Q=1\), where the two further lists are empty. [D301 exact path formulation](../../../research/D301_QUOTA_ADAPTIVE_RESIDUAL_PATHS.md#fixed-endpoint-band-obstruction-on-an-independently-supplied-original)

The endpoint-zero whole graded polynomial on this family also follows. If \(z\notin[0,b-1]\), or \(z\) is odd and \(b\) is odd, the integer count is zero. Otherwise it is \(\binom{\lfloor(b-1)/2\rfloor}{\lfloor z/2\rfloor}\) at the sole possible grade \(r\). The midpoint, when present, is forced positive exactly when \(z\) is odd. All other reflection pairs can independently choose a pair of zero loops or the same-host two-cycle, with the exact quota choosing the number of positive pairs. Therefore the polynomial is a single monomial with that coefficient modulo two, or zero, at every compatible endpoint-zero placement. Fixed zero-middle placements can behave differently.

## A literal separation of graded and ungraded parity

Take a three-vertex star core with actual hub at zero, positive arm centers at distinct even \(0<a<b\), and one pendant at each of the two positive centers. Put \(m\ge b\), give the hub \(m-4\) actual pendants, and assume \(b\notin\{2a,3a\}\). Then \(R=D\), and all but the two nonzero receipts are fixed zero-host loops on their own labels. The two occupied positive-color arcs must either be two loops, or form one directed two-cycle. The loops are the distinct midpoints \(a/2,b/2\), both free under the hypotheses. A two-cycle cannot use two reflections, since that would require the same color twice, or two positive subtractions, since both decrease. Its unique endpoints are \(x=(b-a)/2\) and \(y=(b+a)/2\). The \(b\)-colored arc \(x\to y\) reflects and the \(a\)-colored arc \(y\to x\) subtracts. These endpoints are distinct and free with the stated inequalities. Both choices leave the respective other unused labels and differences paired at zero. Consequently \(N_h=2\), \(P_h(t)=1+t\) and \(A_h=0\). This family has independent ordinary supply at that placement but it is not an odd-placement supplier there. For a pure cancellation in one grade, the accepted D357 centers \(0,5\) with quotas \(2,2\) give \(N_h=2\) and \(P_h(t)=0\). [D357 double-star control](../D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md#exact-two-host-cancellation-control)

The full-family grade-zero refutation is the symbolic obstruction relevant to the selected reflection-only supplier. The strict separation shows why grading may still carry ordinary supply information. No result above presumes diagnostic residual membership. General A4, piecewise/extremal alternatives and MT-07/12/13 remain at their existing domains.
