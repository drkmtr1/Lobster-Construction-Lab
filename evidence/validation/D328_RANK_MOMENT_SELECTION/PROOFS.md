# D328 — Rank moments, selection, and exact obstructions

## 1. Expected moment of an order-preserving shuffle

In an actual rooted tree each branch includes its one root incidence. Give its nonroot names a fixed increasing local order, with positions \(1,\ldots,n_i\); the shared root has coordinate 0. The input order may be independently constructed without giving compact graceful labels. For a nonroot name define \(c_i(j)\) by the packet's actual lower-neighbor minus higher-neighbor count. Every branch edge difference is its higher endpoint value minus its lower endpoint value in every order-preserving shuffle. Summing by endpoint gives
\[
S=\sum_i\sum_{j=1}^{n_i}c_i(j)X_{ij},
\qquad
S_i=\sum_{j=1}^{n_i}j\,c_i(j),
\]
where the second equality is for literal consecutive local labels. The root's coefficient does not contribute since its value is zero. Within one branch the two contributions of each internal edge cancel in the coefficient sum, and the root incidence contributes \(+1\) on its positive endpoint. Thus \(\sum_j c_i(j)=1\) for each actual branch.

For a uniformly distributed shuffle, fixing the positions of branch \(i\) leaves \((m-n_i)!/\prod_{\ell\ne i}n_\ell!\) possible interleavings of all other lists, independent of the positions chosen. Its position set is therefore a uniformly distributed \(n_i\)-subset of \([1,m]\). The \(n_i+1\) gaps of unchosen positions before, between and after the chosen positions give a bijection from these subsets to ordered nonnegative integer tuples of sum \(m-n_i\). All gaps have equal expectation by coordinate symmetry, so the expectation of their sum before position \(j\), plus the \(j\) occupied positions through \(j\), is
\[
\mathbf E[X_{ij}]=j+j\,\frac{m-n_i}{n_i+1}=\frac{j(m+1)}{n_i+1}.
\]
Linearity gives the general unbiased formula
\[
\mathbf E[S]=(m+1)\sum_i \frac{S_i}{n_i+1}.
\]
If the fixed order of each branch comes from an independently available root-zero graceful labeling of that branch's compact local alphabet, \(S_i=n_i(n_i+1)/2\). The expectation is then \(M=m(m+1)/2\). More generally its difference from \(M\) is \((m+1)\sum_i (S_i-n_i(n_i+1)/2)/(n_i+1)\). This admits cancellation of local moment deviations and imposes no inference about occurrence of any individual weight.

