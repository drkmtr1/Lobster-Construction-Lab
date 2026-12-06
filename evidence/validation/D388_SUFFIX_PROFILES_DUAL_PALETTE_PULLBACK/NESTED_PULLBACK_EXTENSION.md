# D388 exact nested pullback across all unbranched hull starts

This supplementary selector was proposed by the independent challenger. The integrator independently checked the threshold algebra, both directions and exact count bounds. It extends the a=1 cut-cycle subcase of [SELECTOR](SELECTOR.md) without any new computation.

Take an actual U(q+k) unbranched predecessor with k−1 actual directs and an independently fixed nested root-zero ordinary labeling of its q-edge child, q≥1. Let T(h)=1+c(h), the bijection [1,q]→[2,q+1]. Include q+1 as a sink. This graph has one chain from 1 to q+1, and otherwise disjoint directed cycles. Let ℓ be the number of domain vertices along the chain, so 1≤ℓ≤q. For each cycle C let |C| be its length.

The entire family of exact nested-child pullbacks across this named star window is obtained as follows. Choose r≥0 and a common nonnegative multiplicity n_C for every cut in each cycle. Use multiplicity r at every domain cut of the open chain. Set
```
j = r ℓ + Σ_C n_C |C|,
a = r+1,
j+r ≤ k−1.
```
Sort the cuts including all repetitions, put s_i=h_i+i−1 and compute G from the nested threshold formula. These profiles meet the exact predecessor test with this a and upper pivot a+q+j. Conversely every successful such nested-child pullback has this form.

For necessity, let Y=[1,M]∖S and R=[1,M]∖G with M=q+j. The nested supplier has max R=M, and the exact reflected predecessor rule implies min Y=a because max(a+M−Y)=M. Thus S contains the entire prefix [1,r] and excludes a, and it has exactly r members before a. There are exactly r cuts h=1, and no other h=1. The reflected difference holes are [1,r] and the points a+M−s_i for i>r. Sorting the latter reverses their order. For tail index z=1,…,j−r, the reflected hole g_(r+z)=q+a+z−h_(j+1−z), and hence its inferred threshold g_(r+z)−(r+z)+1=q+2−h_(j+1−z). For the first r holes the threshold is 1. Therefore applying T(h)=q+2−τ(h) to the complete cut multiset gives the same multiset with its r copies of 1 removed and r copies of q+1 added. On the chain this forces the multiplicity r successively at every domain vertex. On each cycle it forces a common multiplicity. The bound a≤k−j is exactly j+r≤k−1.

Conversely choose those multiplicities. T applied to the cut multiset has the stated change of r at the ends, giving the reflected threshold list, the required prefix [1,r] and its exact reflected tail. The derived holes therefore satisfy the exact predecessor reflection and hull tests, and the actual named reconstruction follows. This includes the no-slack case and recovers the pure-cycle selector at a=1. For any eligible actual caterpillar suffix, choosing r=1 and cycle multiplicities zero gives a punctured profile whenever there are at least ℓ+1 actual directs; at most q+1 directs suffice. This corollary uses the exact literal star-window rule and does not require a long-continuation compression guard. With shorter direct capacity the chain or cycle length is an explicit restriction of this family.
