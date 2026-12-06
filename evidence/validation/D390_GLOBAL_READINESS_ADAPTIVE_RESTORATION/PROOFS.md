# D390 exact readiness transport and simultaneous named restoration

Use the actual smaller tree Q with b edges and a graceful bijection f onto [0,b]. At the old rank cut c, define facing offset x=c−1−f on the lower bank and x=f−c on the upper. A clean cut has ℓ actual within-bank edges with weights [1,ℓ] and crossing weights [ℓ+1,b]. Its ready host has x=ℓ. Empty banks have no positions. Endpoints c=0 and c=b+1 and b=0 are allowed. [D389](../D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/PROOFS.md)

## 1. A structural pin requires unbounded low-edge budget

Consider the actual subdivided n-arm star Q with arms r–b_i–l_i and n≥2. In bank A put r. The arm types with crossing flags (1,1), (0,1), (1,0), (0,0) contribute respectively (1,1), (1,1), (0,2), (2,0) nonroot members to banks (A,B). With counts n_0,n_1,n_2,n_3, we get ℓ=n_1+n_2+2n_3, δ=n_2−n_3, s=n+1−δ, t=n+δ and |δ|≤ℓ. The bank offset sums are S_A=s(s−1)/2 and S_B=t(t−1)/2.

Every nonroot vertex in A has crossing degree at most one. The actual r has crossing degree n_0+n_2≤n, and B vertices have crossing degree at most two. With x(r)=ℓ, the required crossing-degree moment is bounded above by S_A+2S_B+(n−1)ℓ. Substitution gives
```text
S_A+2S_B = (3n²−n + (2n−3)δ + 3δ²)/2
required moment = (2n−ℓ)(2n+ℓ−1)/2
                = (4n²−2n+ℓ−ℓ²)/2.
```
Since 2n−3≥0, use δ≤ℓ and δ²≤ℓ². Subtract and rearrange to get n(n−1)≤(4n−6)ℓ+4ℓ². Relax the linear coefficient to 4n and solve the increasing quadratic for ℓ≥0 to obtain ℓ≥(sqrt(2n²−n)−n)/2. This grows without bound. Each necessary screen concerns prescribed-center single-leaf readiness and permits empty banks.

The bound can be sharpened for known arm types. In A, r has coefficient n_0+n_2, exactly n_0+n_1 other coefficients are one and the rest zero. In B, n_0 coefficients are two, n_1+n_2 are one and n_2 are zero. When ℓ is valid in A, pin it at r and order the remaining offsets against these exact coefficient multisets. Equal orders give the maximum, reversed orders the minimum, by adjacent swaps. Values of the required moment outside the interval exclude that coloring. Individual exact weights remain required.

For this family the exact degree maximum also gives the stronger necessary bound
```text
n(n−1) ≤ (4n−3)ℓ − ℓ².
```
The pinned maximum is S_A+2S_B+(n−1−n_1−n_3)ℓ−D_A−D_B. The 2n_3 zero-degree positions in A take the smallest offsets below the pin, giving D_A=n_3(2n_3−1). In B put the n_2 zeros and then the n_1+n_2 ones at the smallest offsets. Their total deficit relative to degree two gives 2D_B=5n_2²+4n_1n_2+n_1²−3n_2−n_1. For ℓ≤n/2 the candidate n_2=ℓ, n_1=n_3=0 has a valid pin. Write a=n_1 and z=n_3. Subtract the doubled maximum for any pinned arm counts from the doubled maximum at this candidate. Substituting n_2=ℓ−a−2z gives
```text
a(2n−1+2ℓ−a−6z) + z(6n−5−3z) ≥ 0.
```
Here a+2z≤ℓ≤n/2, so both factors in parentheses are nonnegative. The candidate's doubled maximum is 3n²−n+(4n−2)ℓ−2ℓ². Compare it with the required moment. For ℓ≥n/2, the claimed inequality itself holds on [n/2,2n] by the concavity of (4n−3)ℓ−ℓ² and its values at both endpoints. The maximum argument is exact at the degree-moment level in the low regime. It supplies no matching of individual spectral receipts.

