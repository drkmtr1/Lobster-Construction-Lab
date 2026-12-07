# D397 sparse-defect rank reconstruction

## Exact cumulative conservation

Let T be a named tree, and let Q be its retained connected induced tree after a legal D355 deletion of k names, with k equal to one or two. Write b for the number of edges of Q. An independent bijection f on the names of Q uses [0,b], with arbitrary old difference multiplicities a_d. The actual k removed edges are all edges incident with deleted names, including the inner edge of a terminal arm. [D355 exact named menu and embedding](../D355_ADAPTIVE_RANK_GAP_INDUCTION/PROOFS.md)

Ordered cuts 0 ≤ c₁ ≤ ⋯ ≤ c_k ≤ b+1 give distinct holes c_i+i−1. Stretch each retained rank y to F(y)=y+Σ_i 1[y≥c_i]. The number of holes below F(y) gives the same shift, so F and any bijection of actual removed names to the holes use [0,b+k] exactly. End cuts affect no old weight. Equal cuts act twice when an edge crosses their common threshold. On each retained edge with ordered ranks x<y and difference d, the new difference is d+j with j=#{i:x<c_i≤y}. For each d record N_(d,j), including all actual edges even when they share d. Use zero multiplicities out of range.

Set A(t)=Σ_(d≤t) a_d and P(t)=A(t)−t. Let H(t) count actual restored weights at most t, with multiplicities. Nonnegative shifts imply that the old-edge count below or at t falls by precisely
```
L(t)=Σ_(d≤t<d+j) N_(d,j).
```
Thus the complete new count below or at t is A(t)−L(t)+H(t). It equals t for every 1≤t≤b+k iff the target has exactly one of each positive weight. All edges have positive weight within [1,b+k] by the named bijection. Differencing successive cumulative equalities proves sufficiency. The equations are therefore

- k=1: N_(t,1)=P(t)+H(t).
- k=2: N_(t,1)+N_(t,2)+N_(t−1,2)=P(t)+H(t).

For k=2 and j=2 a retained edge of weight d contributes one unit of loss to each of the two thresholds d and d+1. The restored arm's two weights both enter H. The proof includes b=0 and boundary t=b+k. This is a conditional consumer of exact retained labels, physical cuts and actual restored incidences. When f is graceful, P(t)=0 through b. The equalities then recover the D355 crossing-word tests.

## One-gap admissible weight and exact physical test

With one restored leaf and its edge weight w, H(t)=1[w≤t]. Numerically admissible w are exactly those satisfying 0≤P(t)+1[w≤t]≤a_t at every 1≤t≤b+1. If P(t)<−1 or P(t)>a_t anywhere, the interval is empty. Otherwise each t with P(t)=−1 forces w≤t, each t with P(t)=a_t forces w>t, and all other indices permit either choice. The interval is
```
[ max({1} ∪ {t+1 : P(t)=a_t}), min({b+1} ∪ {t : P(t)=−1}) ].
```
Empty overlap is another exact profile obstruction. The interval describes possible restored weights before incidences. If r is the actual parent and f(r)=p, the only cuts for a given w are c=p+w or c=p+1−w, when in [0,b+1]. These formulas are the two sides of the cut after stretching r. At either cut, count the actual rank intervals [x+1,y] containing c, separately at every old d, and compare to the required profile. This intersection is an exact selector for the supplied one-leaf operand. The two alternatives also include either extreme insertion. A graceful source reduces to the usual D389 clean-cut parent pin.

There are additional geometry-independent restrictions for any k. Since 0≤H(t)≤k, 0≤L(t)≤Σ_(j=0)^(k−1)a_(t−j), and each group of old equal d ends in [d,d+k], necessarily
```
−k ≤ P(t) ≤ Σ_(j=0)^(k−1) a_(t−j),     a_d ≤ k+1.
```
More generally for 1≤s≤t≤b, all old edges with d in [s,t] must land in [s,t+k]. Once restored edges are fixed the available capacity there is t−s+k+1−(H(t+k)−H(s−1)). This interval screen is stronger than the single-weight screen in some profiles. Length, prefix and interval screens alone do not ensure physically compatible cuts. As another necessary check, if E=Σ_d d(a_d−1) over [1,b], the sum of actual old-edge shifts plus actual restored weights must equal kb+k(k+1)/2−E. This follows by comparing the old total to the target sum.

## Fixed path check

Let Q be the physical path a–b–c–d with ranks (0,3,2,1). Its weights in that order are (3,1,1), hence (a₁,a₂,a₃)=(2,0,1). Attach new leaf z at a and choose cut 3. The target path z–a–b–c–d receives (3,0,4,2,1), with differences (3,4,2,1). At t=1,2,3,4 the prefix P is (1,0,0,−1), H is (0,0,1,1), and actual N_(t,1) is (1,0,1,0). Both spectra and the physical incidences agree. Since P(2)=a₂=0, the missing weight 2 forces w>2. The exhibited weight 3 is allowed. This shows a genuinely defective independent operand can repair on insertion, with no graceful smaller-stage premise. The fixed operand is a control for the reconstruction criterion, not an assertion that D384 generates this word on the path.

## Structural implications of D384 atoms

D384 writes a_d−1 as a sum of signed local atoms (for 1≤d≤b). Each atom +e_a−e_z contributes 1[a≤t]−1[z≤t] to P(t) on [1,b]. Thus it creates a signed interval between its two endpoints. These intervals superpose, while the final count L(t) is nonnegative and supported by actual edges within k numerical steps of t. Orientation controls continuation sizes, sign placement and rank intervals. Branch order in a multi-branch section moves its negative hole atoms. The two choices can change prefix demand and actual crossing capacity independently. [D384 seed and sharp examples](../D384_SPARSE_DEFECT_COORDINATED_RELABELING/SEED.md)

