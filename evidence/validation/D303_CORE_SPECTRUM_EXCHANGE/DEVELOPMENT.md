# D303 quantified paired-weight exchange on named core A

**Independent proof review passed. Director disposition pending.** This is the single quantified Development result following Discovery. It reproduces the actual A23 receipt without a search and does not change that receipt's provisional status.

## Domain and anchored geometric exchange

Use the actual core A with spine `v0-v1-v2-v3` and additional edges `v1-a`, `v2-b`. In the order `(v0,v1,v2,v3,a,b)`, its original pendant quotas are `(2,0,0,1,α,β)`. Take positive integers α,β with β≥3 and α+β odd, so the actual m=8+α+β=2k+1. Use the independent canonical S construction for this original size, whose core labels are `(m−2,2,m,0,m−1,1)`.

Cut the actual core edges `v1-v2` and `v2-b`. Keep the component `{v2,v3}` fixed, translate `{v0,v1,a}` by −1 and translate `{b}` by +1. This gives

`h=(2k−2,1,2k+1,0,2k−1,2)`.

All coordinates are distinct in 0..m. The two cut magnitudes m−2 and m−1 exchange actual edge ownership. The uncut magnitudes m−4, m−3 and m remain, so the core spectrum is still the five largest weights. This is one authorized two-cut core exchange. It uses no full auxiliary trajectory and retains no supplied pendant allocation.

**On the stated odd-total domain, an exact completion of this exchanged placement exists if and only if α is even.** Necessity is the ordinary degree parity identity. The original coefficients in the named order are `(2,2,2,1,α,β)`. At these coordinates the contribution is α modulo two. At the unexchanged S coordinates the contribution is β modulo two, so these fixed placements have complementary parity requirements on this domain.

## Exact simultaneous allocation for even α

Here β is odd and at least three, so k≥6. The unused labels are `[3,2k−3] ∪ {2k}` and the unused weights are `[1,2k−4]`. Give the two actual v0 leaves labels 4 and 2k and the actual v3 leaf label 2k−4. Their edge weights are 2k−6, 2 and 2k−4. The remaining label set is `[3,2k−3]` minus 4 and 2k−4. Under the baseline expression `x−2` relative to b, its values give exactly `[1,2k−5]` minus 2 and 2k−6. Together these are the full unused weights, once each.

Choose α/2 of the disjoint pairs `(x,2k+1−x)` with `6≤x≤k`. There are k−5 pairs, and α+β=2k−7 with β≥3 gives α/2≤k−5. The smaller members lie in `[6,k]`, the larger in `[k+1,2k−5]`, and none uses a removed label. Assign their actual labels to the α leaves at a. Assign the remaining labels in the baseline set to the β leaves at b. Because `h(a)=2k−1`, a chosen pair `(x,y)` has weights `h(a)−x=y−2` and `h(a)−y=x−2`, simply exchanging the two baseline weights. This proves simultaneous exact usage without making the baseline expression into a prior graceful target. Both core vertices v1,v2 have zero pendant quota, and each restored leaf is assigned bijectively within its actual named original host pool. The finite choices and assignments terminate and transport to the literal original reversal by complementation.

## Scope

At k=6 and `(α,β)=(2,3)` the construction gives the retained A23 allocation exactly. It supplies an unbounded independently varying even-α, odd-β slice skipped by the original S parity, with only cut-weight ownership exchanged. It says nothing about β=1 for this placement, even totals, general cores or other radius constraints. The named geometry already lies in the ordinary diameter-five domain. The accepted D302 symbolic T-only S result continues to cover its own odd-α slice. No new ordinary coverage or novelty claim is made. [Source and cut proofs](SELECTION_AND_PROOFS.md) · [A23 raw certificate](science-001/science-A/RESULT.json).
