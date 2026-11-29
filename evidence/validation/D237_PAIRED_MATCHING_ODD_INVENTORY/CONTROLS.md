# D237 — Named hand controls

[Fixed arithmetic verifier](VERIFY_CONTROLS.py) and [full records](VERIFIED_CONTROLS.json). Each four-section profile is fixed before labels are evaluated. Names are s:i, b:s:b, l:s:b:t and, in the auxiliary, A, B and e:s:b:t. Genuine branch matches use l:s:b:0. Extra pair t retains actual terminals 2t+1 and 2t+2. The representative names and those of the physical reversal use the same within-section branch and terminal indices with section s changed to 3−s. All original and auxiliary edges, labels, actual endpoint differences and digests are in the records.

| Control | h, ℓ, j | Nonunit quotas | Edges | Verified disposition |
|---|---|---|---:|---|
| All-unit, D222 matched backbone | 10, 2, 15 | None | 41 | Closed and graceful |
| One-host dilation | 10, 2, 15 | Left flank 83 | 123 | Closed and graceful |
| One-host balanced α | 10, 8, 9 | Right flank 5 | 45 | Closed and graceful |
| D222 same-order positive | 10, 2, 15 | Left flank 9 | 49 | Ordinary graceful, no paired-lift claim |
| Fixed adverse auxiliary | 10, 2, 15 | Both flanks 5 | 49 | Auxiliary graceful, this particular lift unclosed |
| Two-flank arithmetic family | 20, 2, 35 | Both flanks 3 | 85 | Closed and graceful |
| Two-flank dilation | 10, 2, 15 | Flanks 3 and 87 | 129 | Closed and graceful |

The D222 same-order control appends the eight new leaves to the original left flank center labeled zero, with labels 42 through 49. In the fixed 49-edge adverse auxiliary, the exact extra labels are {4,5,23,24} and their τ images are {5,12,13,19}. The lifted original has the complete even palette. It misses odd differences 33,43,47 and repeats 1,3,27. This single failed lift is a control. The proof separately excludes all auxiliary α labelings on the target, and leaves other paired lifts open. The D236 fold results live in their own preserved evidence and apply to their declared architectures. D237 directly labels the originals.

The verifier evaluates the displayed formulas, reconstructs the actual edges independently of the numerical palettes, and checks 1,042 actual original endpoint differences across originals and reversals (including the fixed adverse). It neither searches for a label nor invokes the protected checker. A graph-and-label digest is SHA-256 of compact ASCII JSON containing the sorted named label pairs and sorted edges (endpoint names sorted within each edge), in that field order.
