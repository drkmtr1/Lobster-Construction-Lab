# D384 exact proofs and scope

[SEED.md](SEED.md) proves the universal independent initializer, both local spectral formulas, the sharpened defect count bound, the exact zero predicate of the seed family and a named repeated-core obstruction. [REPAIR.md](REPAIR.md) gives explicit symbolic corrections and the surviving exact limits. This document derives the general relabel interaction identity.

## Simultaneous moves on disjoint supports

Let f be any bijection on the actual original names, with alphabet [0,m]. Let f_i be the result of permuting the labels at the actual vertices of S_i alone. The S_i are mutually disjoint and each operation uses precisely the labels already on its own physical support. Applying any chosen subfamily therefore gives a bijection on the same alphabet and preserves every original edge's identity.

For the actual edge xy, write q00=e_|f(x)−f(y)|. If just one endpoint lies in a selected support, the individual spectral change on it is the new unit vector minus q00. If both endpoints lie in a single support, the affected edge contributes the one joint change already included in that move's Δ_i. If neither is moved it contributes zero. If x∈S_i and y∈S_j for i≠j, let q10 denote the vector with only x moved, q01 only y moved, q11 both moved. The exact discrepancy between the simultaneous and the sum of two individual changes is
```
Γ_(ij,xy) = q11−q10−q01+q00.
```
In particular q11=e_|f_i(x)−f_j(y)|, q10=e_|f_i(x)−f(y)|, q01=e_|f(x)−f_j(y)|. Sum over each actual edge exactly once. If both moves are selected, add this Γ exactly once for that edge. In Boolean variables z_i the global formula is
```
e'(z) = e + Σ_i z_i Δ_i + Σ_(actual cross-support edges xy) z_i z_j Γ_(ij,xy).
```
No higher-order interaction is possible on an edge with two endpoints. This proof retains repeated weights, internal actual edges and edges from a support to an unchanged vertex. Only disjoint physical supports are used in this identity; the separate nested reflection selector derives its independence by conjugation. The identity is an exact simultaneous-repair test, with no assertion that arbitrary selected moves will cancel the seed or improve any intermediate potential.

## Mathematical consequence

The unconditional new ingredient is full-original bijective initialization with a structural defect bound. The reusable repairs require explicit local quotas, two-section compatibility or the exact closed reflection-support tests. These may choose core coordinates or propagate a jointly reassigned remainder. General correction and A4.2/A4.3 are still open. [Primary source comparisons and compact synthesis](SYNTHESIS.md) · [Complete milestone comparison](DECISION.md)
