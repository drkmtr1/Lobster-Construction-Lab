# An all-menu L2 obstruction at diameter at least ten

**Theorem.** If an actual lobster has diameter at least ten edges, no ordered witnessing path, derived-sweep direction, numerical polarity or permitted within-block ordering yields an L2 lift. In particular every actual path of at least ten edges is an independently graceful original that defeats the complete L2 menu. This result does not classify L1 or unrestricted ordinary feasibility.

## Original projection and source leaves

Fix any actual ordered witnessing path s₀,…,sₖ, rooted at s₀. Let π(v) be the index of the unique path attachment reached from v, with π(sᵢ)=i. Let δ(v) be the actual distance from v to the path. Then 0≤δ(v)≤2. For distinct projections i<j, the actual path distance between the two names is δ(u)+j−i+δ(v). Equal projections give distance at most four. Every actual edge has projection-index difference at most one.

The parent-square source has derived path q,q−2,…,1,0,2,…,p where q is the largest odd index ≤k and p the largest even index ≤k. For a positive source host i, each source leaf there is either an actual terminal at an original center attached at sᵢ, or an actual center/direct at sᵢ₊₁. Thus it has original depth parity i and projection i or i+1. At source root s₀, odd source leaves are actual immediate off-path neighbors of s₀ and project to 0. Even source leaves there are actual terminals from s₀ or actual immediate neighbors of s₁ and project to 0 or 1. These are the complete source leaf types, including empty blocks and arbitrary quotas. [Named structural proof](PROOFS.md)

The source label sweep uses a free interval, assigns an entering spine name at one end and assigns its pendants and the next spine name at the other end. Use source low-first polarity for the argument. Complementing the entire numeric alphabet exchanges minima and maxima in each lane and preserves their attainable vertex sets.

## The two sweep entrances

**Enter at odd q.** The name s_q receives 0 and is an odd extremum. If its source leaf block is nonempty, its first member takes the opposite extreme m and is odd, with projection q or q+1. In the empty case s₍q−2₎ receives m. Hence both odd extrema have projection at least q−2, strengthened to at least q when that first source block is nonempty.

Before reaching s₀ this sweep visits only odd names. Thus s₀ is the first even name and lies at one end of the interval containing all following even names. Its first even source leaf, if present, takes an even extreme on the other side. Odd leaves at s₀ may use slots from that side ahead of it and do not change the first even name there. If there is no even source leaf there, s₂ takes the other even extreme. Both even extremes have projection at most 2.

**Enter at even p.** The first name s_p receives 0 and the other even extreme occurs in its source leaf block, if present, or at s₍p−2₎. Both even extrema have projection at least p−2, strengthened to at least p if its first block is nonempty.

Before reaching s₀ this sweep visits only even names. Any odd leaf at s₀ projects to zero. The first odd name on that side of the interval is an odd source leaf at s₀ if present, or s₁ otherwise. The s₀ leaves and s₁ all receive values from the same boundary side. At s₁ its own source leaves, if present, receive from the opposite side. They are odd with projection 1 or 2. Otherwise s₃ is the first odd name from the opposite side. Both odd extrema have projection at most 3. These bounds permit every order within a physical block.

## Diameter forces separation

Let the actual diameter be D≥10. The path and δ≤2 give D≤k+4, so k≥6.

- If k≥8, then q−2≥5 and p−2≥6. Entering at q separates every odd extremum at projection ≥5 from every even extremum at projection ≤2. Entering at p separates every even extremum at projection ≥6 from every odd extremum at projection ≤3.
- If k=7, consider a diametric pair of actual projections i<j. The distance formula gives j−i≥6. If j=7, its right name is off-path, since a path endpoint there and left distance ≤2 could reach distance at most 9. The first off-path vertex from s₇ in that branch is a source leaf at s₆=p. If j=6, then i=0 and both actual endpoints have δ=2. The terminal at s₆ on that branch is a source leaf at s₆=p. Thus in either case the first block of the even entrance is nonempty and gives both far even extrema at projection at least 6. The odd entrance already has far odd projection ≥q−2=5.
- If k=6, the diameter forces projections 0 and 6 with δ=2 at both endpoints. The actual right center attached at s₆ is a source leaf at s₅=q, and its actual terminal is a source leaf at s₆=p. Both far entrance blocks are therefore nonempty, giving projected lower bounds q=5 and p=6 respectively.

For any of these cases the projections of opposite-lane extrema differ by at least three. A graceful original must put labels 0 and m on an actual edge, the unique possible source of difference m. Such endpoints have opposite original parity and projection difference at most one. L2 requires the original extrema of the two lanes to come from the attainable respective source extremal blocks. The proved separation is incompatible with that edge. Since the witnessing path and both sweep choices were arbitrary, the obstruction holds for the entire menu.

A concrete infinite ordinary comparison is the actual path with m≥10 edges. Starting at one end, give its consecutive vertices labels 0,m,1,m−1,2,m−2,… until the alphabet is exhausted. Its literal differences are m,m−1,…,1. No membership of any diagnostic original in the ordinary residual is inferred. On any residual original of diameter at least ten that may remain, the theorem still excludes this L2 architecture. The sufficient cutoff ten is not asserted to be minimal.

The projected-extrema obstruction was found by `/root/d352_math` during the symbolic challenge, independently written in full here by the integrator and separately reviewed. It triggers the packet's specified architecture obstruction exit before release of Discovery. [Independent review](MATH_REVIEW.md)
