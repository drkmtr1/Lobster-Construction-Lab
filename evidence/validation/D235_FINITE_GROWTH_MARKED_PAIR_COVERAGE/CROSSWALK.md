# D235 — Exact whole-type crosswalk and residual registration

Let A=11, B=13, C=15, D=33, E=35, F=55 denote unordered normalized pair types. A string is a sorted multiset of four pairs. Each five stands for an independently arbitrary odd quota at least five, including the value five. Thus F does not mean two equal actual quotas. Each string has 4! divided by its pair-type multiplicity factorials different orders, times 2 to the power of its number of B,C,E pairs for distinct orientations. Within a normalized equal-five pair the two fixed roles are separately marked and independently scalable.

| Source | Types | Distinct ordered placements | Exact multisets |
|---|---:|---:|---|
| D233 complete unit-partner types | 9 | 528 | AAAC, AABC, AACC, ABBC, ABCC, ACCC, BBBC, BBCC, BCCC |
| Three unit pairs | 2 | 12 | AAAE, AAAF |
| Director two-pair growth | 5 | 90 | AADE, AADF, AAEE, AAEF, AAFF |
| Parallel low exchanges | 10 | 720 | AABE, AABF, AACE, AACF, ABBE, ABBF, ABCE, ABCF, ACCE, ACCF |
| S0 excursion, new types | 12 | 484 | ABDF, ABEF, ABFF, ACDF, ACEF, ACFF, ADDF, ADEF, ADFF, AEEF, AEFF, AFFF |
| S1 excursion, new types | 4 | 272 | ABEE, ACEE, ADEE, AEEE |
| Both excursions, no A | 16 | 1024 | BBEF, BBFF, BCEF, BCFF, BDEF, BDFF, BEEF, BEFF, BFFF, CCEF, CCFF, CDEF, CDFF, CEEF, CEFF, CFFF |
| Four-partner shift word / D233 all-five seed | 1 | 16 | CCCC |
| Three unit partners with an E/F reservoir | 8 | 768 | BBBE, BBBF, BBCE, BBCF, BCCE, BCCF, CCCE, CCCF |
| Covered | 67 | 3,914 | The disjoint rows above |
| Residual | 30 | 2,136 | The width-stratified rows below |

The unit partner row uses D233 unit/singleton and all remaining t=2,3 positives, plus the complete quota-three-containing subset for t=4 below the large quota threshold, and D233's upper threshold for t=4 thereafter. CCCC is outside that earlier test, and the D235 shift word and retained D233 all-five packet discharge it separately. A³E at equal-to-five boundary is D234's width-seven heterogeneous packet; larger values satisfy D233's sparse hypotheses. A³F starts at A=B=5. The five A² two-nonunit types use the D235 seed and both exact cut states. Parallel exchanges supply A²X Y and A X₁X₂Y with X entries B or C and Y=E or F. These four plus six keys are disjoint from the original sixteen.

The S0 excursion gives A F X Y where at least one of X,Y lies in D,E,F and both lie in B,C,D,E,F. There are 12 such multisets: six with one B/C and the other D/E/F and six with both D/E/F. The S1 excursion adds A E E X for X in B,C,D,E; its F cases overlap the S0 row. Both excursions give the no-A row: there is at least one F, at least two E/F pairs and at least one B/C, so two E/F give 2·5=10 types, and three E/F give 3·2=6 types. They are disjoint from all earlier rows. These derivations establish arbitrary independent magnitude coverage, regardless of whether a direct marked base would be discovered at their clamped profiles. [D233 audited supply](../../runs/d233-unit-partner-return-kernel-001/EXECUTION_REPORT.md) · [D234 supplies](../../../research/FINITE_BAND_HETEROGENEOUS_PAIR_SUPPLY.md) · [D235 proofs](../../../research/FINITE_GROWTH_MARKED_HETEROGENEOUS_PAIR_COVERAGE.md)

| Half-width | Residual strings |
|---:|---|
| 8 | AACD |
| 9 | ABCD |
| 10 | ABDE, ACCD, ACDD, BBCD |
| 11 | ACDE, ADDE, BBDE, BCCD, BCDD |
| 12 | BBDF, BBEE, BCDE, BDDE, CCCD, CCDD, CDDD |
| 13 | BCDF, BCEE, BDDF, BDEE, CCDE, CDDE |
| 14 | BEEE, CCDF, CCEE, CDDF, CDEE |
| 15 | CEEE |

The residual maximum is attained by CEEE at n=15, giving 30 residual rows, 20 columns, 21 layers and 64 named vertices. The initial registration bound n=18 and 70 vertices remains correct. The previous D233 all-C threshold gap is no longer needed in this registration. D233's 46 historical unresolved keys and incomplete status are independent of this new marked registration. No replay or subset enumeration of historical placements was run. The exact selection follows only from the proved whole-type classifications.
