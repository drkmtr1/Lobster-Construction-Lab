# D345 continuous account

Intake December 4, 2026 at 18:21:19 UTC. Absolute expiry December 6, 2026 at 18:21:19 UTC includes publication. The sole initial tranche started at 18:43:05.733973 UTC on December 4. Exclusive release SHA-256 `6664654c2d6c39ba6efc62256376c37c72798d4926aaf3c1f4dfff9ccac1c998`. The controller launched six serial science workers and one separate native review worker after primary exit. No scientific invalidation rerun occurred. [Intake](INTAKE.md) · [Release record](RELEASE.json) · [Archive index](RAW_INDEX.json).

## Primary mathematical and native counters

| Original | Ranks | Frames | Maps | States | Elementary events | Worker CPU s | Worker wall s |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 120 | 9,408 | 564,480 | 1,608,768 | 1,909,191,360 | 2.484375 | 2.595 |
| B | 720 | 2,912 | 69,888 | 189,280 | 240,086,400 | 0.828125 | 0.944 |
| C | 720 | 6,048 | 362,880 | 1,034,208 | 1,227,980,160 | 1.96875 | 2.112 |
| D | 5,040 | 2,352 | 56,448 | 152,880 | 198,374,400 | 0.90625 | 0.977 |
| E | 5,040 | 5,376 | 322,560 | 919,296 | 1,095,937,920 | 2.21875 | 2.349 |
| F | 720 | 6,048 | 725,760 | 1,971,648 | 2,429,112,960 | 4.375 | 4.466 |
| **Initial** | **12,360** | **32,144** | **2,102,016** | **5,876,080** | **7,100,683,200** | **12.78125** | **13.443** |

Primary event bills conservatively precharge 1,000 per rank, 2,400 per frame, 3,000 per complete candidate and 120 per recursive entry. These include discarded attempts, actual table operations, classification, individual witness and record construction and buffered serialization at the appropriate level. Per original and aggregate caps bind independently. Initial native workers read 66,322,842 bytes and wrote 2,355,420. The enclosing Job read 214,657,215 bytes and wrote 2,377,014 across science and controller, and includes the separate worker samples. The native enclosing total was 15.265625 CPU seconds, including the 12.78125 drained worker seconds, separately reported controller sampling of 2.140625 seconds and other bootstrap/terminal time. End-to-end science wall was 15.424995 seconds. Peak committed memory was 14,696,448 bytes individual and 26,525,696 bytes enclosing, including the supervisor. [Archive index](RAW_INDEX.json).

## Preparation, recovery and review

Four unaffected preparation fixtures sealed under the initial source freeze, then the fifth stopped on the exact six-pendant fixture validation. Four reused and nine fresh fixed controls together account for 28 ranks, 16 frames, 31 maps, 80 states and 345,000 primary fixture events, with separate independent comparator and diagnostic charges. Four reused native workers took 1.421875 CPU seconds and 2.066 summed wall seconds. Nine fresh workers took 3.296875 CPU and 5.598 summed wall seconds. The failed fifth native child took 0.390625 CPU seconds and 0.602 wall seconds. One administration-only r1 guard reproduced the archive closure failure before any worker. Both affected regressions, all fresh envelopes and custody receipts are preserved. Two reserves were independently reviewed and used. Reserve 3 and the one qualifying invalidation rerun remain unused and close at handoff. [Qualification](QUALIFICATION.json) · [Recovery](RECOVERY.md).

The B/D native review charged 5,264 frames, 126,336 resource permutations, 3,232 complete color choices, 212,040 color states, 2,283,880 retained observations and 252,497,448 elementary events. The separate review worker consumed 2.234375 CPU seconds, 2.321 native wall seconds and 15,781,432 read bytes. The enclosing Job consumed 2.90625 CPU seconds including controller, read 47,597,138 bytes and wrote 1,758 bytes. It peaked at 15,273,984 individual committed bytes and 29,691,904 enclosing committed bytes. It completed the B/D comparator and all 24 independent retained certificate checks. The separate implementation review decoded a further 2,146,520 record observations. The review and custody records contain no expanded original, rank or allocator trials. [Independent readback](INDEPENDENT_REVIEW.md).

## Inclusive conservative account

Rounded upper charges for measured and conservatively assigned unmeasured work are shown below. The estimates include source readback, supervision, fixtures and reviewer work in their respective phases, explicit administrative activity, hashing, Git and terminal publication. Measured worker and controller samples above are included in these figures without adding them again. Unmetered agent and external response time is covered conservatively in these budget charges rather than treated as zero.

| Phase | CPU s charged | Active wall s charged | Jobs charged | Read allowance charged | Write allowance charged |
|---|---:|---:|---:|---:|---:|
| Preparation/admission | 1,200 | 1,200 | 135 | 2 GiB | 512 MiB |
| Initial Discovery | 60 | 60 | 8 | 256 MiB | 16 MiB |
| Reserve 1 | 240 | 480 | 22 | 512 MiB | 128 MiB |
| Reserve 2 | 180 | 480 | 20 | 512 MiB | 128 MiB |
| Reserve 3 and invalidation rerun | 0 | 0 | 0 | 0 | 0 |
| Review/archive/publication | 1,200 | 2,400 | 90 | 2 GiB | 512 MiB |
| **Combined charge** | **2,880** | **4,620** | **275** | **5.25 GiB** | **1.266 GiB, rounded up** |

The shared algorithm-event account additionally reserves 50 million for preparation/recovery overhead, and 100 million beyond the native comparison for independent record decoding, archival verification and final reconciliation. Review charges 500,000 additional observations above measured native and independent decode counts, keeping the total below five million and the issued 12 million ceiling. Phase and aggregate ceilings are unchanged. Space observed before release exceeded 1.66 TB against an 8 GiB minimum. Final raw archive size 426,190 bytes and 136 indexed members totaling 2,767,028 uncompressed bytes are well within reserved headroom. No GPU, paid service, downloads, installations, security changes or upstream writes occurred. All D345 allowances close at handoff.
