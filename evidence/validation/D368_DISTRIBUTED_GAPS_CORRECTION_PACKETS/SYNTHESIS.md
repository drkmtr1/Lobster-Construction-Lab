# D368 mechanistic synthesis and candidate closure conditions

## Exact parity selector on a supplied frame

For any literal bijection f, \(S(f)\equiv \sum_v\deg_T(v)f(v)\pmod2\). The label sum is K and every actual original pendant has degree one. Therefore
$$
S(f)-K\equiv\sum_{u\in C}(\deg_T(u)-1)h(u)\pmod2.
$$
Every quota-respecting pendant assignment of the same frame has this common parity. Transfer t reserved labels from cut r to z. The change in h is \(t(\mathbf1[g(u)\ge z]-\mathbf1[g(u)\ge r])\). Hence parity flips exactly if t is odd and an odd number of original-even-degree actual core names have ranks in \([\min(r,z),\max(r,z))\). A fixed scaffold with even N has the same parity across all one-gap cuts. For odd N, moving past one core rank toggles precisely at an original-even-degree name. This is an exact parity diagnostic. It gives neither selection of sufficient radius nor attainment of all intermediate totals in a holey alphabet.

## Exact factor for cross-incidence interference

Take two disjoint actual transpositions. Each pair sweeps one numeric interval, say I and J. The directions of its two endpoints are opposite signs. For cross edge ab with endpoint changes a→a′ in the first pair and b→b′ in the other, write their directional signs as ε and η. Let \(\gamma\) sum εη over all actual cross edges and let \(L_k\) be the ordinary real length of \(I\cap(J+k)\) for any integer k. Let \(d_1,d_2\) and \(v_1,v_2\) be the separate old-state changes in total and integrated discrepancy, respectively. Then
$$
\Delta S=d_1+d_2-2\gamma L_0,\qquad
\Delta\lambda_k=v_1(k)+v_2(k)+\gamma(2L_0-L_k-L_{-k}).
$$
For the total, the correction on one shared incidence is the mixed finite difference
$$
|a'-b'|-|a'-b|-|a-b'|+|a-b|.
$$
The derivative with respect to a is \(\operatorname{sgn}(a-b)\) off the breakpoint. Varying b from b to b′ changes this derivative by −2η on the interior of J and zero outside, up to endpoints of measure zero. Integrating over the oriented a sweep gives −2εηL₀. For the ramp write \((k-|x-y|)_+=(x-y+k)_+-2(x-y)_++(x-y-k)_+\) for k≥0. The mixed change of \((x-y+t)_+\) is \(-\epsilon\eta L_{-t}\), by integrating its step derivative over the shifted interval. Thus the ramp correction per shared edge is εη(2L₀−Lₖ−L₋ₖ). Sum over actual cross edges. Each edge outside this set has no mixed correction. All swept intervals for endpoints in the same transposition are identical, so the factor γ applies to both identities. Touching intervals have overlap length zero. If γ=0, every signed ramp is additive, even if actual cross incidences exist. If γ≠0 and L₀=0, the shift aligning the two left endpoints has positive overlap, so some ramp necessarily differs although the total is additive. If L₀>0, the mismatch at k=m is minus the total correction. The cross-edge signs of four moved vertices are the two positive and two negative choices of the two-by-two array, so \(|\gamma|\le2\).

On a balanced parent, exact pair balance is equivalent to \(d_1+d_2=2\gamma L_0\). Thus matching opposite single total changes is a complete balance screen on A/B and when γL₀=0, and generally misses valid C corrections. Finding such a pair, evaluating its actual P, and selecting a usable successor remain different obligations.

## Observed mechanisms and discriminators

- All seven one-gap menus already have an exact frame, and each tested two-gap menu also yields an exact frame. Both selected primary frames are exact in each case. Consequently this tranche demonstrates reproducible alternate entry geometries and losses of parity/radius after reallocating a cut. It observes no rescue of an original that failed its one-gap menu. The recorded parity and interval data separate remaining capacity holes from geometric failures. [Per-original outcomes](OUTCOME.md)
- **S1 two-gap:** the class-C move swaps b:0:1↔b:1:0 and l:0:0:0↔s:0 on their actual names. Its two single changes total −16 and +2. Cross incidence index 4 has old weight 7, respective one-swap weights 1 and 5, and joint weight 13. Its mixed correction of +14 restores exact balance and the joint P moves 36→8. The B best instead uses b:0:0↔l:0:0:0 and b:1:0↔l:2:0:0 with disjoint incidences and opposite totals +4 and −4. It reaches P=4 and a retained C correction then reaches checked zero.
- **S3 two-gap:** the selected A packet swaps l:0:0:0↔l:4:0:0 and s:2↔s:4. Each constituent is individually balanced. Their separate P values are 28 and 21 from P=17, while the joint move gives P=4. The overlap has opposing signs and no nonincreasing first constituent. This is a retained instance of the D367 obstruction in the larger actual move family. S3 has strict continuations at the selected successors without a checked zero in the declared depth.
- **S6 two-gap:** the selected A constituents from P=6 reach P=0 and P=7 separately, while their union has P=1. A nonincreasing first step exists, but neither sequential ordering realizes the full packet without an increase at one step. This distinguishes initial admissibility from realization of the specific two-move endpoint as a monotone path.
- **U3:** at the one-gap root the A and B class-best packets lead from P=7 to P=3 with exactly the same signed increment and hence the same weight histogram. Their literal label maps differ. The A first move is joint-only under nonincrease, and the B constituent totals are +4 and −4. At the selected A successor, the retained second menu has strict A and S choices; at the B successor it has strict S, A, B and C choices. The separately retained D366 C57 start also has P=3 and the same original K=210, with no strict endpoint in its 18,165-proposal menu. All these comparisons are provisional. The old seed supplies neither an arbitrary-start conclusion nor an independent entry.

The strongest candidate generalization is a **reachable, named carrier invariant** combining a jointly selected parity/radius-compatible frame with actual incidences, available displacement intervals, cross-edge signing, and a successor rule that retains progress. A scalar P or histogram alone loses the physical information needed to distinguish the observed continuation menus. A proposed invariant is falsified on its claimed reachable domain by an admissible jointly constructed seed with no compatible packet or by a selected successor that violates the invariant. The U3 retained diagnostic tests arbitrary-start claims only, unless independently shown to lie in that domain. The present menu neither selects such an invariant nor proves closure or termination. A4 on the fixed residual remains open. [Single closure worksheet](DECISION.md)
