# D371 joint moments and binary spectral factorization

Throughout, unused label and difference resources are actual named-frame inventories. Quotas are nonnegative integers at distinct actual core coordinates. An allocation uses every resource exactly once and fills every real quota. Input instances can result from literal forced or exceptional debits. [D357 quota coefficient](../D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md) [D370 exceptional conditioning](../D370_EXCEPTIONAL_LABEL_NONVANISHING/PROOFS.md)

## 1. Joint first moment, second moment and actual pinning

Let R consist of integers from a reserve interval I, allowing holes after debits. Every positive residual host is strictly below or above I. Write T for the sum of required differences, J for the sum of R, and L,U for the respective lower and upper quota-weighted coordinate sums. If X is the actual lower-side label set, its total is \(2\sum X-J-L+U\), by adding the actual differences with their known signs. Hence
$$
\sum X=F=(T+J+L-U)/2,\qquad \sum(R\setminus X)=J-F.
$$
Squaring the literal edge differences and summing gives the required dot product
$$
\sum_x xh(u(x))=Q=(\sum_R x^2+\sum_u q_u h(u)^2-\sum_D d^2)/2.
$$
Both values must be integral. For references \(p_L,p_U\) chosen among positive-quota hosts on their respective nonempty sides, put G equal to the gcd of all within-side coordinate offsets from these references. Subtraction of the reference contribution to the dot product gives
$$
Q-p_LF-p_U(J-F)=\sum_{u\ \mathrm{lower}}(h(u)-p_L) S_u+
                  \sum_{u\ \mathrm{upper}}(h(u)-p_U) S_u,
$$
where \(S_u\) is the sum of labels assigned to actual u. Every term is divisible by G if G>0. When G=0 all terms vanish and equality is required. An empty side has actual sum zero and contributes zero regardless of its formal reference. Use \(\gcd(\varnothing)=0\) and the exact equality for the empty allocation. Changing a reference changes the reference contribution by a multiple of G. Keep also the actual cardinality and attainable subset bounds, the exact quotas, and the literal difference and label inventory. The gcd condition alone does not enforce them.

In the retained E1 G2:013 forced branch, R={4,5,6}, D={2,3,4}, lower hosts 1 and 3 and upper host 8 have unit quotas each. Thus \(T=9,J=15,L=4,U=8\), so F=10. The square equation is \(2Q=77+74-29=122\), Q=61. At references 1 and 8 the contribution is \(10+8\cdot5=50\), and G=2. The congruence fails. The retained reader uses reference 3, giving 70, with exactly the same residue. This independently excludes the conditioned target by arithmetic on its stated inventory.

For two lower hosts \(\alpha,\beta\) and sole upper \(\gamma\), suppose \(\beta\) has one actual slot. The equations give
$$
Q=\alpha F+(\beta-\alpha)x+\gamma(J-F),
\qquad x=(Q-\alpha F-\gamma(J-F))/(\beta-\alpha).
$$
A successful pin requires integer x in actual R, its literal difference in D, and its actual receiving quota. If any fails, no allocation. Otherwise debit x, its one actual weight, and that physical quota, retaining all holes. Reflect to treat two upper hosts. The E1 residual with \(\beta=3\) would require \(x=11/2\).

In general the separate sums satisfy the two side-sum equations and \(\sum_u h(u)S_u=Q\), along with every host's attainable sums of \(q_u\) eligible labels. All these must pairwise respect actual slot and resource capacity. Linear independence after imposing the sum constraints, a linear combination singling out a host, or integer bounds shrinking to one value can pin some \(S_u\). When a forced sum has only one eligible size-\(q_u\) label subset, every completion must put that subset at u. This applies to a singleton with a unique label or to attainment of the sum of the \(q_u\) smallest or largest distinct eligible labels. A numerical sum alone can have multiple subsets, and their literal differences, overlaps and physical compatibility still must be checked before any receipt is used. This is a conditional pinning rule on true resources and never replaces the full spectral test.

## 2. Exact conditional extrema on a consecutive interval

Let the labels be [r,r+c+v−1], with c lower and v upper slots and fixed lower sum F. Sort each side's actual slots by host coordinate increasingly to maximize its dot product with its assigned labels, and decreasingly to minimize it. A strict inversion across distinct coordinates has strictly nonzero rearrangement gain. Repeated slots at one physical host produce the same pool. For the chosen respective order set \(\alpha_i\) and \(\beta_j\) to the physical slot coordinates. Fixing a lower label subset fixes the merge of these two lists. If \(y_i\) counts upper slots preceding lower slot i, the lower label is \(r+i-1+y_i\); consequently \(0\le y_1\le\dots\le y_c\le v\) and
$$
Y=\sum_i y_i=F-cr-c(c-1)/2.
$$
Conversely every such vector gives the literal ordered partition and pool word. Empty sides have their unique merge and total. Invalid Y or nonintegral F has no such merge.

