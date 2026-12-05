# D354 scientific ceilings and separate support

| Scope | Attempts | Elementary events | CPU seconds | Active wall seconds |
|---|---:|---:|---:|---:|
| One Q, first and adaptive phases combined | 10,000,000 | 4,000,000,000 | 600 | 840 |
| Shell stages per original | 320,000,000 | 128,000,000,000 | 4,800 | 6,720 |
| Conditional unrestricted comparison per original | 20,000,000 | 1,000,000,000 | 300 | 420 |
| Original total | 340,000,000 | 129,000,000,000 | 5,100 | 7,140 |
| Initial aggregate, six jobs | 2,040,000,000 | 774,000,000,000 | 30,600 | 42,840 |
| Combined including three individually reserved qualifying reruns | 3,060,000,000 | 1,161,000,000,000 | 45,900 | 64,260 |

Per original 2 GiB read, 256 MiB write, 64 MiB retained raw. Initial 12 GiB, 1,536 MiB and 384 MiB, respectively. Combined 18 GiB, 2,304 MiB and 576 MiB. One serial worker plus one attributed controller. Native 2 GiB process commit, 4 GiB outer Job commit and 16 GiB free floor. Tracked objects are capped at 64 MiB. No GPU or large independent state store. At q≤10 the fixed-order unpruned assignment tree has at most 9,864,100 nonroot assignment attempts. Candidate, GF(2), checker, trace and conservative reconstruction work all use exact bounded charged operations.

The D354 live I/O guard uses the entire enclosing Job's native counters plus individual custody reserves. This includes before-first, between-job and after-last sampling windows, without attributing individual operating-system reads. Retain exact telescoping crosswalk and final reconciliation. CPU and wall observations for multiple intervals of one Q are summed without resetting its Q budget. The worker traces the suspended iterator's prefix identities and the controller compares first/adaptive boundaries. The tighter original ceilings may stop an incomplete scope. [D353 accounting correction](D353_ACCOUNTING_ADDENDUM.md)

Preparation, mathematical challenge, implementation review, native qualification, repairs, audit, archive and publication use separate support measurement. No arbitrary cumulative support deadline or repair ordinal limit. Each of three one-original reserved allowances requires same-question documented invalidation, preservation, independent review, affected regression/requalification and fresh admissions. No resets or transfers. A genuine cap supplies an incomplete scope and no invalidation. [Operations allowlist](EXECUTION_ALLOWLIST.md)
