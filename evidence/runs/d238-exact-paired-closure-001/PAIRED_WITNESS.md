# D238 finite paired-positive witness

The exact named target has 49 edges and profile `[[5],[1,1],[1]*15,[5]]`. The observed auxiliary indices below are the actual candidate, in numeric branch-index order within each section.

| Auxiliary vertices | Indices |
| --- | --- |
| Hubs (A,B) | (24,1) |
| Flank parents left, right | (0,10) |
| Left extras 0,1 | (16,8) |
| Right extras 0,1 | (4,7) |
| Two left unit branches | (9,17) |
| Fifteen right unit branches | (2,3,14,15,18,19,20,21,22,23,5,6,11,12,13) |

These labels biject onto 0..24. The auxiliary core differences are {3,6,8,9,16,23,24}. The two left residual differences are {7,15}. The right residual differences are {1,2,4,5,10,11,12,13,14,17,18,19,20,21,22}. These disjoint sets fill 1..24.

The extra labels are permuted by τ as 16→8→4→7→16. The first two parent indices are zero and the last two are ten. Lifting every index a to labels 2a and 49−2a fills 0..49. Every auxiliary difference gives one doubled actual original difference. The 21 genuine matching edges supply 21 distinct odd differences. The missing four are 15,17,21,33, and the four actual sibling pairs restore exactly those four. Exact original and reversal incidence checks and both protected checker results are retained in the actual scientific audit. The separate stdlib check reproduced all 122 endpoint differences across the auxiliary and both named original directions. This settles existence in the exact D238 paired representation on this target. The two earlier auxiliary α obstructions retain their restricted scopes. The run provides no exhaustive count or result on other targets.

[Raw candidate](driver/primary-candidate.json) · [Raw positive audit](driver/primary-audit.json) · [Independent endpoint check](FIXED_WITNESS_AUDIT.json) · [Separate reviews](SEPARATE_REVIEWS.md).
