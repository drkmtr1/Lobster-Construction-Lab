# D335 exact mathematical integration

## External statement and named transport

Let G be a finite simple tree on an actual finite vertex type V, let c: V → ℕ be the literal pendant quotas, and let q = |{v ∈ V : c(v) > 0}|. The pinned declaration `FixedCore.TreeEncoding.poly_parity_packet_two_sites` requires distinct actual sites u and v and the inclusive inequalities T(n,q,0) ≤ c(u) and T(n,q,0) ≤ c(v). Its conclusion is `GraphGraceful (leafExtension G c)`. The statement has no other source, size, root, adjacency or extremality premise. The adaptive estimate inside the proof is used through its proved comparison with the no-discount trigger. The independently written audit proposition uses the declared no-discount endpoint. [Pinned statement](https://github.com/Aky-lab/graceful-leaf-threshold-preprint/blob/099ec10e6484e778d9f8108298d8de7afd91fc5c/lean/Next/TreeEncodingPolynomialParityPacket.lean) · [Marked two-bank transport](https://github.com/Aky-lab/graceful-leaf-threshold-preprint/blob/099ec10e6484e778d9f8108298d8de7afd91fc5c/lean/Next/ParityPacketTwoBank.lean).

For a nonleaf core G, its old vertex fiber maps identically to the named core. At each actual host, identify `Fin (c w)` bijectively with its actual pendant names, in any fixed order. Old adjacency gives exactly core edges, and each added vertex is adjacent exactly to its actual host. There is no new–new adjacency, so the map preserves and reflects incidences, including for zero quota. Pull back the label bijection to [0,M]. Distinct vertex labels put every actual edge difference in [1,M]. The graph labeling condition supplies an actual unordered edge for each of those M weights. The actual graph has M unordered edges, so surjectivity gives a bijection and both inventories are exact. [Pinned graph semantics](https://github.com/Aky-lab/graceful-leaf-threshold-preprint/blob/099ec10e6484e778d9f8108298d8de7afd91fc5c/lean/Next/TreeEncodingGraceful.lean) · [D334 source trace](../D334_POLYNOMIAL_REDUCTION_CERTIFICATION/SOURCE_AUDIT.md).

## Exact parity split

With 2 ≤ q ≤ n, the no-discount trigger is

```text
T = (q−1)²(1236n + 1200q − 3764).
```

The bracket is at least 1108 at n = q = 2, is even, and is strictly less than 2436n. Since (q−1)² < n², it follows that 0 < T < 2436n³ and T is even.

Choose an actual maximum-quota host r. Suppose fewer than two sites meet T. Every nonroot quota is then strictly below T. Removing one actual named pendant from each odd nonroot quota to form the parity base gives even remainders at most T−2, including zero remainders. With q−1 positive nonroot quota hosts, the aggregate even demand satisfies E ≤ (q−1)(T−2). Let o count the odd nonroot hosts, S = n+o, and b = S−1. The D334 independent maximum bound A′(S) and ratio bound R(S) give the sufficient cutoff

```text
M ≥ A′(S) + R(S)[2b + 2(q−1)(T−2) + 1].
```

With two sites meeting T, the exact external endpoint supplies the original after its Director acceptance. With E = 0, the unscaled case M ≥ A′(S) is sufficient on the independent reservoir branch, including q = 1. The singleton, edge and star are elementary. [D334 exact reservoir](../D334_POLYNOMIAL_REDUCTION_CERTIFICATION/PROOFS.md) · [D333 named method](../D333_POLYNOMIAL_LOBSTER_SEEDS/PROOFS.md).

Because S ≤ 2n−1, A′(S) = O(S² log S), R(S) = O(S), and q ≤ n, the uniform sufficient total-size tail is O(n⁵). This reduction leaves the finite-at-each-order magnitude complement across unbounded core sizes. The earlier D309 unconditional alternate keeps its independent status. [D309](../D309_COMMON_CENTER_EXCHANGE/PROOFS.md).

