# D344 continuous account

Intake was December 4, 2026 at 15:27:37 UTC and the absolute expiry is December 6, 2026 at 15:27:37 UTC. The sole initial tranche was released at 15:47:06.019523 UTC. No independent scientific start preceded that release. The 48-hour interval includes evidence review, archive and publication. [Intake](INTAKE.md) · [Release](RELEASE.json) · [Archive index](RAW_INDEX.json).

## Executed mathematical and native charges

All worker times and I/O below are from the drained worker receipts. The total for each resource is charged in its own counter. Reported wall values for each worker are rounded to milliseconds. The enclosing Job includes controller and worker charges, so using its I/O totals avoids adding worker I/O again.

| Original | Core | Maps | Generation states | Events | Native CPU s | Native wall s | Read bytes | Write bytes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 120 | 324 | 972 | 500,708 | 0.234375 | 0.285 | 10,967,553 | 2,530 |
| B | 840 | 3,744 | 9,984 | 4,494,276 | 0.625 | 0.710 | 10,967,560 | 10,998 |
| C | 5,040 | 756,000 | 2,196,600 | 603,771,300 | 77.53125 | 78.146 | 10,967,930 | 793,023 |
| D | 1,680 | 13,392 | 39,060 | 13,753,140 | 1.71875 | 1.871 | 10,968,550 | 27,517 |
| E | 15,120 | 85,968 | 250,740 | 96,373,260 | 8.9375 | 9.155 | 10,968,073 | 193,696 |
| F | 15,120 | 72,288 | 210,840 | 85,619,060 | 6.765625 | 6.901 | 10,968,621 | 180,565 |
| **Initial** | **37,920** | **931,716** | **2,708,196** | **804,511,744** | **95.8125** | **97.068** | **65,808,287** | **1,208,329** |

The science controller reports 3.53125 seconds of disjoint CPU, for 99.34375 combined. Full science wall was 98.642476 seconds, including bootstrap and terminal processing. The enclosing Job read 210,783,764 bytes and wrote 1,229,339. Peak individual committed memory was 14,790,656 bytes across contained processes, and peak enclosing committed memory was 27,131,904 bytes. The largest drained worker peak was 12,341,248 bytes. Each suspended/ready receipt attributes one worker and one supervisor by actual PID, image and birth identity. The worker Job drains to zero after each launch and the enclosing receipt shows the one live supervisor at its terminal sample, which precedes the successful exit of its controlling command. There was no native termination for any scientific case. [Archive index](RAW_INDEX.json).

The ten fixed fixture groups charged 15 core injections, 29 quota maps, 75 generation states and 126,600 events. Measured fixture worker CPU was 2.09375 seconds, summed fixture wall was 4.630 seconds, and observed peaks were 11,546,624 bytes for a worker and 26,181,632 bytes in the enclosing Job. Fixed adverse fixtures preserve their expected cap, wall or interruption dispositions. Reserve 1 has one affected administrative regression group with no core injection, quota map or traversal state. Reserves 2 and 3 and the qualifying scientific rerun have zero usage. [Qualification](QUALIFICATION.json) · [Recovery](RECOVERY.md).

The two fixed B/F review comparisons consumed 367,920 literal permutation attempts. The frozen audit charged 969,636 retained-record observations and 464,968,600 elementary events, with 1.09375 CPU and 1.097827 wall seconds. This includes reading every primary core/map flag and checking all 17 retained original/reversal certificates. The independent readbacks record their own evidence checks and introduce no comparator rerun. [Results](RESULTS.md) · [Independent readback](INDEPENDENT_REVIEW.md).

## Conservative closeout charges and headroom

The charges below are inclusive rounded ceilings on actual and sampled activity plus conservative allowances for unattributed setup, controls, separate reviews, workspace reads, hashing, Git and publication. The listed native and controller samples are inclusions in these charges. Reserve 1 counts its failing wrapper, fail-closed rehearsal, affected regression, reviewer and release bookkeeping. A historical read-only Git retrieval is charged as repository review I/O. No external dependency downloads, installations, devices or GPU were used.

| Phase | CPU s charged | Active wall s charged | Jobs charged | Read charged | Write charged |
|---|---:|---:|---:|---:|---:|
| Preparation/admission | 1,000 | 1,200 | 150 | 2 GiB | 512 MiB |
| Initial Discovery | 120 | 120 | 8 | 224 MiB | 16 MiB |
| Defect reserve 1 | 240 | 300 | 20 | 512 MiB | 128 MiB |
| Defect reserves 2 and 3 | 0 | 0 | 0 | 0 | 0 |
| Qualifying invalidation rerun | 0 | 0 | 0 | 0 | 0 |
| Review, archival and publication | 1,200 | 2,400 | 95 | 2 GiB | 512 MiB |
| **Combined charge** | **2,560** | **4,020** | **273** | **4.719 GiB, rounded up** | **1.141 GiB, rounded up** |

Review conservatively charges 100 million additional elementary events and 2 million additional record observations for readback, archive, hashing and publication, alongside the measured comparator. The preparation and reserve together additionally charge 25 million elementary events for bookkeeping and native fixture orchestration. Science, preparation, corrections and review remain within the applicable 8 billion aggregate ceiling, and the review record count remains below five million. No additional research injection or quota-map candidate was generated in review. [Independent readback](INDEPENDENT_REVIEW.md).

The six sealed binary traces total 1,197,156 bytes. The raw archive is 161,060 bytes over 128 indexed members totaling 1,346,850 uncompressed bytes. The 8 GiB free-space floor was checked, with 1,665,198,161,920 bytes available again at closeout sampling. Track the compressed archive and exact member index, keep scratch custody, and reserve publication write capacity as shown above. All actual budgets are closed at handoff. [Archive index](RAW_INDEX.json).
