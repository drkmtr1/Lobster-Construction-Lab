# D336 finite account

Intake is 2026-12-04T05:24:31Z. Absolute 48-hour expiry is 2026-12-06T05:24:31Z. All phases share the account.

| Issued phase | CPU h | Active wall h | Jobs | Transition evaluations | States independently per applicable counter | Read/write GiB |
|---|---:|---:|---:|---:|---:|---:|
| Preparation/admission | 2 | 2 | 200 | 200,000 | 40,000 | 8/2 |
| Initial Discovery | 4 | 4 | 100 | 8,000,000 | 640,000 | 8/4 |
| Repair 1 | 0.5 | 0.75 | 30 | 100,000 | 20,000 | 4/1 |
| Repair 2 | 0.5 | 0.75 | 30 | 100,000 | 20,000 | 4/1 |
| Repair 3 | 0.5 | 0.75 | 30 | 100,000 | 20,000 | 4/1 |
| Qualifying invalidation rerun | 4 | 4 | 100 | 8,000,000 | 640,000 | 8/4 |
| Review/archive/publication | 2 | 2 | 100 | 1,500,000 | 1,500,000 | 8/4 |
| Aggregate | 13.5 | 14.25 | 590 | 18,000,000 | 2,880,000 | 44/17 |

One serial worker and supervisor. The Job limits committed memory to 2 GiB per worker and 4 GiB overall. One initial tranche, at most 32 actual initial lanes. A scientific lane has at most 250,000 attempted transitions, 20,000 distinct stored states, 20,000 expansions, 300 CPU s, 420 wall s and 8 MiB raw evidence. Preparation has at most 20 fixture groups; each repair at most 10 affected groups. Each group has at most 10,000 transitions, 2,000 states, 90 CPU s, 120 wall s and five jobs. Additional ceilings are 4 GiB shared scratch, 1 GiB raw evidence and 64 MiB tracked evidence. Network downloads and accelerators zero. No automatic transfer, reset or renewal.

Prospective qualification left over 1.6 TB free on the local volume. Worker limits leave terminal headroom and the phase gate uses remaining generation and move allowances before each lane. Native measurements include sampled occupancy and cumulative writes, I/O, user/kernel ticks, wall time and observed drain. Controller CPU and review costs are separately charged. Recorded OS process counts and sampled tripwires are distinguished from limits guaranteed by checked algorithm counters and Windows Job settings. [Raw/native control summary](QUALIFICATION.json).

## Actual controlled activity and outcome

| Phase | Native user+kernel CPU s | Disjoint controller CPU s | Native wall s | OS-counted native starts | Native read/write bytes |
|---|---:|---:|---:|---:|---:|
| Fixed qualification | 3.109375 | 0.4061 | 5.431 | 26 | 96,986,246 / 12,483 |
| Initial Discovery | 10.1875 | 0.6719 | 11.279 | 26 | 98,048,058 / 5,746,002 |
| Defect reserves and rerun | 0 | 0 | 0 | 0 | 0 / 0 |

The single scientific controller ran for 12.249 wall seconds including inter-lane activity. Measured scientific peak was 26,587,136 committed bytes in a process and 27,877,376 in the Job. The largest sampled native active count was two. The one explicit worker and native rates are preserved in every receipt. All 13 research lanes sealed and drained, with no native stop or failed receipt. The independent terminal accountant rechecked the native and controller values. [Independent reviews](INDEPENDENT_REVIEW.md).

Qualification executed 51 fixed search attempts, 336 arithmetic move oracles, 42 stored fixture states and six additional adverse checks within the fixed-stage caps. The preparation account conservatively charges up to 900 additional CPU seconds, 3,600 active-wall seconds, 150 additional jobs and 2/0.5 GiB of read/write for read-only reconciliation, reviewers, preflight, administrative I/O, process launch, source work and terminal preparation, outside measured native/controller usage. These conservative charges leave margin in all preparation limits.

Discovery used 640,000 generated states, exactly 639,987 charged attempted transitions plus 13 initial states. It retained 87,762 named vectors and entered 11,720 expansions. The generation ceiling is the binding phase limit. The two per-lane retention stops and the shared generated stop are exact resource INCOMPLETE dispositions. All other research budget margins remain where they were incurred. The phase makes one controller start and 26 counted native starts, with a conservative additional 15 CPU seconds and 0.25/0.1 GiB read/write for unattributed orchestration and receipt work. Neither initial accounting nor unvisited slots renew any limit.

Review recomputed all 87,762 recorded states, checked 268,613 retained arcs and 35 exact witness swaps. The combined recorded-state and arc upper charge of 727,762 plus bounded reviewers' terminal and path checks stays within both independent review ceilings, since review only decodes retained candidate records and does not regenerate neighbors. The independent science-observation pass considered only the subset needed for the four classifications. For archival, publication and independent reviews the conservative extra allowance is 600 CPU seconds, 2,700 active-wall seconds, 80 jobs and 2/1 GiB read/write. The final task scratch totaled 5,814,740 B. The preserved archive is 2,117,528 B with 5,814,740 B indexed raw. [Exact outcome and counters](OUTCOME.md) · [Raw archive](RAW_EVIDENCE.zip).