Let \(M_0\) be the dot product when all lower slots precede upper. The upper slot j passes lower slot i exactly when \(j\le y_i\). Each crossing of consecutive numerical labels changes the dot product by \(\alpha_i-\beta_j\). Thus
$$
M(y)=M_0-\sum_i \sum_{j\le y_i}(\beta_j-\alpha_i).
$$
For holes the known first/second moments still apply, but a crossing changes dot product by the actual rank-label gap times this coordinate difference. The displayed unweighted cell sum is for consecutive labels.

The cells \((i,j)\) included by \(j\le y_i\) form an order ideal in the finite grid order with predecessors \((i,j-1)\) and \((i+1,j)\) where present. Conversely every such ideal gives a legal y. Its size is Y. With both lists ascending, costs \(c_{ij}=\beta_j-\alpha_i\) are nondecreasing from predecessors to successors. Sort by increasing cost and use a topological order inside ties, for example decreasing i and increasing j. The Y-cell prefix is an ideal and minimizes loss even against the unconstrained collection of Y cells. With both lists descending, costs are nonincreasing along the precedence, so the analogous Y largest cells maximize loss and minimize M. These yield exact conditional extrema by sorting supplied cell costs. No feasibility or optimization experiment is needed for the proof.

Every optimal ideal includes all strictly better cells and no strictly worse cells, with an ideal of the prescribed remaining size in the tie class. Hence the physical pool at that moment extremum is unique exactly when that tie class supplies a unique ideal of the required size, since different y give different lower-side label subsets and within-side rearrangement fixes each pool at a given y. Empty cuts and a strict threshold gap are immediate uniqueness cases. More explicitly in a tie poset P with k remaining selections, a cell x can occur iff \(|\downarrow x|\le k\), and can be absent iff \(k\le|P\setminus\uparrow x|\), with cones inclusive. The necessity is closure, and sufficiency follows by extending the downset or taking a prefix from the ideal excluding the up-set. An optional cell therefore characterizes a tied optimum. This describes ties without dividing by sibling permutations.

To smooth a legal pair, put \(y_i=A,y_j=B\) with i<j and \(B-A\ge2\), using the last minimum and first maximum as in D369. Increment \(y_i\), decrement \(y_j\). The loss change is the added cell minus the removed:
$$
(\beta_{A+1}-\alpha_i)-(\beta_B-\alpha_j)
=(\alpha_j-\alpha_i)-(\beta_B-\beta_{A+1}).
$$
Thus a sufficient spacing condition for the canonical near-flat shape to maximize M in ascending order is that each adjacent upper-slot spacing is at least the entire lower-coordinate span. A strict inequality makes each nontrivial smoothing step strictly improve M, so the canonical optimum is unique. In descending order use the respective magnitudes to deduce the canonical minimum. These conditions can fail when an upper host has repeated slots. The exact ideal rule still applies. Another pinning regime in ascending order is a highest lower singleton \(\beta\) whose host-coordinate separation from every other lower host exceeds the upper-coordinate span. Every cell of its row is cheaper than every cell at another lower host. Then \(y_c=\min(Y,v)\) and its exact label is forced at the conditional maximum. Reflect for the corresponding reversed-side rule. Use the literal difference inventory to justify any spectral assignment. Moment extrema can reject or force an actual candidate in a supplied frame, with no implication of independent geometry selection.

## 3. Binary multigraph and exact quota polynomial

For a supplied instance whose every label has at most two distinct eligible actual triples, construct a multigraph with the actual differences as vertices. Each label contributes one named edge between its two option differences, with the actual physical host on each endpoint. With one option use a one-choice loop, with two actual hosts giving the same difference use a two-choice loop, and reject a row with no option. A choice of one permissible endpoint per label receiving every vertex exactly once corresponds bijectively to a pool word when its host loads are the actual quotas. No sibling permutations are counted. Include isolated required differences in the graph.

A connected component cannot trade differences with another component. Each edge allocates one endpoint and each difference must receive one, so \(|E|=|V|\) is necessary in every component. Conversely any balanced connected multigraph is unicyclic: a spanning tree uses \(|V|-1\) edges and exactly one additional edge closes the unique cycle, possibly a loop or a two-edge parallel cycle. Leaves outside the cycle force their sole incident edge to select that leaf. Peel to the cycle. Around a nonloop cycle, either orientation assigns one head per vertex, and selecting one cycle edge's endpoint fixes the rest. At a loop use its one or two literal choices. This proves sufficiency for uncolored perfect support only, and fully describes the color-bearing choices.

