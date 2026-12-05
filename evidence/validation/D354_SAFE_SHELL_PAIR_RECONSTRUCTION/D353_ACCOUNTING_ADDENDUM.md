# D353 read-accounting reconciliation

Preserve the original immutable D353 science account and all receipt bytes. The originally presented inclusive charge was 355,946,703 B. It adds eight 2 MiB reserves to the measured sum of the eight per-job outer-counter windows, 339,169,487 B. The aggregate enclosing Job counter sampled before emitting its campaign terminal was 365,636,162 B. [Original account](../D353_LARGEST_SPECTRUM_CONTRACTION/SCIENCE_ACCOUNT.json) · [Controller](../D353_LARGEST_SPECTRUM_CONTRACTION/driver353.py) · [Indexed archive](../D353_LARGEST_SPECTRUM_CONTRACTION/SCIENCE_R1_RAW_INDEX.json)

| Native sample interval | Bytes read outside individual windows |
|---|---:|
| Enclosing Job before first job's pre-sample | 26,221,970 |
| Seven between-job post-to-pre intervals | 238,463 |
| Last post-sample to campaign-native sample | 6,242 |
| Total difference between enclosing sample and job-window sum | 26,466,675 |

The seven differences in order were 33,891; 33,646; 33,688; 34,209; 34,418; 34,232; 34,379 bytes. The native counters were monotone and worker launches serial. Source order places initial runtime, release, roster and start work before the first job bound, and receipt, disposition and next-job controller work across later boundaries. These sample differences do not identify individual file reads or give an exact allocation by operation.

For conservative historical charge use the entire enclosing observation plus the original eight reserves, with no netting for possible overlap. The reconciled charge is **382,413,378 B**, leaving 16,797,455,806 B of the original 16 GiB ceiling. The corrected inclusive charge is 26,466,675 B above the originally presented figure. There is no material unresolved aggregate-cap uncertainty from the discrepancy.

The independent read-only reviewer `/root/d354_account_review` rehashed the canonical science ZIP, physically matched the indexed aggregate and eight per-job receipts with scratch, independently recomputed all sampling boundaries and the conservative charge, and found no invalidation of the valid science. No science executed or reran for this reconciliation. D354 separately requires actual between-job-inclusive native accounting and an executed regression before any affected release.
