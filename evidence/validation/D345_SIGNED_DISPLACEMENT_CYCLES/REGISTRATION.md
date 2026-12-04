# D345 frozen originals and finite discriminator

The six named originals and literal reversals in [ORIGINALS.json](ORIGINALS.json) were frozen before rank and free-label attempts. Exact SHA-256 `4d9c2cc5741cdf8254baffc1b81771e3476c891ace19bd7499a29f3d579fb28f`. Every named core, host count, reversal incidence and two-step radius from its actual witnessing spine was independently checked. Orders A–F are 10, 10, 11, 11, 12 and 11. Core orders are 5, 6, 6, 7, 7 and 6. Actual pendant counts are 5, 4, 5, 4, 5 and 5. Only the permutations of actual siblings at their true host map to the same host word. One deterministic literal map to those names checks feasibility; the factorial of each host quota gives its exact number of ways, independent across hosts. There is no quotient on core names, ranks, coordinates or complement.

## Exact counts and issued bounds

The D344 characterization reads a nested rank order by shrinking actual edge intervals, choosing the zero endpoint, walking along the actual nonleaf path of the caterpillar core, and consuming its named leaf edges in order. At a nonleaf path of at least two vertices, choose one of its two orientations. For the first inner vertex with ℓ attached core leaves, either start at that vertex and order its ℓ leaves in ℓ! ways, or start at one of those leaves, go next to the vertex and order the others in ℓ·(ℓ−1)!=ℓ! ways. Each later inner host contributes the factorial of its attached core leaves. The last core leaf consumed and an extension ending at that same last leaf give the same rank assignment. The shrinking intervals recover this choice sequence from the distinct rank order. Thus the count is 4 times the product of these factorials. The nonleaf-path case applies to B–F, with respective leaf multiplicities (2,2), (2,2), (2,1,1), (1,2,1), (2,2). The star in A has either extreme as center, and each named outer order contributes 4!, giving 48.

For s core edges and maximum m, coordinate frame count per nested rank order is 2 binom(m,s)−binom(m−1,s−1) by inclusion and exclusion of the two extreme coordinates. The host words per frame total Q!/∏c_v! for Q pendants. The recursion-state count sums p!/∏j_v! over all 0≤j_v≤c_v and all p=Σj_v. Quotas of type (2,1,1,1) give 60 maps and 171 nodes, four unit quotas give 24 and 65, and five unit quotas give 120 and 326. Every exact bound below is for the literal traversal before any map is tested.

| Case | Rank attempts | Issued nested bound | Exact nested orders | Issued frames | Exact frames | Exact host words | Exact recursion states |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 120 | 48 | 48 | 9,408 | 9,408 | 564,480 | 1,608,768 |
| B | 720 | 64 | 16 | 11,648 | 2,912 | 69,888 | 189,280 |
| C | 720 | 64 | 16 | 24,192 | 6,048 | 362,880 | 1,034,208 |
| D | 5,040 | 32 | 8 | 9,408 | 2,352 | 56,448 | 152,880 |
| E | 5,040 | 32 | 8 | 21,504 | 5,376 | 322,560 | 919,296 |
| F | 720 | 64 | 16 | 24,192 | 6,048 | 725,760 | 1,971,648 |
| **Total** | **12,360** | **304** | **112** | **100,352** | **32,144** | **2,102,016** | **5,876,080** |

Using the looser issued nested bounds in the same formulas gives 6,714,624 maps and 18,678,016 states. B and D together have exact 5,264 frames and 126,336 resource permutations. At a source label x and weight d its possible colors have coordinates x±d, so at most two actual colors can occur. The full four-cell binary upper bounds are 16 final choices and 31 total states per permutation, including the root. The exact nested roster therefore bounds these by 2,021,376 and 3,916,416. Using the issued looser counts gives 21,056 frames, 505,344 permutations, 8,085,504 complete choices and 15,665,664 states. The independent bound proof tightens expectations without revising any issued cap or excluding any named input.

## Traversal and classification conventions

Use lexicographic rank vectors aligned to actual core names, lexicographic admissible coordinate sets, increasing free labels, and lexicographic multiset words in actual core order. The canonical first-gap anchor is its lower actual coordinate for this discriminator. This is separate from the sweep-consistent designation used for the proved fixed-menu geometry theorem. Both legitimate designations are allowed by the general representation. Preserve both complemented frames without assuming their K classes agree. Nonempty remaining gaps use their guaranteed host. Exterior labels use their forced opposite host in an exact allocation.

Every literal full inventory yields N. B additionally requires every arc to stay in its band. K admits every cycle of length at most three, and otherwise requires an own-band cycle with positive slope, nonzero translations, a minimal zero-sum displacement multiset, and the declared greedy realization up to shift and cyclic start. Break the allowed-sign choice in the greedy word by frozen actual host order. K_own is K with all cycles own-band. Keep both per-word and per-frame existence flags. The admissible host word traversal uses no additional pruning or heuristic ranking. [Proofs](PROOFS.md) · [Primary traversal](cycles345.py) · [Independent comparator](comparator345.py).
