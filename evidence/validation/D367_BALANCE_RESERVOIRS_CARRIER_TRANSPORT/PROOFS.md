# D367 exact transport and near-balance proofs

Let $K=m(m+1)/2$, $e_j=M_j-1$, and $\lambda_k=\sum_{j<k}(k-j)e_j$. We use actual edge weights and actual leaf positions. For a fixed $m$, an edge's contribution to a change of $\lambda_k$ is the change of $(k-w)_+$. At balance the boundary values are zero and $P=\sum_k|\lambda_k|$ vanishes exactly for gracefulness by the D365 second-difference identity. [D365 proofs](../D365_DISCOVERY_DERIVED_TRIAD_REPAIR/PROOFS.md) [D366 proofs](../D366_BALANCED_ENTRY_COORDINATED_REPAIR/PROOFS.md)

## 1. Physical exchange and its signed tent

Take distinct actual host coordinates $p<q$ and distinct pendant labels $x<y$. The ordered assignment puts $x$ at $p$ and $y$ at $q$. The crossed assignment puts $y$ at $p$ and $x$ at $q$. Set $g(z)=|z-p|-|z-q|$. This function is constant off $[p,q]$ and has slope two inside. The crossed total minus the ordered total is

$$
g(y)-g(x)=2\bigl(\min(q,y)-\max(p,x)\bigr)_+.
$$

All four coordinates are distinct in a literal bijection. The exchange preserves the total exactly when both pendant labels lie on the same exterior side. Any positive overlap, including either partial overlap, labels internal to the host interval, or labels straddling both hosts, strictly raises the ordered total on crossing. Inversion negates this change. Numerical complementation reverses both orders, preserves the ordered/crossed relation and every literal absolute difference, and transports the same conclusions. A swap preserves both physical host quotas and the label inventory.

For $q<x<y$ write $a=x-q$, $d=q-p$, $t=y-x$. The ordered weights $(a+d,a+t)$ become $(a+d+t,a)$. The four ramp terms give

$$
T_k=(k-a)_+ +(k-a-d-t)_+ -(k-a-d)_+ -(k-a-t)_+
=\max(0,\min(d,t,k-a,a+d+t-k)).
$$

To see the formula, for $s=k-a$ split at $0,\min(d,t),\max(d,t),d+t$. The resulting values are zero, $s$, $\min(d,t)$, $d+t-s$, zero respectively. Its nonzero integer support is $a+1,\ldots,a+d+t-1$. This outward exchange adds $T$; its inward inverse subtracts $T$. Reflection supplies the corresponding formulas below both hosts.

## 2. Composition, separation and interference

For pairwise disjoint sets of moved leaves with unchanged hosts, the individual permutations commute and the changed actual edges are disjoint even when some hosts coincide. Compute each changed edge once. Hence signed ramps add, and the sum of total changes is exact. For the same-side exchanges in §1 the endpoints and every composition prefix remain balanced.

Write $v_i$ for an individual signed ramp. For any ordering, the exact potential change of its next component $i$ on a prefix $J$ is

$$
\sum_k \left(
 \left|\lambda_k+\sum_{j\in J}v_j(k)+v_i(k)\right|-
 \left|\lambda_k+\sum_{j\in J}v_j(k)\right|\right).
$$

This is the exact admissibility test for a chosen nonincreasing ordering. It applies to overlap and includes numerical cancellation. When the nonzero numerical supports are disjoint, each component's potential change is independent of order and the changes add. All components can be taken without increase exactly when each has nonpositive change. For an arbitrary batch, join two exchanges when their nonzero supports intersect. The resulting connected components act independently on $\lambda$ and their potential changes add. Strict batch descent therefore ensures at least one strict component packet, with no bound on packet size from this decomposition.

