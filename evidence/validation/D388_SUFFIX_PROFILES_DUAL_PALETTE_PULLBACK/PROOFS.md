# D388 exact suffix spectra and inverse gap profiles

Let J(q,j,S,G) mean a rooted q-edge actual tree on occupied labels [0,q+j]∖S with root zero and required weights [1,q+j]∖G. Both label endpoints are occupied, S consists of j internal positions, and G consists of j distinct weights. Use exact positive differences and literal vertex names. The interval [b,c] is empty when b>c.

## 1. Forced-extremal rooted path comparison

Write the occupied labels 0=x₀<⋯<x_q. Alternating extremes along the named path gives x₀,x_q,x₁,x_(q−1),… . After each edge delete its departed endpoint from the active set and keep the edge's far endpoint as the next active root. Each edge uses the entire active span. The remaining span strictly decreases, so its differences a₁,…,a_q are strictly decreasing.

Compare to the requested decreasing d₁,…,d_q. Induct while d_i=a_i. The only pair attaining the active span is the pair of active extremes. The active root is one extreme and has just one forward edge after its forced prefix. Even if the prescription only fixes a multiset, the largest required remaining weight must be realized somewhere in the remaining path. Since its only possible pair uses the active root, it is forced on that forward edge. This establishes the exact named prefix. At a first discrepancy d_i>a_i the prescribed remaining weight exceeds the entire active span, so no completion of the prescribed rooted path exists. At d_i<a_i the maximum-span argument stops and proves no more. For example with occupied {0,1,3}, requested {1,2} is feasible on 0–1–3 even though its maximum 2 is smaller than the alternating span 3. With complete equality the explicit list supplies the unique named solution under these exact targets. A zero-edge path is immediate.

Write G_a for the unused weights of the alternating supplier and G_d for the requested holes in the same full weight hull. When unequal, let t be the largest element of their symmetric difference. If t∈G_a∖G_d, the requested list contains the first differing larger weight, so the prescribed path is impossible. If t∈G_d∖G_a, the supplied list has that larger weight and the forcing stops without resolution. Equal sets give the supplier. This criterion uses both exact inventories and the fixed root and endpoint.

## 2. Exact magnitude-sensitive local template

Take the named u–v–w window with b₀,b₁ each attached to u and one leaf l₀,l₁ at the respective branch. For any q≥6 put u=0, v=q+4, w=1, b₀=q+5, b₁=q+6, l₀=q+3 and l₁=4. Here k=6. The spine edges have q+4 and q+3. The branch-center edges from u have q+5 and q+6. The respective pendant edges have 2 and q+2. Thus the settled spectrum is exactly {2}∪[q+2,q+6], independently of a suffix. The surviving occupied physical labels, including w, are [1,q+2]∖{4}. Translate by −1 to get J(q,1,{3},{2}).

The normalized occupied labels are {0,1,2}∪[4,q+1]. The first five alternating spans are q+1,q,q−1,q−2,q−3. After those edges the root is q−1 and its active interval of occupied labels has lower endpoint 4. The next span is q−5. For q>6 the sixth prescribed weight q−4 is present since q−4≥3. It is strictly larger than the available span. For q=6 that weight is precisely the omitted 2 and the actual alternating path 0,7,1,6,2,5,4 has all required weights {1,3,4,5,6,7}. The template therefore has a compatible prescribed rooted path exactly at q=6. This is an exact fixed-target obstruction at q>6 and makes no assertion about other labelings of the original tree. The proof uses actual original local edge incidences and all occupied labels.

## 3. Nested cut-threshold theorem and inverse

Consider an independently supplied rooted graceful labeling on [0,q] whose edge intervals, in decreasing original weight, are nested. A numerical cut h lies between h−1 and h, with 1≤h≤q. An edge crosses just when its interval includes both sides. Since the weight-q interval is [0,q], the edges crossing are the initial part of the nested order, with original weights τ(h),…,q. Inserting one label hole at that cut adds one exactly to those differences.

For the endpoint zigzag 0,q,1,q−1,… the first edge with its left endpoint at least h has index 2h, if reached. The first edge with its right endpoint less than h has index 2(q−h+1)+1, if reached. These follow by alternating the left endpoint increase and the right endpoint decrease by one. Thus the crossing count and disappearance threshold are
```
c(h) = min(2h−1, 2(q−h+1), q),
τ(h) = q+1−c(h).
```
Coincident limiting counts only indicate that the path ended or both numerical bounds coincide; a cut is counted once per edge.

