# D363 reflection involution and subtractive-defect nonvanishing

## Physical normalization and exact arc types

Use the actual nonleaf core, its names and actual pendant quotas. Singleton and edge labelings are immediate. For a singleton core put its actual center at zero and use all positive labels on its leaves, giving one pool word. In any graceful labeling of a larger tree at least one endpoint of the maximum-weight edge is a core vertex. Complement as needed to put an actual core coordinate at zero. This preserves both palettes and fiber counts. The grade below depends on the selected normalization.

Let \(h\) be injective with distinct actual core differences. Let \(R,D\) be its unused labels and differences. If the maximum core coordinate is \(H\), force every \(x>H\) to the actual zero host, spending the same difference \(x\). This follows by descending through the sole remaining extrema, or directly from D361. Provided the host's quota suffices, removing these receipts bijects the literal pool words on the retained resources. Keep the actual core and all original names and incidences. The two retained core extrema \(0,H\) supply weight \(H\) on an actual core edge. Every removed receipt has grade zero. [D361 exterior scope](../D361_AFFINE_BOUNDARY_MATCHING_SELECTION/PROOFS.md#exterior-debit-and-literal-maximum-core-edge)

Give an eligible host of coordinate \(a\) its own \(z_a\); an unavailable color is zero. A match of unused positive \(x,d\) has either \(a=x+d>x\) or \(a=x-d<x\). The latter is the zero host exactly when \(x=d\). In the common positive alphabet define
\[
 S_{x,d}=z_{x+d}+\mathbf1_{x=d}z_0,\qquad
 T_{x,d}=\mathbf1_{x>d}z_{x-d}.
\]
Then \(M=(S+T)[R,D]\) is exactly the D357 matrix. \(S\) restricts a symmetric matrix, and every \(T\) arc decreases the numerical value. A position with both types has two distinct physical colors. No host-order assumption is used. A term meeting the physical quotas is a named-host pool word, with sibling permutations omitted in the coefficient. To obtain named bijections use the \(\prod_u q_u!\) multiplicity for the full original word, including the actual exterior receipts. [D357 exact count](../D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md)

## Partial subtraction expansion and exact cancellation

Over \(\mathbb F_2\), put \(P_h(t)=[z^q]\det((S+tT)[R,D])\). A determinant term is a colored bijection because signs equal one. Mark its actual \(T\) choices, a partial injection \(F\) with distinct rows and columns. Delete those resources to get \(I,J\). Prior to extracting quotas, its contribution is \(t^{|F|}z^{q(F)}\det S[I,J]\), where \(q(F)\) counts the actual colors spent. Hence its contribution to \(P_h\) is \(t^{|F|}[z^{q-q(F)}]\det S[I,J]\), with an overspent color giving zero. This is distributivity over actual arc choices and does not presume a supplied perfect matching. Using integer permanents instead retains the corresponding grade counts without cancellation.

In a matching of \(S[I,J]\), outdegree is one exactly on \(I\) and indegree is one exactly on \(J\). Each nontrivial path starts in \(I\setminus J\) and ends in \(J\setminus I\). The other components are loops and cycles. Choose a long directed cycle by its smallest numerical vertex among all pure cycles of length at least three. Reversal preserves all used rows and columns and every actual host color because \(x\to d\) and \(d\to x\) use the same host \(x+d\). The selected \(T\) arcs and the grade stay fixed. The reversed cycle is distinct and the rule selects it again. Therefore all such configurations cancel in pairs. This works directly on full words with their exact selected \(T\) arcs retained. Reattaching the selected arcs to the surviving minor retains pure paths, loops and two-cycles and may join paths into mixed components. The rule does not cancel long mixed cycles.

