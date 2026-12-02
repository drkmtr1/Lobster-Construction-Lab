# D302 — Exact odd-total transfer supply on core A

**Independent proof review recorded separately. Director disposition pending.** This is the single symbolic Development result after the registered batch. The two observed histories suggested the construction. The proof uses arithmetic on the same actual core for unbounded odd total and does not extrapolate a search result.

## Statement and independently swept source

Take the actual core A, with spine `v0-v1-v2-v3`, edges `v1-a` and `v2-b`, and pendant quotas `(2,0,0,1,α,β)` in the order `(v0,v1,v2,v3,a,b)`. Assume positive integers α,β with α+β odd. The original has m=α+β+8=2k+1 edges, k≥5, and Q=m−5 tokens. Independently place all Q tokens at v0 and sweep from v3 on the reversed declared spine using the same deterministic source S. In the stated order the core coordinates are `(m−2,2,m,0,m−1,1)` and the distinct token coordinates are `3,…,m−3`.

The consecutive sweep assignments are v3=0, v2=m, b=1, v1=2, a=m−1, v0=m−2, then the actual token IDs in increasing coordinate order. The five core magnitudes are exactly `m−4,…,m`. Token magnitudes at v0 are exactly `1,…,m−5`. The full source is graceful and retains all actual names and core incidences. No original endpoint labeling is used to construct it.

**The exact S transfer-only criterion on this domain is α odd**, which here also requires β even. The restriction fixes S, its coordinates and moves T. It makes no assertion about a different source or a history using R.

## Constructive direction

1. For each x in `3,…,k−2`, transfer the two distinct occurrences at x and 2k−x from v0 to b. Their sum is 2k=p(v0)+p(b). These disjoint pairs leave exactly `{k−1,k,k+1,2k−2}` at v0, and put `B=[3,k−2] ∪ [k+2,2k−3]` at b.
2. Transfer the pair at k−1,k from v0 to v3. Its sum is 2k−1=p(v0)+p(v3). Transfer the single occurrence at k from v3 to a, since 2k=p(v3)+p(a). This leaves two names at v0, one at v3, and one at a.
3. For each of any (α−1)/2 distinct x in `4,…,k−2`, transfer the pair at x,m−x from b to a. Both coordinates are in B, the pairs are disjoint, and their sum is m=p(b)+p(a). The count available is k−5, including zero at k=5. Since β is positive and even, α≤2k−9 and the requested count is at most k−5.

The final counts are two at v0, one at v3, α at a and `|B|−(α−1)=2k−7−α=β` at b. No token is moved to v1 or v2. Every transfer preserves the actual full edge spectrum by the occurrence identity, and the coordinates never change. The set of all coordinates remains exactly `0,…,m` with no duplicates. Assign the tokens at each final host to the frozen actual names of that host in order. This preserves the original incidences and terminates after the displayed finite number of operations. The physical reversal with complementary labels follows by instance transport.

## Necessity for arbitrary T-only histories from S

During a T-only history the six distinct core coordinates stay fixed. A singleton midpoint requires the donor and receiver coordinates to have the same parity. A pair transfer changes the number of tokens attached at even-coordinate hosts by 0 or ±2. The equal-coordinate clause never applies to distinct core hosts for this source. The initially even-host token count is zero, since v0 has odd coordinate. The target count is 1+α at even-coordinate hosts v1,v3,a. Odd α is therefore necessary regardless of transfer order or intermediate quotas.

## Relation to the bounded observations and prior domains

At m=13 the constructed transfers specialize exactly to the two recorded complete histories A14 and A32. The other registered core-A goals A23 and A41 fail the exact T-only S predicate by parity. They remain INCOMPLETE for the registered T/R search. L has no first T move at all on this source family. The displayed routing uses the actual intermediate host v3 to reach a and then uses b for part of the same target quota. Every coordinate stays fixed.

The occurrence identities already appear in retained transfer work, including restricted [R193](director_package/upstream_reviews/R193_PRIMARY_EXTRACT.md) and [R220](director_package/upstream_reviews/R220_PRIMARY_EXTRACT.md). The result here is an explicit independently supplied S and an exact parity-limited T-only scope on this named core. The original simple path `a-v1-v2-b` witnesses an ordinary diameter-at-most-five family with v0 and v3 as its nearby branch centers. No novelty, new ordinary coverage or arbitrary-core transfer closure follows. The generalized availability or coordinate-renewal mechanism for unconstrained structures and quotas remains open.