With one branch, the shuffle is the single consecutive local placement; the formula gives exactly its literal sum. The singleton has no branches, \(S=M=0\) and exactly one empty shuffle. A direct leaf is a one-position branch with \(c_i(1)=1\), local sum one, and its actual root incidence equals its global coordinate. Any number of such branches are allowed; in an actual star their differences exhaust \([1,m]\) for every order. The one-edge tree is the smallest case. The literal source of the sign order and the distinct vertex and weight requirements remain those of the accepted D327 weave. [D327 exact rank weave](../D327_ADAPTIVE_RANK_WEAVING/PROOFS.md#2-exact-rank-weave-and-its-special-two-branch-criterion).

## 2. Deterministic bracketing, interpolation and error

After a fixed length-\(p\) prefix, write \(r_i\) for remaining names in branch \(i\) and \(R=\sum_i r_i\). Uniformity of the original shuffle gives a uniform shuffle of the remaining lists. The conditional coordinate expectation for the \(j\)th name of such a suffix list is \(p+j(R+1)/(r_i+1)\). Use that name's original coefficient, and add the exact already placed contribution. An empty suffix in any branch contributes nothing. At \(R=0\) the entire sum is literal with no probability calculation.

For \(R>0\) the number of suffixes beginning in a nonempty branch \(i\), divided by the number of all suffixes, is \(r_i/R\). The current conditional moment is thus the weighted mean of the moments conditional on each choice. Take a next branch at or above that mean at every step, with deterministic name tie breaks, and similarly at or below for a second construction. Both procedures use finite exact rational calculations. After placing all names, their actual moments \(S_-,S_+\) satisfy \(S_-\le\mathbf E[S]\le S_+\). In particular independent compact branch supply produces a bracket around integer \(M\). The two sequences are bracketing shuffles and are not asserted to be global extrema.

For any two order-preserving shuffles, match them from left to right. Take the next desired name in the target and bring it forward to the first differing position of the current shuffle. None of the overtaken names is from its branch: its same-branch predecessors are already in the agreed prefix. This uses only adjacent cross-branch swaps and fixes at least one more name after finitely many swaps. Taking the target order as a reference, each swap removes one disagreement of a pair's relative order. At most \(m(m-1)/2\) swaps are needed. For names with coefficients \(a,b\) at ranks \(k,k+1\), the change is \(a(k+1)+bk-ak-b(k+1)=a-b\).

Let \(D\) be the maximum cross-branch absolute coefficient difference, or zero if none exists. In a traversal of the swap sequence along the bracket, first find literal equality to \(M\), or a step whose two integer moments lie on opposite sides of \(M\). In the latter case the two integer distances from \(M\) sum to at most \(D\), and the nearer is at most \(\lfloor D/2\rfloor\). For comparison with a nonintegral \(\mathbf E[S]\) the valid bound is \(D/2\), without flooring in general. If \(D=0\), all shuffles have one fixed moment by connectivity, equal to their expectation. In the compact case every shuffle then has exact moment \(M\).

When nonzero cross-branch differences occur, let \(G>0\) be their gcd. The swap identity implies all moments are congruent to that of any fixed reference modulo \(G\). In fact each pair of names from different branches can occur consecutively by placing the necessary predecessors, then the pair, then all suffixes. It can therefore realize its coefficient difference as the difference of two actual shuffle moments. Combined with connectivity, this shows that \(G\) is the exact gcd of all nonzero shuffle-moment differences, not a guarantee of interpolation. When there is no nonzero difference, the equality statement for \(D=0\) applies without a modulus.

If all nonzero permitted differences have magnitude \(G\), every step in a swap path is \(0\) or \(\pm G\). Because the domain is finite, take any actual minimum and maximum shuffle and connect them by such a path. Every lattice value in their congruence class between them is visited. For the particular target \(M\), compact branch supply gives a constructive bracket without calculating the extrema. If \(M\) belongs to the congruence class, the same path across that bracket selects it exactly. For varied jump sizes neither an exact moment nor a full interval follows just from the gcd. [Exact lattice-hole control](CONTROLS.md#unequal-branches-and-a-lattice-hole).

On any swap in the original tree the two names have no common edge, because they are from different branches. The actual weight on each incident edge changes by a signed unit, with its sign determined by which endpoint is the greater label and by the swapped endpoint's motion. Relative order to every same-branch endpoint is unchanged. Thus pointwise cancellations of the changes to the difference histogram, at every weight, are needed for spectrum preservation. The scalar increment \(a-b\) records only the weighted sum of those changes. Bracketing and interpolation need not preserve the histogram.

## 3. Homogeneous compact-order obstruction

Fix the actual bouquet of \(k\ge1\) short branches at root \(r=0\). Each branch has \(t\ge1\) named terminal leaves and \(n=t+1\) edges; \(m=kn\). In an independently graceful compact root-zero branch, only the root incidence can achieve the difference \(n\), since both endpoints of each terminal edge have positive labels in \([1,n]\). The center has label \(n\), all terminals are below it, and any such assignment of terminal local ranks gives the local full spectrum. The fixed coefficient list is thus \(n-1\) entries \(-1\), followed by center coefficient \(n\). Its sum is 1. In a concatenation the branch at block offset \((i-1)n\) contributes \(n(n+1)/2+(i-1)n\). Consequently
\[
S_0=\frac{kn(n+k)}2,\qquad
M-S_0=\frac{kn(k-1)(n-1)}2.
\]
For \(k\ge2\), the only nonzero differences between branch coefficients are \(\pm(n+1)\). Congruence with \(S_0\) is equivalent to \(n+1\mid k(k-1)\): with \(k(k-1)/2\) integral, use \(n(n-1)=2+(n+1)(n-2)\). Compact branch orders independently give the moment bracket, and the constant-step case of §2 proves that this congruence is also sufficient for exact moment. For \(k=1\) there are no swaps, the sole compact labeling has \(S=M\), and the divisibility holds as well. The empty bouquet is the singleton boundary.

This obstruction is restricted to the fixed hub-zero order architecture. In particular it does not forbid ordinary labeling on the same graph or choosing another root or local order. Conversely even on the legal side exact moment does not supply distinctness. With \(k=3,n=2\), the stipulated named positive and collision placements have the same exact moment and each preserves compact branch orders, but only the positive has all weights once. With \(k=2,n=2\), the necessary divisibility fails even though an explicit ordinary hub-zero labeling exists with one leaf above its center. [Both named controls](CONTROLS.md#homogeneous-bouquets).

## 4. Short-branch moment, endpoints and capacity

At the actual chosen lobster root, the long part is the union of its at most two continuation branches, sharing only the root. Let \(L\) be its positive labels and \(V_L\) the sum of its actual differences, with 0 for an empty continuation. The short branches include actual direct leaves. In short branch \(i\), put \(c_i=h(u_i)\), use \(n_i-1\) terminal names with label set \(P_i\), and let \(H_i=\sum_{x\in P_i,\ x>c_i}(x-c_i)\). The exact branch moment is
\[
c_i+\sum_{x\in P_i}|x-c_i|=n_i c_i-\sum_{x\in P_i}x+2H_i.
\]
In a literal full label partition, the sum of positive labels is \(M=\sum_{x\in L}x+\sum_i(c_i+\sum_{x\in P_i}x)\). Adding that sum to the actual weight total gives equality \(S=M\) exactly when
\[
V_L+\sum_{x\in L}x+\sum_i[(n_i+1)c_i+2H_i]=m(m+1).
\]
This also works for an entirely direct branch (\(n_i=1\), \(P_i=\varnothing\)) and the empty parts. With short branches present, let \(g=\gcd_i(n_i+1)\). Necessarily
\[
2\sum_i H_i\equiv m(m+1)-V_L-\sum_{x\in L}x\pmod g.
\]
If imposing a residue on \(\sum_iH_i\), first require the right side divisible by \(\gcd(2,g)\). Only after that division can the reduced coefficient of \(\sum_iH_i\) be inverted modulo the reduced modulus. With no short branches, no modular condition is needed and the displayed identity simply compares the long part's two totals.

Under the exact D326 local conditions, every high terminal source lies on an open path. The \(\ell\) high-source arrows of the path beginning at \(x\) have successive excesses \(x-c,x-2c,\ldots,x-\ell c\). Thus its exact contribution to \(H_i\) is
\[
\ell x-c\ell(\ell+1)/2 .
\]
A path with no high source contributes zero, as do all local complementary pairs and midpoint loops. Put \(q_i=\lfloor(m-1)/c_i\rfloor\); each such path has at most \(q_i\) high arrows, contributing at most \(q_i m-c_i q_i(q_i+1)/2\), since its start is at most \(m\). Therefore, in an exact placement with cut flow \(F_i\), \(H_i\) is bounded above by \(F_i\big(q_i m-c_i q_i(q_i+1)/2\big)\). This is also a bound under local admissibility if \(F_i\) denotes the number of open paths rather than global cut flow. The bound may be loose because actual starts and other occupied resources cannot be reused.

Exact resource selection still requires the actual label partition and exact endpoint balance at **each** numeric resource. In D326's direction from label to weight, each path leaves a \(+1\) label excess at its start and a \(-1\) excess at its end; a retained continuation contributes its literal label indicator minus weight indicator. These endpoint obligations imply the moment but are not recovered from its congruence, scalar value or capacity. The structural pass below independently packs some closed resources exactly. [D326 endpoint balance and capacity](../D326_RESOURCE_CHAIN_SUPPLY/PROOFS.md#3-exact-joint-balance-on-the-original) · [Named open-path control](CONTROLS.md#literal-open-chain-and-ownership-balance) · [Independent reserve supplier](SUPPLY.md).