Write \(\mathbf{x}^b\) for the receipt monomial of the forced options, including a forced loop, and \(\mathbf{x}^{a_i},\mathbf{x}^{b_i}\) for the actual host-receipt monomials of the two alternatives on each remaining cycle or two-choice loop. Integer allocation count at quota vector q is
$$
N=[\mathbf{x}^{q}]\,\mathbf{x}^b\prod_i(\mathbf{x}^{a_i}+\mathbf{x}^{b_i}).
$$
Vertices and edge identities from different components are disjoint, but components may share host variables. Use exact convolution of their receipts. Independent extraction of local coefficients requires a proved disjoint host partition or an exact local load split proved to hold in every globally feasible allocation. A single compatible but nonforced split contributes just one term of the convolution. In the Laurent ring factor out one base monomial per cycle and let \(v_i=b_i-a_i\). Coefficients count subsets of these switch vectors at the target residual load. A zero switch vector doubles every attained coefficient. More generally reversing the baseline exchanges v with −v and shifts its base monomial. After compatible sign normalization group equal switch vectors; in characteristic two, a repetition n gives one factor \(1+\mathbf{x}^{2^j v}\) for each set bit j of n. This is an exact parity regrouping. Distinct subset sums are equivalent to the absence of any nonzero coefficient relation using \(\{-1,0,1\}\) on the switch vectors. A uniquely attained vector implies oddness, as does an odd number of representations; pairwise different switch vectors do not suffice. For every chosen binary alternative, read the actual host on each selected endpoint, check quotas, and distribute to named sibling slots. For an empty balanced instance with all quotas zero use count 1 and empty allocation. [D357 cycle algebra](../D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md) [D358 typed components](../D358_ALGEBRAIC_CERTIFICATE_SELECTION/PROOFS.md) [Related D340 option graph](../D340_PAIRED_REFLECTION_SWITCHING/PROOFS.md)

## 4. Two-host specialization with arbitrary retained holes

Take two positive hosts \(p<q\), both exterior to the original reserve interval, with any remaining subsets of its labels and required differences.

If both are on the same side, the two different eligible differences of a label differ exactly by \(q-p\). Distinct actual labels on that fixed side give distinct pairs and there are no identical two-host weights. Nonloop edges form subpaths of the arithmetic progressions of step \(q-p\), including isolated difference vertices. A missing second option gives a forced loop. Each balanced component is a path with exactly one loop, and all choices are forced by its cycle/leaf argument. For an unsupported label or imbalanced component the count is zero. After successful component balance, test the one actual load vector against both quotas.

If the hosts are on opposite sides, each label x has potential differences \(x-p,q-x\), whose sum is \(q-p\). The same two difference vertices can have at most two nonloop label edges, coming from the reflection pair \(\{x,p+q-x\}\). A balanced two-vertex component with both nonloop edges has two choices, sending both labels to one actual host or both to the other. With only one nonloop edge and a forced loop, the options are forced. A one-vertex component away from the midpoint has forced loop choices only. The unique possible midpoint label gives a two-choice loop exactly when present and its common difference is required. If an isolated difference or conflicting multiple loops cause imbalance, reject. These statements use the actual retained holes and eligibility, even when a reflected label or its required difference is missing.

Mark one host by z and let its target quota be k, with the other quota complementary to the number of labels. Let f count its forced receipts, p count balanced double-edge components and e count valid two-choice midpoints. With exact component balance and e in {0,1}, the integer count is
$$
[z^k]\,z^f(1+z^2)^p(1+z)^e.
$$
Write \(r=k-f=2j+\epsilon\), \(\epsilon\in\{0,1\}\). If r<0, \(j>p\) or \(\epsilon>e\), the count is zero. Otherwise it is \(\binom{p}{j}\), with parity odd iff the one-bits of j are a subset of those of p by Frobenius over \(\mathbb F_2\). Choose j pair components and the midpoint precisely when \(\epsilon=1\), then take the forced choices and name the host pools. Check the other quota and literal full residual inventories. Same-side cases use p=e=0. One positive host uses the one actual option for every label, with exact used differences and quota; zero positive hosts allow only the empty instance. Complementation preserves all counts and transfers the allowed reconstruction. D357/D359 treat the full reflected inventory and isolated opposite-host block respectively. This extends that supplied-frame factorization to all the eligible forced or reflected subcomponents left by arbitrary literal holes and to same-side chains. It does not independently select a compatible two-host residual. [D357 two-host cancellation](../D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md) [D359 isolated component](../D359_PARITY_PRESERVING_CORE_PROMOTION/PROOFS.md)
