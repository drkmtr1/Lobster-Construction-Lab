# D304 resource and recovery account

All limits are in the frozen [registration](REGISTRATION.md). The campaign ran one scientific tranche of four registered starts. There were zero uncertain scientific starts, invalidations, scientific reruns or repairs. The three separately reviewed repair reserves and the shared qualifying rerun reserve remain unused. Native CPU observations combine user and kernel time. Inner process and case readings are nested within the outer Job totals, so they are not added a second time. Native user-time limits and combined CPU readbacks are separate.

## Observed scientific work

| Case | Proposals / allocation calls | Generated / expanded | Hot events | Corrected worker events | Worker read / write bytes | Combined case CPU / wall s after archive |
|---|---:|---:|---:|---:|---:|---:|
| B | 21,512 / 35 | 21,801 / 21,801 | 697,222 | 993,889 | 18,902,983 / 14,408 | 1.797 / 1.895 |
| D | 8 / 1 | 126 / 126 | 51,941 | 349,148 | 18,907,054 / 18,475 | 1.000 / 1.047 |
| E | 298 / 8 | 400 / 400 | 82,813 | 380,222 | 18,908,840 / 20,264 | 1.453 / 1.557 |
| H | 24 / 2 | 117,787 / 117,787 | 41,021,570 | 41,319,521 | 18,913,441 / 24,868 | 110.875 / 111.344 |
| Total | 21,842 / 46 | 140,114 / 140,114 | 41,853,546 | 43,042,780 | 75,632,318 / 78,015 | |

Every worker receipt adds 11 work events and its raw payload to its pre-write snapshot. These 44 events are already in the corrected worker column. The science controller recorded 160,085 before its own final raw write, which adds 22 events. The bootstrap logged 1,241 and its final raw seal adds eight. The resulting science lifecycle totals are **43,204,136 events**, **85,360,190 bytes read**, and **216,560 bytes written**. The independent results audit is a separate program with 18,083 events including its own 143-event final raw write. Its input/output was 333,672/9,104 bytes and its separate CPU/wall was 0.046875/0.081137 seconds. The unchanged checker ran eight scientific evaluations. [Raw native group](OUTER-SCIENCE.json) · [Case and controller receipts](science-001/CONTROLLER.json) · [Audit](AUDIT_RESULTS.json).

The science Job observed combined CPU of 116.046875 seconds and wall of 116.823509 seconds through its native summary. Its bootstrap had 0.21875 seconds of disjoint snapshot CPU. Native peaks were 23,744,512 process bytes and 39,817,216 group bytes. The five lifetime members were one controller and four successive workers, with final active zero. All four inner Jobs had one member and drained to zero active. The separate implementation reviewer recomputed all totals and checked actual shared and case margins.

## Preparation and fixed admission

Preparation and qualification outer groups sampled combined CPU of 0.984375 and 3.703125 seconds and wall of 1.086118 and 4.368862 seconds. Bootstrap CPU rounded to 0 in both raw snapshots. The separately executed roster and fixed auditors consumed 0.03125 and 0.015625 CPU seconds. The fixed positive worker completed 302,216 events including its 11-event final write. The 23 fixed worker groups, separate lifecycle and audit checks fit the 64 initial fixed-evaluation allowance. The fixed worker separately recorded 20 unchanged checker evaluations.

The measured preparation and fixed-account rollup, including the preparation and qualification controllers and their final seals, fixed worker receipt, roster and fixed audit final writes and the 514-byte readiness token write, is 481,146 events, 28,782,717 read bytes and 203,655 written bytes. This is a cross-process rollup without overlapping these events or adding nested native time. The stale and interrupted workers correctly lack published worker receipts. Charge their complete 50,000/200,000 worker-event and 2/12 MiB read, 1/1 MiB write bounds; their native times are already sampled in the qualification Job. Larger unused fixed/repair/science ceilings provide no automatic continuation. [Native preparation](OUTER-PREPARE.json) · [Native qualification](OUTER-QUALIFY.json) · [Fixed outcome](AUDIT_FIXED.json) · [Executed admission](ADMISSION_REVIEWS.md).

## Whole-campaign charges

The three observed rollups above total 43,703,365 events, 114,476,579 read bytes and 429,319 written bytes. Observed disjoint native and audit CPU is 121.046875 seconds. Conservatively earmark 120 CPU seconds, 2M events and 1 GiB/32 MiB input/output apiece in preparation and closeout for repository and source probes, review, binders, manifest, publication, document changes and snapshot tails outside those measured streams. Add the adverse unsealed fixed envelopes and retain the full distinct unmeasured-failure reserve of 600 CPU seconds, 10M events and 4 GiB/256 MiB I/O. These are reserved bounds and are not represented as measured usage. Together they charge or reserve 961.046875 CPU seconds, 57,953,365 events, and less than 7 GiB input and 321 MiB output. The routine author/reviewer Git and document work is disjoint from the sampled workers. No counters or budgets were reset or transferred. No accelerator was used.

The continuous elapsed interval includes intake, review, all host commands and publication. Honolulu intake was approximately 01:42 on December 2, 2026. The launcher's conservative 01:40 anchor imposes an absolute 17:40 deadline. The handoff and publication record carry the final checkpoint and elapsed disposition.