A closed pure long cycle in an injection prefix cannot gain another incidence. A total parity calculation can discard prefixes containing such a cycle because all full words with any such cycle cancel globally. It does not follow that each separate prefix has even parity: its partner can have a different prefix. An exact integer count keeps both orientations. [D301 directed components](../../../research/D301_QUOTA_ADAPTIVE_RESIDUAL_PATHS.md) [D357 cycle algebra](../D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md#alternating-cycles-and-factorization)

## Balanced reflection and actual midpoint duties

When \(I=J\), with \(L_x=z_0+z_{2x}\) (unavailable colors still zero), the minor equals
\[
 \sum_{E\ \mathrm{disjoint\ unordered\ pairs\ on}\ I}
     \prod_{\{x,y\}\in E}z_{x+y}^{\,2}
     \prod_{x\notin V(E)}L_x .
\]
A two-cycle is unchanged under reversal, so stays. A diagonal can have two distinct colors. An odd remaining positive quota at \(a\) requires its sole possible midpoint \(a/2\) as an eligible actual loop. An even quota forbids choosing that host's sole midpoint loop; a zero quota is spent zero times. A missing required midpoint rules out the balanced parity term. After the required midpoint loops the positive pair demands are the even remainders halved. Choose exactly the required number of other zero-host loops and fulfill the remaining pair demands on the disjoint numerical vertices. These conditions describe parity survivors, rather than all integer words. Pair feasibility still couples actual colors.

For a fixed even paired subset \(V\), form the alternating matrix of off-diagonal \(z_{x+y}\) on \(V\). In characteristic two its Pfaffian is the sum of products over ordinary unordered pairings. Frobenius squares that sum to the required squared-color pair contribution. Sum over even \(V\) with the complementary diagonal factors. This expresses the reduction but proves no nonvanishing at the actual quota coefficient. Different incidence components sharing host colors need a quota convolution; separate factors only multiply independently after physical quota separation. [D358 quota-connected components](../D358_ALGEBRAIC_CERTIFICATE_SELECTION/PROOFS.md#quota-connected-components-and-moments) [Pinned N240 joint resource limit](../../../references/upstream/mdl/N240_resource_algebra_counting.md)

## Signed budget, tight case and stronger necessary bounds

At every receipt the actual coordinate is \(x+d\) on reflection and \(x-d\) on above-host placement, including at the zero host. Sum using the exact residual resources:
\[
 B_h=\frac{\sum R+\sum D-\sum_u q_u h(u)}2
   =\sum_{\text{above-host receipts}}d.
\]
This is nonnegative integral in every valid word. Exterior debit subtracts its difference sum from \(B_h\), so apply the bounds to the correspondingly reduced quotas and both reduced alphabets.

A zero-host receipt uses a distinct common value, so reject if \(|R\cap D|<q_0\) and let \(s_0\) be the sum of the \(q_0\) smallest common positions otherwise. For true positive grade \(r\),
\[
 B_h\ge s_0+r(r+1)/2,\qquad
 r\le \left\lfloor(\sqrt{1+8(B_h-s_0)}-1)/2\right\rfloor .
\]
The latter uses integer square root followed by integer division. At \(B_h=s_0\) all \(q_0\) smallest common positions are forced to the actual zero host and no positive subtraction remains. The exact remaining consumer is the reflection minor on the corresponding deleted resources; its parity suffices and its integer count still uses unsigned terms. If \(R\ne D\), a balanced matching formula cannot replace the reflection minor.

For a stronger exact necessary bound, for a proposed grade \(r\) use the sum of the \(r\) smallest distinct eligible positive-subtraction columns (or reject if fewer). If \(a\) is the maximum occupied positive host, require at least \(\max(0,\max(|R\cap[a,\infty)|,|D\cap[a,\infty)|)-r)\) of the \(q_0\) zero-host loop positions to lie at or above \(a\). Neither such a high row nor such a high column can use positive reflection; a positive subtraction covers at most one high position in each alphabet. Minimize the loop sum over that constrained common subset selection. Both lower bounds can be added because they apply to disjoint classes of actual receipts. An uncolored min-cost perfect matching with literal eligible arcs costs each subtraction \(d\) and each reflection zero, including cost \(d\) for zero-host loops. Its minimum is a lower bound and infeasibility rejects, but relaxing exact color quotas leaves the joint problem. No stronger screen was run computationally.

## Graded strictness and named extraction

The coefficient at degree \(r\) is the parity of exact named-host pool words with \(r\) positive subtractions. Thus \(P_h(1)=A_h\). A nonzero \(P_h\), even when \(P_h(1)=0\), supplies ordinary completion at an independently supplied \(h\). Conversely the D357 double star with actual centers 0 and 5 and quotas two each has two pool words both in grade zero and \(P_h=0\).

For a literal strict separation, use a two-arm star core with hub zero and positive centers at \(a,b\) even, \(0<a<b\), \(b\ne2a,3a\). Each center has one pendant, and the hub has \(m-4\) pendants with \(m\ge b\). The core weights are \(a,b\), so \(R=D\). Debit the tail and restore it afterward. Exactly two positive receipts require two midpoint loops \(a/2,b/2\), or the mixed two-cycle between \(x=(b-a)/2\) and \(y=(b+a)/2\). In that cycle \(x\to y\) is at \(b=x+y\) and \(y\to x\) at \(a=y-x\). Both choices avoid the occupied core coordinates by the guards. All other receipts are zero loops. These are the only possibilities: removing the zero loops leaves a permutation of the two positively colored rows, and a two-cycle with two reflection arcs would spend one host twice while two decreasing arcs cannot close. Hence \(N_h=2\), \(P_h=1+t\), \(A_h=0\). This yields both the absent implication and an exact independent graded supplier at the stated fixed placements, with no ordinary-union expansion claimed. [Independent derivation](MATH_CHALLENGE.md)

For named extraction, partition a chosen odd coefficient by the actual color and column used at one unused row. Its parity forces an odd conditional part. Keep its row/column match, decrement that physical quota, and reduce the degree precisely for positive subtraction. Iterate on the restricted coefficient until all resources, quotas and degree are exhausted. When using cancellation at a conditional stage, only discard paired cycles that retain the fixed choices. Restore the names at each actual host by a bijection from its label pool and restore the exterior receipts at their actual zero host. Both inventories and original edges then hold literally. This is a conditional consumer, while A4 requires independent ungraded odd selection throughout its fixed residual and graded selection could instead yield a separately assessed ordinary bypass.


## All-placement grade-zero obstruction and true grade growth

Consider an actual star core with \(p\ge3\) arms, each with \(Q\ge1\) terminal leaves, and zero hub quota. Write \(m=p(Q+1)\). D357 already supplies this family independently, including unique odd fibers. The proof considers every compatible normalized placement, with no extremal host-order assumption. After exterior debit the actual core extrema are adjacent. Thus either the hub is zero or one arm is zero and the hub is the retained maximum.

If the hub is zero, the tail is absent and the core weights equal its \(p\) center coordinates \(c_i\). Then \(R=D\) and
\[
 2B_h=m(m+1)-(Q+2)\sum_i c_i\equiv p(p-1)\pmod{Q+2}.
\]
With zero hub quota, grade zero would require \(B_h=0\). It is excluded whenever \(Q+2\nmid p(p-1)\).

Now put an actual arm at zero. Its residual quota is \(e=Q-\text{exterior size}\) and the hub is at \(H=(p-1)Q+e+p\). Let \(a,U\) be the minimum and maximum of the \(p-1\) other arm coordinates \(c_i>0\). For a true grade \(r\), the host at \(a\) needs at least \(Q-r\) labels below itself, so \(a\ge Q-r+1\). If \(U\) is an actual core weight it has the form \(H-c_i\), hence \(H-U\ge a\). Otherwise \(U\) is a residual weight. It cannot use the zero loop because its label is occupied, nor positive reflection because every eligible positive host is at most \(U\). Its positive subtraction needs a row at most \(H-1\) and a host at least \(a\), again giving \(H-U\ge a\). Every label \(U+1,\ldots,H-1\) is free and must use a zero loop or positive subtraction. Thus \(e+r\ge H-U-1\ge Q-r\), giving \(e\ge Q-2r\).

The core coordinates and weights together sum to \((p+1)H\), and \(C'=\sum_i c_i\le a+(p-2)U\le(p-2)H-(p-3)a\). The actual budget is bounded by
\[
 2B_h=H(H-p)-QC'\ge H(Q+e)+Q(p-3)a.
\]
The \(e\) zero-loop weights are distinct and at most \(H-1\), so their sum is at most \(e(2H-e-1)/2\); each of the \(r\) positive-subtraction weights is at most \(H-a-1\). Hence
\[
 H(Q-e)+Q(p-3)a+e(e+1)\le 2r(H-a-1).
\]
With \(r=0\) the earlier bound gives \(e=Q>0\), a contradiction. More generally, if \(r\le Q/4\), then \(e\ge Q/2\) and the inequality forces \(r\ge Q^2/(8H)\ge Q/(16p)\) because \(H\le p(Q+1)\). If \(r>Q/4\) that last lower bound already holds. Thus at any arm-zero placement true grade grows without bound with \(Q\) at fixed \(p\).

There is also a bound growing in \(p\) at arm-zero placements. The deficits \(\delta_i=H-c_i\) are distinct and at least \(a\). Thus \(\sum_i\delta_i\ge (p-1)(Q-r+1)+(p-1)(p-2)/2\). The exact budget identity \(2B_h=He+Q\sum_i\delta_i\), the zero-loop upper sum and the bound \(H\) for a positive-subtraction weight give
\[
 Q\sum_i\delta_i\le e(H-e-1)+2rH\le Q(p-1)(Q+1)+2rH,
\]
using \(H-e-1=(p-1)(Q+1)\). It follows that
\[
 r\ge\frac{Q(p-1)(p-2)}{2((p-1)Q+2H)}\ge\frac{(p-1)(p-2)}{10p}.
\]
Here \(H\le2pQ\). Neither arm-zero bound is transferred to hub zero.

For \(Q+2\nmid p(p-1)\) this proves an all-placement obstruction to even one grade-zero word, including when \(R\ne D\). In particular every normalized \(P_h\) has zero constant coefficient. It excludes universal pure-reflection selection and the tight-budget consumer as universal suppliers. The independent D357 choice \(c_i=(Q+1)i\) uses the antitone pools \(x=(Q+1)(p-i)+j\), \(1\le j\le Q\). Its sign \(x-h=(Q+1)(p-2i)+j\) is positive exactly for \(2i\le p\). That already unique word gives a nonzero monomial of grade \(Q\lfloor p/2\rfloor\). Thus these same actual originals have independently supplied nonvanishing in a positive grade. They are in the accepted D357 ordinary domain, so this is an architectural obstruction on supplied originals, with no conclusion about residual membership of diagnostic inputs or failure of all positive grades. [D357 uniform star supply](../D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md#independent-odd-fibers-from-the-second-moment) [Independent challenge](MATH_CHALLENGE.md)

## All-placement slack obstruction for the elementary budget test

On the same family take \(Q\ge p(p-1)-1\). At hub zero the congruence and nonnegativity give \(2(B_h-s_0)\ge p(p-1)\). At arm zero the distinct positive deficits alone sum to at least \(p(p-1)/2\). The common set in \([1,H]\) omits at most \(2p\) values because each inventory omits \(p\). Its \(j\)-th smallest element is at most \(j+2p\), and the \(e\) smallest common values satisfy \(2s_0\le e(e+1+4p)\). Thus
\[
 2(B_h-s_0)\ge e((p-1)Q-3p-1)+Qp(p-1)/2\ge p(p-1).
\]
The coefficient of \(e\) at the lower value of \(Q\) is \(p((p-1)^2-4)\ge0\) and \(Q\ge2\). Consequently every compatible normalized placement in this family has elementary triangular upper bound at least \(p-1\). This rules out a uniformly bounded certificate from this slack test by adaptive placement in the unrestricted original class. It is distinct from a lower bound on actual grade, and does not exclude sharper matching relaxations or a uniform actual positive grade with adaptive hub choices.

The independent challenge also has an exact endpoint-zero path-core comparison. Its forced subtraction chain and reflection pairs give a single feasible grade at each compatible endpoint-zero placement. Its quadratic slack lower bound requires the endpoint-zero premise. A middle-zero placement may have slack one on equal positive endpoint quotas, even though tight slack remains impossible on that separate equal-quota family. This contrast isolates the limitation of the elementary numerical budget without conflating it with the grade of a valid word. [Independent path analysis](MATH_CHALLENGE.md)

## Independent supply consequence

D297–D300 independently arrange consistent cores, zero reservoirs and reflected pairs on their exact capacity domains. D301 explains the rectangular paths and their unresolved coupled resources. The all-placement degree-zero exclusion on an unbounded family is a material algebraic obstruction even after allowing unrestricted pool order, rectangular minors and all actual zero placements. The slack obstruction covers both choices and quantifies why the elementary bound cannot universally select a small-defect regime. The independently supplied strict grade separation and fully canceled fixed fiber distinguish the corresponding parity predicates. These results resolve the selected symbolic obstruction question, while general adaptive positive-grade and ungraded selection remain open. No ordinary coverage increment, new residual classifier or resolved general A4 dependency is asserted. [Primary-source comparison](SOURCES.md) [Exact scope and symbolic exit](DECISION.md)
