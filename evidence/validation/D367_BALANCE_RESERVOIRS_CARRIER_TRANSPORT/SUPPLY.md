# D367 independent balance reservoirs

## 1. Exact reservoir with fixed outside assignment

Let $I=[r,r+N-1]$ be unused labels strictly between fixed actual host coordinates $p<q$. At $p$ reserve $c$ actual pendant positions and at $q$ reserve $v=N-c$. For $X\subseteq I$ of size $c$, the total of the reattached edges is

$$
W(X)=2\sum X-\sum I-cp+vq.
$$

The minimum uses the $c$ smallest labels and the maximum the $c$ largest. For $c>0$, any excess $h\in[0,cv]$ over the minimum subset sum is $ct+s$, $0\le s<c$. Add $t$ to the first $c-s$ smallest coordinates and $t+1$ to the last $s$. They remain distinct in $I$, including $t=v,s=0$. If $c=0$ there is only the empty subset. When $v=0$ all labels are used on the lower side. The attainable totals form one step-two progression of width $2cv$ and midpoint radius $cv$. Assign its chosen labels to the actual named leaves in any fixed deterministic order.

The same proof distributes $c$ and $v$ slots among any number of fixed hosts on their respective sides. Replace $cp$ and $vq$ by the corresponding host-quota dot products. A progression of spacing $s>0$ instead gives step $2s$ and radius $scv$. For arbitrary holey reserved labels a single parity class need not be filled. Actual disjoint reserves with disjoint labels and common step two combine by sum of intervals on that lattice, adding radii. Distinct spacings give the exact Minkowski sum and may leave holes. Overlapping label sets or actual pendant slots require a joint assignment with unit capacity for each resource. Individual radius calculations do not sum across duplicated resources. Feasible slot ownership alone leaves the weight and parity requirements to be checked.

## 2. Independent rank splice with two large actual reserves

Let a nontrivial retained tree $T_0$ have $m_0$ edges. Recover the actual target by attaching $c$ and $v$ specified removed leaves to two distinct retained hosts. Assume $c,v$ are even and $\min(c,v)\ge2m_0$. This covers any actual tree meeting those reserve hypotheses, with no assumption on the rest of its topology. Obtain the parity-correct near-balance labeling $f_0$ of §3 of the proofs independently. Denote the smaller and larger of the two host coordinates by $p,b$, and let $c,v$ follow this order. Choose any cut $p<r\le b$, and insert $N=c+v$ labels from $r$ through $r+N-1$ while increasing each old coordinate at least $r$ by $N$. The reserved labels are now strictly between the hosts.

Let $C$ count actual retained edges crossing the cut, so $1\le C\le m_0$. Write $K_0=m_0(m_0+1)/2$. The new outside weight is $S_0+NC$. The mean reservoir contribution is $(c-v)(r+(N-1)/2)-cp+v(b+N)$. Subtract the new target weight $K_0+Nm_0+N(N+1)/2$ to obtain the center defect

$$
\delta=S_0-K_0+N(C-m_0)+c(r-p-1)+v(b-r).
$$

