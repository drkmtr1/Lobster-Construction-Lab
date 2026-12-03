# D332 all-root obstruction to independent bouquet growth

## Two signed moments

Let \(U_k\) be the actual support-minimal subdivided bouquet, with \(k\) real centers at a hub and one actual terminal each, \(k\ge3\). In an enlarged bouquet let \(t_i\ge1\) be the actual terminal quota of center \(i\), and \(M=\sum_i(t_i+1)\) the number of actual edges. Any alternating graceful schedule at the hub has hub zero, center labels \(c_i\), and every terminal \(x\) below its actual center. Sum all actual differences and all positive labels, each with total \(M(M+1)/2\). Adding the two totals gives
\[
\sum_i (t_i+2)c_i=M(M+1).
\]
For an alternating labeling rooted instead at an arm center, all centers are even-distance vertices and the hub and terminal vertices are odd-distance. Since the signed total is \(\sum_{\mathrm{odd}}\deg(v)h(v)-\sum_{\mathrm{even}}\deg(v)h(v)\), equating it to \(\sum_v h(v)\) gives
\[
\sum_i (t_i+2)c_i=(k-1)y,
\]
with hub label \(y\) and root-center label zero. Both identities use exact injectivity and spectrum and no prescribed palette partition.

## No adaptive full-support cut system

Suppose a supplied alternating graceful source on \(U_k\) admits compatible insertion slots at all actual centers. Then every specified increment vector succeeds, including vectors with zeros. If a selected root quota is held at one, all grown hosts are nonroot, so none can insert at slot 1. Therefore the old maximum edge remains first and gets the enlarged maximum weight. This is the only persistence assumption used below.

1. **Hub root.** Enlarge all \(k\) quotas to the same \(t\), let \(D=t+2\) and choose \(D>k(k-1)\). Then \(M=k(t+1)=k(D-1)\). The hub identity forces \(D\mid M(M+1)\), equivalently \(D\mid k(k-1)\), a contradiction.

2. **Arm-center root, maximum edge to its own leaf.** Hold the root arm at one and give the other \(k-1\) centers quota \(t\). The actual maximum edge still goes to the sole root leaf, and the next edge must go to the hub: no other edge is ready. Hence \(y=M-1=(k-1)D-(k-2)\). The arm-center moment forces \(D\mid (k-1)y\), equivalently \(D\mid(k-1)(k-2)\). Choose \(D\) greater than this positive quantity. The same conclusion covers an initial leaf root: hold its own center at one and grow the others only, preserve the maximum edge, then reroot and complement across it.

3. **Arm-center root, maximum edge to the hub, \(k\ge4\).** Again grow just the other \(k-1\) centers to \(t\). Complement and reroot across the preserved maximum edge, so the hub is zero and the ungrown quota-one center is at \(M=(k-1)D-(k-3)\). The hub moment requires \(D\mid M(M+1)-3M=M(M-2)\), hence \(D\mid(k-3)(k-1)\). Choose \(D\) greater than this positive quantity.

4. **Arm-center root, maximum edge to the hub, \(k=3\).** In the seven-vertex base \(y=6\) and the two other centers have distinct positive labels summing to 4 by the arm-center moment, hence they are 1 and 3. Grow just one of these nonroot centers \(u\) to \(t=5\), leave the other \(v\) at one, and leave the root quota one. This is the independent one-host vector. Put \(D=7\) and \(M=t+5=D+3=10\). Complement and reroot across the same old maximum edge. The hub is zero and the old root center \(r\) now has \(c_r=M\). The hub moment gives \(D c_u+3c_v=M(M-2)\), so \(c_v\equiv1\pmod D\). Its one actual terminal has a positive label strictly below \(c_v\), and \(M\) is already used, so \(2\le c_v\le D+2\). The only option is \(c_v=D+1=M-2\). Undo the complement: the actual new label of \(v\) in the old-root convention must be 2. But under one seam it is its old label 1 or 3, plus either 0 or \(t-1=4\), which cannot be 2. Thus neither nonroot center can admit even the relevant all-magnitude single seam in this subcase.

These cases exhaust all possible roots and first edges: the root is the hub, a center or a leaf, and a center has two possible first edges in the base. The complementation used here is exactly the D331 maximum-edge root transport, with all changed labels and signed comparisons checked by that result. Therefore **every support-minimal \(U_k\), \(k\ge3\), fails adaptive G**, including the fixed named S1 discriminator at all four of its registered nonleaf roots. The proof concerns this specific compatible-cut architecture. Its decisive high-growth test is symbolic and is not an added numerical roster. [Root transport](../D331_DESCENDING_SPECTRUM_REPAIR/PROOFS.md#connected-descending-prefixes-and-the-root-change).

For S1 exact A and H at all four nonleaf roots have independent literal sources: D331's hub triangle labeling and its alternate-child-order center endpoint, transported by genuine whole-arm automorphisms to each actual center. The three-unit example and the scope of known unconditional \(U_k\) supply are retained. Ordinary gracefulness of the bouquets has separate independent suppliers, for example D289's arbitrary unit-arm theorem. The present proof neither requires nor refutes A or H at other roots and magnitudes. It shows that creating seams at empty hosts and dropping the actual D281 representative restriction do not repair full independent same-source growth for this entire family. A genuinely adaptive base across magnitudes, a coupled increment mechanism, or an alternate ordinary route remains possible. [D289](../../../research/D289_RECURSIVE_PAIRING_SPLIT_INDEX.md) · [D281 full-support obstruction](../../../research/D281_SIBLING_KERNEL_INFLATION.md#3-the-singleton-star-obstruction-and-coupled-alternatives).

## A quantitative hub reserve restriction

Allow the hub \(q\) genuine direct leaves, arbitrary old positive center quotas \(t_i\), and put \(T=\sum t_i\). For a compatible system covering every actual center at the hub root, all centers are odd-depth hosts. At any of the center cuts every actual center has shift one: for earlier hosts this is precedence and odd depth, and for later hosts it is the exact pairwise same-side condition. Let \(B_i\) count actual direct labels at or above threshold \(p_i\). Holding direct quotas fixed, an arbitrary vector \(k_i\) raises each center label by \(K=\sum_i k_i\) and the sum of direct labels by \(\sum_i k_i B_i\). The exact hub moment now includes \(2\sum_{\text{actual directs}}h(d)\). Expanding it after insertion, the shared quadratic term \(K^2\) cancels on both sides, and comparing each independent coefficient gives
\[
c_i+2B_i=2m+1-(T+2k)=T+2q+1 .
\]
Thus the center labels share parity, and distinct actual center labels require distinct \(B_i\) among \(0,\ldots,q\). In particular \(q\ge k-1\) is necessary in this architecture. It is a real direct-reserve condition at this fixed hub and is not sufficient or an obstruction to an adaptive root in general.

## Symbolic exit

The family obstruction rejects the universal support-minimal compatible-cut selector even with all roots and all alternating graceful bases allowed. It addresses the actual selected arbitrary-magnitude bridge and is stronger than the failure of one placement, one host or one name order. The issued consequential architectural exit applies before numerical release. S2/S3 remain frozen and unvisited. Assessing a different architecture for those structures belongs to Director reassessment.
