# D386 independent structural criteria

## 1. The boundary edge and its two physical ports

Let W have an alpha certificate as in the unit theorem. Difference 1 in an alpha labeling can only join the last low coordinate to the first high coordinate. One of those positions is w and w has degree one in W. Therefore its actual parent v must occupy the opposite extreme. Removing w and shifting all remaining high positions down by one produces an alpha labeling of the actual tree G=W−w. If w was last low, the removed low position was the last one, and the shifted high block meets the preceding lows with no gap. If w was first high, the removed high was the first one and the rest shift down to its position. The incoming root remains zero. All surviving differences decrease by one, so G is graceful, and v is respectively the first high or last low position.

Conversely, start with an independent alpha labeling of G, root zero, with v either the last low or the first high position. Insert w into the opposite bank at its boundary. For v last low put w one above v and shift every old high up by one. For v first high insert w at v's old coordinate as the last low and shift every high up by one. Edge v–w supplies 1 and the other differences increase by one. The singleton G case takes u=v=0 and w=1, as an actual new high leaf. This port deletion and insertion equivalence recasts the compressed U criterion as a joint requirement on two real vertices in a named smaller window. The lift to U(q) works for every q≥1. The converse from a U transition needs q≥max(1,k−1).

### One-section obstruction

For one section w is high because u=0 is its neighbor. Its parent u must be the largest low, hence the low class contains just u. The window must be a star. All genuine branches have at least one branch-pendant edge avoiding u; they are excluded for q≥max(1,k−1) regardless of branch multiplicities, pendant quotas or the number of directs. Conversely the unbranched window is a star and supplies the unit transition at every q≥1. This is an exact obstruction to this normalization and local U return. The short-boundary example in [the proof](PROOFS.md#2-exact-unit-compression-and-the-sharp-boundary) gives the strongest possible universal cutoff.

## 2. Two consecutive sections, unequal capacities and a sufficient matched selector

Call the current host u and the next v, with the boundary w after v. In G=W−w the color of u is low and v is high. The exact port test requires v to be first high. Let λ be the size of the low bank. Write each actual first-section branch center as A_i in the high bank, at λ+δ_i with δ_i>0. Write each actual second-section branch center as B_j in the low bank, at β_j>0. Their pendant quotas are t_i and s_j. These offsets are distinct within their respective banks and distinct from the boundary positions.

For the purpose of deriving the identities only, collapse the pendant edges at A_i onto v and those at B_j onto u. The same labels on this numerical auxiliary join u to every actual high vertex and v to every low vertex other than u. The edge u–v belongs only once. Its spectrum is [1,λ−1] from the latter edges and [λ,k−1] from the former. Physical restoration raises each A_i receipt by δ_i and lowers each B_j receipt by β_j, with each number shifted by an exact constant because bank sides are fixed. Thus every compact two-section certificate satisfies

```
Σ_i t_i δ_i = Σ_j s_j β_j.
```

This is a full summed-spectrum identity on that named pattern, available for arbitrary branch counts, unequal magnitudes, zero directs and empty sections. If exactly one section has a branch, its strictly positive sum cannot equal zero. Therefore that two-section window cannot make a long U→U return, even with arbitrary actual direct leaves. In particular a direction beginning at a branched u followed by an unbranched v with both relevant suffixes long enough has neither one- nor two-section U transitions at its initial frontier. Varying the actual later subtree size gives this architecture obstruction at unbounded orders. It places no restriction on a successful transition with a hole or a longer or differently rooted construction.

### Independently selectable matched banks with many branches

Suppose the first and second branch quotas admit an actual bijection with matching positive sizes t_1,…,t_s. Let T=Σ_i t_i, let d_u,d_v be the true directs, and set the usable lower/upper end offsets
```
1 ≤ z ≤ T+s+d_v,
1 ≤ y ≤ T+s+d_u.
```
These are the available nonzero low labels and positive high offsets above v. Choose distinct δ_i in both ranges for the paired physical centers A_i,B_i. For each i choose t_i low offsets Z_i and t_i high offsets Y_i, with Y_i=δ_i−Z_i and all elements positive. On each bank the sets Z_i (respectively Y_i) must be disjoint and avoid every center δ_j. Give those centers the labels λ+δ_i and δ_i, and assign the paired respective low branch leaves z and high branch leaves λ+y. All leftover offset positions go to actual directs at v and u respectively. Their counts are d_v,d_u. This chooses labels directly by the given topology, quotas, and offset ranges.

In the auxiliary double star, the paired leaf positions use weights λ−z and λ+y. Restoring the true two edges gives λ+δ_i−z and λ+y−δ_i, exactly the same two weights in reverse order because y=δ_i−z. All such pairs are disjoint in the physical resources and all center and direct incidences keep their weights. The reconstructed G is alpha, with root u zero and v its first high vertex. Insert the actual boundary and stretch by q using the two previous proofs. This supplies a local U→U return at any q≥1 with exact named reconstruction.

An explicit condition avoids any offset search. For prefix sums P_i=Σ_{a≤i}t_a choose in both banks
```
Z_i = Y_i = [T+P_(i−1), T+P_i−1],
δ_i = 2T+P_(i−1)+P_i−1.
```
The reflection of each interval in δ_i preserves that interval. All leaf offsets are in [T,2T−1], and the distinct increasing δ_i are ≥2T. Both bands need capacity at least δ_s=4T−t_s−1. Thus d_u,d_v≥max(0,3T−s−t_s−1) is sufficient. Choose a largest quota last to minimize this bound among these explicit orders. No hypothetical leaf is inserted. With a single matched pair of quota t, the sharper choice Z=Y=[1,t], δ=t+1 works even without directs. For zero branches the double star itself supplies the ports. The explicit multi-pair guard gives arbitrarily many heterogeneous matched branches and unbounded magnitudes. More economical disjoint packing can satisfy the general criterion without its displayed sufficient bound. Failure of this criterion is not a general obstruction.

## 3. Composition and the missing renewal theorem

A directed spine admitting a segmentation into the proved U-returning sections and a terminal supplier is independently supplied. This includes unbranched stars of any direct quota, matched two-section blocks with the literal packing guard, and a direct-leaf launch followed by the exact two-section discharge when its t,q condition holds and the actual U suffix is supplied. The launch/replacement/terminal-star chain in [PROOFS](PROOFS.md#hole-replacement) is another independent route. These tests use actual branch/terminal sizes and structural incidence before constructing labels. Once an actual segmentation has these guards, compose from the terminal back to the root. The suffix length drops at each transition and all actual names and resources reconstruct. A single proposed hole state is never a proof that the remaining named subtree supplies it.

The exact compressed predicate works at any window width with the high-band condition, and the port obstruction applies in particular to U1 and U2. Longer windows alter the port tree and may bypass their point of failure. With an unrestricted terminal window the consumer still entails finding a full labeling under its chosen root normalization. Certain D385 directions first succeeded with H2 at their recorded PROVISIONAL lane scope, and other locally feasible H arrivals ended in exhausted suffixes. The closed language of independently available nonterminal H states for arbitrary branches and quotas remains a proof duty. Neither the compression bound nor the successful symbolic compound choices establish one-hole adequacy throughout R₀.

The remaining selector must account jointly for the availability of the two ports, exact low/high offset-sum allocations, the possible unique exceptional edge and a renewable or terminal suffix state, including heterogeneous unmatched banks and actual clustered low-direct sections. A future Director decision could discriminate a width-two paired-port rule driven by a one-exception compensation budget against long-window branches where the weighted moment obstruction persists. The appropriate inputs would be matched actual quotas and directed suffix geometry, with an independently derived return criterion and exact provisional evidence. D386 has no such execution authority.