Even with overlap, if all nonzero increments at each $k$ have the same sign, convexity of $|\cdot|$ implies each marginal along this sign is nondecreasing. Consequently the batch change is at least the sum of the individual initial changes, so a descending batch has a descending initial exchange under that sign condition. It need not yield a nonincreasing order of the entire batch. If the increments at every $k$ all point toward zero and their full sum never overshoots, every prefix is nonincreasing and each nonzero step strictly descends in every order.

The following symbolic construction shows why signed overlap cannot be omitted. Use literal vertices $0,\ldots,9$ at those coordinates and edges

$$
(0,9),(9,1),(0,2),(0,6),(1,5),(1,3),(0,4),(9,7),(0,8).
$$

The core is $0,9,1$, a path. The actual weights in listed order are $9,8,2,6,4,2,4,2,8$, totaling 45. The nonzero $\lambda$ entries are $\lambda_2=-1$, $\lambda_5=\lambda_6=\lambda_7=1$, giving $P=4$. At hosts 0 and 1 swap the actual leaves labeled 2 and 5. This is outward with increment $+1$ at 2,3,4. The disjoint swap of 3 and 6 is inward with increment $-1$ at 3,4,5. Each alone has $P=5$, and together they give $P=2$. Both are physical, commute and preserve total throughout. Neither ordering of this particular packet is nonincreasing in $P$. For any $m>9$ append leaves at 0 with their own labels $10,\ldots,m$, adding each new weight once and preserving the example. The original caterpillars have independent ordinary supply. This obstruction concerns component ordering and leaves other moves and initialization rules open.

## 3. Universal parity-correct near-balance

Take a nontrivial tree and either D366 separated orientation. The independent degree-sorted extrema enclose $K$ by their common uniform mean. Sort along a within-bank adjacent-rank path from minimum to maximum; each step raises the total by at most $\Delta$, the maximum degree spread inside either bank. There is an exact hit or the first strict crossing has a nearest endpoint within $\lfloor\Delta/2\rfloor$. Constant separated totals are already $K$. For any labeling, $S\equiv\sum_v\deg(v)f(v)\pmod 2$ because minus and plus agree modulo two.

If a bank has mixed parity of degrees, it has an adjacent rank pair of opposite degree parity at any separated placement. Its within-bank swap changes $S$ by the difference of those degrees up to sign. Correcting parity if necessary costs at most $\Delta$. This gives error at most $\lfloor\Delta/2\rfloor+\Delta$, while retaining the separated scaffold. If both banks are homogeneous and their common separated parity is correct, keep the nearest crossing endpoint. If all degrees are odd then that parity is automatically correct, because $\sum f(v)=K$. Both banks cannot be even in a nontrivial tree, since there is a leaf.

In the remaining homogeneous case the banks have opposite parity and their separated parity is wrong. Take the upper endpoint of the first crossing. Its overshoot is an integer $1\le\delta\le\Delta-1$. Swap the actual owners of adjacent boundary ranks $a-1,a$ at the two banks of sizes $a,b$. At the separated assignment the signed coefficients of the two owners $u,v$ are $-\deg(u),+\deg(v)$. The adjacent swap formula therefore gives

$$
\Delta S=-\deg(u)-\deg(v)+2\mathbf1[uv\in E].
$$

This is odd and negative, of magnitude $M\in[1,2d_{\max}-1]$. Thus parity becomes correct and $|\delta-M|\le2d_{\max}-2$, since $\Delta\le d_{\max}-1$. The earlier cases also meet that bound using the same inequality on $\Delta$. The singleton is exactly balanced by label zero and the edge by labels 0 and 1. In particular the proposed $\lfloor\Delta/2\rfloor+2d_{\max}-1$ bound holds, with the sharper uniform nontrivial bound $2d_{\max}-2$. This independent supply does not require gracefulness, and the parity correction across banks may abandon separation. [D366 degree and adjacent-rank identities](../D366_BALANCED_ENTRY_COORDINATED_REPAIR/PROOFS.md)