Ordinary gracefulness is independently supplied. Assign r=0 and split [1,2n] into pairs {i,2n+1−i} for i=1,…,n. Label the corresponding actual b_i with the even member and actual l_i with the odd member. Center edges consume all even weights and arm edges consume the odd weights 2n+1−2i. At c=2n+1 the entire tree lies in A, so ℓ=2n and x(r)=2n. Thus center readiness exists at a large budget. Neither the bound nor this supply classifies original R₀ or all possible deletion choices.

### Structural moment screen for arbitrary rooted sources

Color a rooted named tree by the ordinary bipartition with r in A. For any actual F chosen as low edges, the forced D389 bank of v is obtained by toggling that original color once per actual edge of F on the r–v path. Equivalently, flip each true descendant component behind a low edge, processing ancestors first. If Δ_e is the original bipartition imbalance of that component, earlier flips act uniformly throughout it. Its contribution to the change in A's size has magnitude |Δ_e|. Thus |s_F−s_0|≤Σ_(e∈F)|Δ_e|, bounded in turn by the sum of the ℓ largest available component imbalances. Nested flips affect signs and need not attain the bound. This gives a topology-derived bank-capacity screen, using descendant parity balance as well as component size. For a specified F, use the exact new banks and degrees deg_Q(v)−deg_F(v), pin x(r)=ℓ and apply D389's rearrangement upper and lower screens. This is necessary for the actual crossed moment (b−ℓ)(b+ℓ−1)/2. It does not independently allocate differences. [D389 bank and degree moments](../D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/PROOFS.md#2-structural-and-weighted-capacity-screens)

## 2. Named readiness renewal, transfer and inverse

At a ready host r adjoin d≥1 actual pendant names. Choose nonnegative a and h with a+h=d. In r's old bank shift all actual old offsets by a, and in the opposite shift by h. Assign the a and h new leaf names bijectively to their respective prefix intervals [0,a−1] and [0,h−1]. Both bank offset inventories are full. Using the new lower-bank size as cut recovers consecutive original ranks, with every actual old incidence preserved.

Old same-bank differences remain [1,ℓ] and old crossing weights become [ℓ+d+1,b+d]. The host has offset ℓ+a. New same-bank differences are ℓ+a−z, so they fill [ℓ+1,ℓ+a]. Opposite-bank weights are ℓ+a+1+z, so they fill [ℓ+a+1,ℓ+d]. Empty intervals are allowed. The new cut is clean at ℓ′=ℓ+a and r remains ready.

An old opposite-bank v at x becomes ready iff x+h=ℓ+a, or h−a=ℓ−x. For prescribed d, the only possible h and a are (d+ℓ−x)/2 and (d−ℓ+x)/2. Both exist exactly for d≥|ℓ−x| and d≡ℓ−x mod 2. The old bank of r preserves whether each old vertex was ready. Any new opposite-bank actual leaf can be chosen to occupy offset ℓ+a when h≥ℓ+a+1. No new same-bank leaf can be ready immediately, since its maximum offset is a−1. The formulas use actual assigned names even when a bank begins empty. In that case there is no old opposite v, but the new-leaf rule still applies.

For the literal inverse, start with a clean cut of low count ℓ and an actual leaf z at facing zero in either bank. Delete z and shrink its bank by one, subtracting one from every retained offset there. Keep both banks and incidences on the remaining tree. Every retained crossing weight decreases by one. The necessary and sufficient weight guards are:
- If z and its parent share a bank, the deleted edge must pay ℓ. Then ℓ≥1, remaining low weights are [1,ℓ−1], and shifted crossing weights [ℓ,b−1]. The parent previously had offset ℓ and now has ℓ−1.
- If their banks differ, the edge must pay ℓ+1. Remaining low weights are [1,ℓ], and shifted crossing weights [ℓ+1,b−1]. The parent's offset was and remains ℓ.

These guards are necessary because the inherited within-bank count determines the new required low spectrum in the first case, and the inherited crossing spectrum must be a consecutive suffix in the second. Alternatively, deleting a wrong low or high receipt forces a conflict at the low/high boundary. An empty remaining bank, a singleton and an initially empty low set obey the same intervals. Facing zero alone is insufficient. The D389 A leaf l:p2:0 is facing zero on its bank and its parent edge has weight 3, although the least high weight is 2. When several actual leaves are introduced by the prefix construction, deleting the current facing-zero added leaf in either nonempty added prefix satisfies the corresponding guard. This gives a literal reverse of every such sequence. Other labeling histories remain possible.

## 3. Coincident rank gaps and residue chains

Let g≥1 and stretch old ranks at c by g, creating the exact absent labels c,c+1,…,c+g−1. An old weight d becomes d+gε_d, with ε_d=1 for actual crossings and 0 otherwise. Residues modulo g are invariant. For each i=1,…,g, use the chain i+g j where old chain indices are j=0,…,N_i−1 (possibly empty). Its enlarged universe has indices 0,…,N_i. Two retained positions in that chain collide exactly when consecutive old indices have flags 1,0. Hence distinctness is equivalent to nondecreasing flags within each chain, and if the chain has t_i zeros its sole missing weight is i+g t_i. The total old spectrum and missing chain receipts partition [1,b+g]. The result is symbolic for arbitrary g. The reconstruction obligation in this packet stays at g≤2.

For g=2 the chains are odd and even, with absent weights g_1=1+2t_1 and g_2=2+2t_2. For actual new label c+j, j=0 or 1, a lower parent with offset x gives weight x+1+j. An upper parent with offset x gives x+2−j. Thus the numerically nearer gap slot gives x+1 in either bank and the farther gives x+2. At an endpoint cut only the occupied bank can contain an old host.

For a two-leaf log (both deleted actual leaves with retained parents), require the two chain criteria and assign the two actual slots in one of the two orders. The two computed parent weights must be {g_1,g_2}. This is exact for two distinct hosts or two actual siblings at one host. For a terminal arm r–z_1–z_2 with actual parent r retained, the inner edge pays 1, so t_1 must be zero. Then the outer must pay g_2. It does so exactly when x(r)=g_2−1 with z_1 in the nearer slot, or x(r)=g_2−2 with z_1 in the farther slot. The distal actual leaf takes the other slot. The renamed inventories and original incidences follow directly from the stretch. There is no constraint on a nonexistent bank's old vertices.

For a globally clean source the absent weights are {ℓ+1,ℓ+2}. Two parents in one bank must present offsets (near,far) equal to (ℓ,ℓ) or (ℓ+1,ℓ−1), using only nonnegative valid offsets. The first case uses a common host because offsets are distinct within a bank. The second supplies two distinct actual hosts, neither individually ready at c. Opposite-bank parents necessarily both use their near slot or both use their far slot. In the near case their offsets are {ℓ,ℓ+1}; in the far case {ℓ−1,ℓ}. In either case negative or unavailable offsets exclude that assignment. A globally clean source permits coincident-gap terminal-arm restoration iff ℓ=0 and x is zero or one, since any positive ℓ includes old weight 1 on a noncrossing edge. For an independently supplied alpha source, x=0 uses the far child slot and x=1 the near. This concerns the actual marked host.

Complementation of old ranks gives f^c=b−f, cut c^c=b+1−c, swaps banks preserving every offset, and replaces gap index j by g−1−j. The enlarged complement is b+g minus each constructed rank. Every retained crossing flag and actual incidence is preserved, with near and far equivariant. Endpoint cuts swap. [D355 distinct-cut and simultaneous reconstruction](../D355_ADAPTIVE_RANK_GAP_INDUCTION/PROOFS.md)
