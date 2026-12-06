# Independently checked symbolic track controls

The two retained D380 words come from the [symbolically proved named constructions](../D380_TWO_RECEIVER_REFLECTED_TRANSFER/SYNTHESIS.md) and their [compact literal records](../D380_TWO_RECEIVER_REFLECTED_TRANSFER/COMPACT_BINDINGS.json). No archived file was read. These controls do not rerun a historical count or test whether another pairing exists on those frames. Classes below include literal zero-capacity choices as actual names.

| Retained word | Rank permutation in increasing label order | One exact arithmetic description, (a,r,b,s,ℓ) |
|---|---|---|
| D-L2 frame 18 | (6,3,4,5,0,2,1) | (0,4,6,−6,2), (1,1,3,1,3), (5,1,2,−1,2) |
| D-L5 frame 67 | (2,4,1,0,3,5,6,7,8,9) | (0,1,2,2,2), (2,1,1,−1,2), (4,1,3,1,1), (5,1,5,1,5) |

For D-L2 the sorted weight word is (8,4,5,7,1,3,2) along labels (4,5,6,7,8,10,11). The threshold multisets are (0,0,0,0,5,7,7,7) for labels and (5,7,7,7,7,7,7) for differences. On ranks 1–3 mapped to ranks 3–5, A=4 and B=0,0,1. The first length-two cell has candidate coordinates 1 and 9+2t. The last row has candidates 0 and 14. Ranks 5–6 mapped to 2–1 have A=5 and B=0, and candidates 7+2t and 13. The remaining stride-(4,−6) track joins the first and fifth rows. The resulting classes in row order are {b2}, {b1,p5}, {b1}, {p0,p1}, {p5}, {p3}, {p3,p5}, each once. The actual p1 quota is zero.

For D-L5 the threshold multisets are (0,0,0,0,0,5,5,10) and (0,5,5,5,10,10,10). The first length-two track has A=5, B=1 and candidates (1−t,9+3t). The next has candidates (4+2t,10). The singleton has candidates (4,14). The last five rows have A=7, B=4 and candidates (2,22+2t), hence only p3. The row classes are {b2}, {p5}, {p0,b1}, {b1}, {p0}, then {p3} five times. The corresponding literal quotas reproduce D380's full named witnesses.

For these particular words the jumps of size other than ±1 force at least four and five contiguous signed-unit runs, respectively. Neither literal word is C2. Neither is P because the first paired rows must map to cyclic neighbors under either rotated/reflected J; their literal image differences 6−3 mod 7 and 2−4 mod 10 are neither ±1. These statements do not assert a minimum arithmetic-track description or the absence of another C2/P witness on the same placement.

Two elementary inverse restrictions supplement the construction. In an equal-absolute-stride cell a present constant host cannot be hit by the moving branch in the same row, as the difference is positive. Hence that host needs at least cell length minus (k−1) receipts, adding forced demands across cells. If no constant host exists, a length greater than k is impossible. For the single identity track, x_i−d_i=A(i)−B(i)−1≤k−1 and x_i+d_i is strictly increasing. Hosts above k−1 therefore need q_u≤1. For the single reverse track, x_i+d_(Q−1−i)=Q+A(i)+B(Q−1−i)≥Q and x_i−d_(Q−1−i) is strictly increasing. Hosts below Q then need q_u≤1. These are genuine quota-first conditions on those prescribed pairings, not unrestricted pruning.