Let s₁<⋯<s_j be the internal label holes of the enlarged [0,q+j]. Increasingly relabel the old ranks to occupied positions. Exactly s_i−(i−1) occupied positions precede s_i, so the old cut is h_i=s_i−i+1. It is between 1 and q. Repeated h_i correspond to adjacent holes. Conversely any nondecreasing old cut list h_i, with repetitions allowed, gives the strictly increasing internal s_i=h_i+i−1. For a positive base weight d the stretched difference is
```
d + |{i : τ(h_i) ≤ d}|.
```
It is strictly increasing in d. If the thresholds are sorted τ_(1)≤⋯≤τ_(j), each increment at threshold τ_(i) skips exactly position g_i=τ_(i)+i−1, including successive skips for repeated thresholds. These are the exact unused differences. The endpoint labels remain 0 and q+j and weight q+j is taken. For j=0 there are no holes. For q=0 a legitimate occupied hull has just zero and j=0. For q=1 every internal hole pulls back to the sole cut, so the equal hole sets are {1,…,j} and the actual edge uses 1+j.

Nested edge intervals here have all lengths q,q−1,…,1. Each interval shrinks just one endpoint by one at each step, so each of the q original cuts disappears once (including the final sole cut of weight 1). Hence h↦τ(h) is a bijection onto [1,q]. For prescribed G sorted increasingly, the only compatible threshold list is τ_(i)=g_i−i+1. It is nondecreasing. It lies in [1,q] exactly if max G≤q+j−1, for a valid j-set with j>0. Pull each τ_(i) back by the unique cut and sort the resulting cuts. Then s_i=h_i+i−1 gives the unique S in this fixed nested-labeling family. For prescribed S and G compatibility is precisely equality of these derived profiles. This inverse independently supplies labels on the existing named tree, not a new incidence structure.

## 4. Endpoint templates and eventual path compatibility

Use D387's endpoint-only local template with fixed k,j, hull start a and sign, physical low holes x constant and physical high holes q+r. Let M=q+j for this suffix. Normalized holes are x−a or q+r−a with positive sign, and M+a−x or a+j−r with negative sign. For every q in the stable band domain (in particular q≥2k), their order stabilizes with constant holes before affine holes. For either sign, this order is actually already fixed by the physical left/right order and orientation for admissible templates. The cut h_i=s_i−i+1 then has form d or q+1−b with fixed positive integer d or b. In the first case c∞=2d−1, with c(h_i)=c∞ once q≥c∞. In the second c∞=2b, with the same conclusion once q≥c∞. This follows by comparing all three terms of the minimum above. Thus all eventual path difference holes have slope one in q. In descending order c∞_(1)≥⋯≥c∞_(j), the holes are
```
q+i−c∞_(i),  i=1,…,j.
```

Under the exact D387 band/transport hypothesis its local G consists of constants from same-type exceptions and values q+δ from opposite-type exceptions, with their literal incidences fixed. The exceptional lower boundary pivot belongs to the lower affine type. For each finite q compute actual c(h_i) and compare its exact holes to the local G, preserving the collision guards. For eventual agreement there must be no constant low exception, and the sorted opposite-type offsets must equal the sorted offsets i−c∞_(i) (these already increase strictly in i). This condition suffices after the displayed cut thresholds and the template's stable guard hold. If a constant is present, beyond the point where every path hole exceeds every such constant equality fails. If all are affine but their offsets disagree, equality fails as soon as the eventual formulas hold. The remaining smaller magnitudes are exact finite exceptions governed by the same minimum formula. The result concerns the independent zigzag family; the forced comparison in §1 is a separate possible exclusion of all labelings for an individual prescribed path.

For the symbolic A template S={3}, h=3 and c∞=5, so G_zigzag={q−4} at all q≥6. It equals the template G={2} at q=6 only, in agreement with the stronger forced-path proof. The retained A-6 and A-12 receipts have these same normalized palettes, and the constructed path holes are respectively {2} and {8}. For the retained reflected C-6 local profile S={2,4}, max suffix label 8 and requested G={2,5}, h₁=2,h₂=3, c=3,5, τ=4,2. Sorting yields G_zigzag={2,5}. This verifies the registered constructive supplier for that compact receipt without extrapolating the C-6 mixed profile to other magnitudes. [Retained source](../D387_STRUCTURAL_EXCEPTION_BUDGETS/SELECTED_RECEIPTS.json)

[Named caterpillar and compact-core profiles](SUFFIX_PROFILES.md) · [Actual predecessor selection](SELECTOR.md)