For any such fixed scaffold, exact balance is attainable if and only if $|\delta|\le cv$ and $\delta\equiv cv\pmod 2$. This criterion is literal by §1. The last two terms are nonnegative and bounded by $N(m_0-1)$. The crossing term is nonpositive and bounded in absolute value by $N(m_0-1)$. Also $cv\ge Nm_0$ by $1/c+1/v\le 1/m_0$. The margin $N\ge4m_0$ covers the independently bounded $S_0-K_0$. With even $c,v$ the center defect and radius are even. Apply §1 and restore the named leaves. This is an original-alphabet independent exact-total supplier. The constructed spectrum may have repeated and absent weights. [Near-balance proof](PROOFS.md#3-universal-parity-correct-near-balance)

If both counts are odd and still at least $2m_0$, exact parity in the same construction becomes $S_0-K_0+p+b\equiv0\pmod 2$. Mark the degree parity of each of the two hosts by toggling it. If the marked bits are mixed, use an adjacent-rank swap of different marked bits to correct that congruence as needed. Starting nearest to the degree crossing, the extra absolute error is at most $2d_{\max}$ by the adjacent-swap identity. This still fits the margin $N$. If all marked bits are odd the congruence is automatic, and if all are even it holds exactly when $K_0$ is even. The all-even marked case with odd $K_0$ precludes this odd-odd splice for every retained labeling and cut. It gives a parity restriction on the architecture. With opposite reserve parity, the fixed-scaffold criterion still applies. Moving the cut past one old vertex without passing either host toggles the center parity exactly when that vertex has even retained degree, since the crossing count changes by its degree modulo two and $c-v$ is odd.

## 3. Distributed reserves with heterogeneous actual ownership

Remove actual leaves in arbitrary multiplicities $r_u$ at vertices of a retained tree $T_0$ with at least one edge. Give its bipartition sides $A,B$ sizes $a,b$. Require positive even reserve totals $c=\sum_A r_u$, $v=\sum_B r_u$. Choose a separated retained labeling with $A$ low, and insert the entire consecutive reserve at rank $a$. All retained edges cross, and the center defect becomes

$$
\delta=\sum_{u\in B}\widetilde d(u) f_0(u)-\sum_{u\in A}\widetilde d(u) f_0(u)-K_0+c(a-1)-va,\qquad
\widetilde d(u)=\deg_{T_0}(u)+r_u.
$$

Indeed the midpoint calculation subtracts the same triangular enlargement as in §2. Each low slot adds $a-f_0(u)-1$ and each high slot adds $f_0(u)-a$ to $S_0-K_0$. Independent uniform permutations of the two banks give mean $\mu=[c(a-1)+v(b-1)]/2\ge0$. Let $\widetilde\Delta$ be the largest adjusted-degree spread in a bank. Independently select the adjusted-degree minimum if it is positive. Then $\delta\le\mu$. Otherwise sort from that minimum towards the maximum, which is at least zero, and take the nearer crossing endpoint with error at most $\lfloor\widetilde\Delta/2\rfloor$. This includes exact and constant cases.

If at least one bank has mixed adjusted-degree parity, an adjacent-rank swap inside that bank corrects the defect's parity at additional absolute cost at most $\widetilde\Delta$. If both banks are homogeneous, the parity is fixed by their numerical banks and the constant in the displayed formula. Require that this parity be even. In particular, if each bank contains an untouched retained leaf, homogeneity implies both adjusted bits are odd and the parity is even, using even $c,v$. Therefore a sufficient independent distributed hypothesis is this parity availability and

$$
cv\ge \max\!\left(\mu,\lfloor\widetilde\Delta/2\rfloor\right)+\widetilde\Delta.
$$

Now the center defect meets the exact §1 criterion and the named reservoir solves the total. This uses no per-host quota lower bound and allows zero reserves at other hosts. Its scope still requires adequate reserves on both banks of the same retained scaffold. [Sorting and balance proofs](PROOFS.md#3-universal-parity-correct-near-balance)

## 4. Remaining selection and renewal

The splice and distributed theorems jointly construct their own outside labels and exact physical reservoir, so their capacities are available in the claimed placements. Sparse quotas can lack a large consecutive reserve even on ordinary covered structures such as paths. Empty sections, absent direct leaves and unmatched demands are permitted in the retained tree under these theorems, but do not supply the hypotheses on removed slots. No theorem here gives adequate reserves throughout the fixed ordinary residual or classifies it. A scaffold with smaller or several reserves would need its own exact simultaneous midpoint, parity and shared-capacity selection lemma.

Balance controls the first moment only. Neither construction guarantees a physical carrier with the ramp and sign needed by the current discrepancy, or preserves the availability of one after a correction. Bridge clearance and near-zero discrepancy do not establish renewal. The exact independent entry, physical correction and closed terminating continuation remain an AND obligation for an ordinary bypass. Direct odd-core supply remains open on A4. [Composition and interference](PROOFS.md#2-composition-separation-and-interference) [Retained scope](SYNTHESIS.md) [A4 anchor](../D358_ALGEBRAIC_CERTIFICATE_SELECTION/DECISION.md)