For a single net atom +e_a−e_z with a<z, a_z=0 and P(z)=0 force w>z for one gap. Before z the excess forces at least one of the two old a-edges across the cut and all edges at weights a+1,…,z−1 across it. For a>z, P(z)=−1 forces w≤z; all old weights strictly between z and a stay uncrossed and exactly one of the two old a-edges crosses. These statements constrain cut selection through actual rank intervals and the host formula. They still leave other thresholds and actual incidence compatibility to check.

D384’s sharp seed family has one unary branch per relevant internal section and each atom adds at weight 2 while its distinct deficit is at p_i+1≥3. For that orientation with s such sections, a₂=1+s. With at most two holes, s>2 rules out any restoration of that exact operand, independent of host and cut. This consequence uses a supplied source orientation. It does not forbid another orientation, spine, smaller operand or direct construction. For a branch-free feasible core spine D384 already supplies a graceful operand and the test returns to D355. A universally independent selector must avoid the high-multiplicity and prefix obstructions and meet the physical rank intervals, or introduce another ordinary construction. D384's bound on the number of missing weights alone does not achieve this.

The weight-displacement comparison differs from the D378 simultaneous balanced coefficient context and D383 activation of physical edges at fixed labels. D389–D396 impose graceful or otherwise specified marked precursor interfaces. D397 can produce an ordinary original from a defective Q, so such a success bypasses that induction step without proving a graceful predecessor exists. [D378](../D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/PROOFS.md) · [D383](../D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/PROOFS.md) · [D396](../D396_GUARDED_RECEIPT_CYCLES/PROOFS.md)

## Sharp relaxation without shared-cut compatibility

Given the actual distinct proposed restored weight set, list the remaining desired weights in increasing order as μ_i, and the old weights in nondecreasing order as λ_i. Arbitrary independent shifts in [0,k] fit those retained weights exactly iff λ_i≤μ_i≤λ_i+k for all i. Necessity follows by prefix comparison, since at least the A(t−k) old weights at most t−k must remain at most t, and at most A(t) can. Sufficiency follows by assigning ranks in those two sorted inventories in the same order. Equivalently require A(t−k)≤t−H(t)≤A(t) at every threshold. This abstracts away actual edge intervals and common physical cuts. With coincident two cuts the only shifts are 0 and 2, so the same comparison can be applied independently to even and odd weights in half-unit coordinates. In particular an old triple repetition is then impossible.

For one actual parent at rank p and any t, the restored weight is at most t exactly on the legal cuts in [p+1−t,p+t]. The one-cut equations thus intersect the level sets of signed incidence interval sums, with one negative host interval at each weight threshold. A sweep updates only the old edges incident to the rank just crossed and the at-most-one changed restored threshold. For fixed first cut, the second-cut sweep changes old weights on the same incidences by one and each restored weight by at most two. Tracking the number of failed equations costs O(b+1) for one cut and O((b+1)²) for two cuts including both name assignments. This complexity is for a fixed supplied source and excludes materializing full label maps for each positive. The registered implementation uses a simpler bounded direct test per charged proposal.

## Independent single-branch insertion

Suppose the directed D384 construction of actual Q has a prefix with no off-spine branches up to a host u, where u has exactly one branch with t actual pendants and a continuing child with p proper descendants. Suppose the continued D384 suffix is exact, and t≥p≥1. Add an actual direct leaf at u. If u has rank h and its reservoir sign is positive, use cut h+p+1. If its sign is negative, use cut h−p, the numerical complement of the positive condition. Both placements put the new actual leaf at distance p+1 from u after stretching.

In the positive relative coordinates at u, the continuation pivot is t+1 and its reservoir is [t+2,t+p+1]. The entire continuation stays above the cut so its weight inventory [1,p] is unchanged. Branch pendants use [1,t], with branch pivot t+p+2. Pendants at relative positions at most p cross. They occupy old weights [t+2,t+p+1]. The other branch pendant weights [p+2,t+1] do not cross, that range being empty at t=p. The continuing edge t+1 crosses, as do the branch pivot edge and all current directs. Every earlier branch-free pivot or direct edge spans the active reservoir containing the cut and has weight larger than the active reservoir length, which is at least t+p+2. Thus every weight above t+1 crosses and the only crossing at an old repeated weight t+1 is the continuing edge. At t>p the old defect is +e_(t+1)−e_(p+1); the stretched retained inventory is [1,p] ∪ [p+2,b+1]. At t=p the source is graceful and the same stretched retained inventory follows. The new actual direct edge spends p+1 in both cases. Numerical complementation of the argument preserves every weight and reverses the cut for the negative reservoir.

On a claw core with a spare actual direct leaf at its center, delete that leaf and put a maximum-quota core leaf off the chosen construction spine and a minimum-quota core leaf at its continuation endpoint. The third core leaf is the prefix endpoint. This is an independently selectable named construction on that structural domain. It need not select the fixed lexical spine used in the comparison. No ordinary novelty or residual-membership claim follows.

A second restriction comes from the first nonzero branched D384 section. Let s≥2, first branch quota t₁ and r=min(t₁,s−1). The upper r old weights in its positive tail are doubled. The largest negative hole is the tail endpoint minus t₁, and later changes have weights below the tail. In particular those r weights carry 2r receipts and can occupy at most r+k consecutive slots after stretching. Thus r>k excludes this operand for all cuts by the interval screen, even when each individual multiplicity meets the k+1 bound.
