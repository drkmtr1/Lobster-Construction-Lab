# D384 independent original-alphabet sparse-defect seed

## Full named construction

Write e_d for the unit vector at positive difference d, and write a multiset of weights as its incidence vector. For a fixed actual nonleaf caterpillar core C, choose an actual witnessing spine P and root it at one end. The rooted spine orientation and an order of the actual off-spine branches at each host suffice. Use actual host/leaf name order for every remaining selection. An actual off-spine core leaf has at least one actual pendant, since it is nonleaf in the original and has one core edge. At a continuing spine child its number p of proper original descendants is at least one. An entire singleton, edge or star is graceful by the immediate exact labeled construction, using 0 at the nonleaf star center where applicable.

Maintain at a spine host u with known coordinate h(u) and sign ε the labels h(u)+ε[1,L] for all its proper original descendants. The root has h=0, ε=+1 and L=m. Assign relative label i by h(u)+εi. As a numerical baseline pretend that all still inactive descendants attach at u, consuming exactly [1,L] as differences. This description is only a proof of the inventories; the output graph has precisely the original incidences.

Suppose s≥1 off-spine core children have t_j actual pendants and T=Σt_j. Write P_j for their prefix sums and X_j=[P_{j−1}+1,P_j]. With a continuing child w having p proper descendants and d actual directs at u, the required length is L=T+s+p+1+d. Put actual branch j at B_j=T+p+s+2−j and its own actual pendant labels in X_j. Give w the relative pivot c=T+1 and its subtree's proper descendants the labels Y=[T+2,T+p+1]. Directs use [T+p+s+2,L]. The full partition of labels is [1,T], {T+1}, [T+2,T+p+1], [T+p+2,T+p+s+1], and the trailing directs. No used label is consumed twice. At w the labels Y are precisely its relative fresh [1,p] on the same numerical side. All old branch and spine pivot incidences stay at u and give their pivot distances.

The actual branch pendant differences are the intervals
```
D_j = [B_j−P_j, B_j−P_(j−1)−1].
```
They decrease in j, because the top of D_{j+1} is B_j−P_j−2 while the bottom of D_j is B_j−P_j. The single hole between is H_j=B_j−P_j−1. Their union is [p+2,T+p+s] minus these s−1 holes, with multiplicity one. Compare old descendant weights [1,T] and Y with new branch weights and the new continuation baseline [1,p]. Pivot/direct contributions cancel in this comparison. The exact local defect is
```
Δ_u = e_(T+1) + Σ_(z=T+p+2)^(T+p+s) e_z − e_(p+1) − Σ_(j<s)e_(H_j).
```
The expression is a signed vector, so collisions between terms add algebraically. For s=1 it is e_(t₁+1)−e_(p+1), with no equality premise.

At an internal section with s=0, use the continuing pivot p+1 and its proper descendants at [1,p]. Viewed from w this same label interval has distances [1,p] on side −ε, so replacing the star weights changes nothing. Actual u directs get the remaining trailing labels.

At a terminal section with s≥1, L=T+s+d and B_j=T+s+1−j. Use the same X_j, all s pivots, and give the suffix [T+s+1,L] to u's directs. The branch pendant intervals have union [1,T+s−1] minus the holes B_j−P_j−1 for j<s. Subtract the old pendant resources [1,T] to obtain exactly
```
Δ_u = Σ_(z=T+1)^(T+s−1) e_z − Σ_(j<s)e_(B_j−P_j−1).
```
For s=0 all descendants are actual u pendants and receive [1,L] directly. All intervals with no positions are empty. The terminal formula by itself needs no spare direct.

Induction along P proves the final named bijection onto [0,m], because the exact assigned prefix names and the single next subtree partition the assigned reservoir at each step. Each core or pendant edge uses its actual endpoints. Recursive continuation replaces the baseline interval [1,p] at the actual child with the corresponding downstream edge spectrum. The spectrum of the final original is therefore 1_m+Σ_u Δ_u, where all (m) actual edge differences are positive and at most m. Repeated core differences are retained by this identity.

If e=ΣΔ_u, every e_d≥−1 and ∑e_d=0 because there are exactly m edges. The negative entries are exactly the missing differences, each of size −1. Thus δ(f)=½‖e‖₁. At an internal section its displayed vector has at most s positive atoms and as many negative atoms before algebraic cancellation. At a terminal section it has at most max(0,s−1) on each side. Hence
```
δ(f) ≤ Σ_internal s + max(0,s_terminal−1) ≤ b=|C∖P|.
```
Adjacent equal cases s=1,t₁=p contribute zero and may be omitted from that upper bound. This is unconditional independent initialization on every finite actual lobster, with no distinct-core requirement and with the entire original label alphabet.

The bound is sharp for this recipe at arbitrary b≥1. Use the actual spine p0,…,p_(b+1), with one off-spine core leaf of quota one at each internal spine host, at least one actual pendant at p0, and at least two at p_(b+1). Start from p0. The b branch sections all have t₁=1 and distinct decreasing continuation counts p_i≥2. Every local vector there is e2−e_(p_i+1); the smooth initial and terminal sections contribute zero. None of the b negative coordinates agrees with 2 or with another negative coordinate, so δ=b. This sharpness concerns the prescribed seed, regardless of the original's other labelings.

## Exact restriction of the literal seed

At an internal section with s≥2, the largest displayed positive coordinate T+p+s occurs exactly once and cannot coincide with a hole, p+1 or T+1. In fact H₁=T+p+s−t₁, and the other H_j decrease. This coordinate exceeds p. With s=1 and t₁≠p the coefficient −1 at p+1 is outside [1,p] and survives local combination. Descendant labels and their incident internal edge weights are contained in an interval of length p and the descendant baseline has the same bound; all later defect vectors vanish above p. A terminal section with s≥2 has positive coefficient at T+s−1, since its largest hole is H₁=T+s−1−t₁. Its s≤1 cases are exactly zero.

At the first nonzero section from the root there is no previous defect, so the indicated coordinate survives the remainder. Thus for a *fixed directed witnessing spine*, this scheme is graceful exactly when every internal section has either s=0 or s=1 with t₁=p, and the terminal has at most one branch. Negative directions, permutation of branch order and naming cannot change that exact zero predicate for that directed spine. This is a limitation of the scheme. It does not constrain the gracefulness of an original under different block changes.

One may minimize the universal upper bound b by choosing a longest actual witnessing spine. This does not assert that its measured defect is smallest among all possible seeds. Literal transport through a named reversal isomorphism preserves the arithmetic when the root, directed spine, branch order and physical pendant assignments are all transported. Numerical complementation preserves all weights. Running afresh from the *other* physical endpoint can instead change t versus p and the actual reservoir allocations, so equality of the two resulting spectra is not guaranteed.

The scheme can repeat actual core-edge weights. Take the literal spine p0–p1–p2–p3 with one off-spine core leaf v at p1, t≥1 actual pendants at v and p3, and at least one at p0; p1,p2 need no actual directs. From p0 the weight on p1p2 is (t+1) by c=T+1. At p2 with no off-spine branch the weight on p2p3 is also (t+1). These repeated actual core edges cannot be separated by any pendant-only relabeling with fixed core coordinates. The example uses full-original label range and no numerical traversal.
