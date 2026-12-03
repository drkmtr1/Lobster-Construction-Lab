# D320 numerical account

UTC intake 2026-12-03T05:56:07Z. Absolute expiry 2026-12-04T01:56:07Z. Continuous elapsed accounting includes waits and verification. Local stage limits and the issued aggregate are separate. One integrator, one serial worker under its controller, two read-only reviewers. No GPU, installation, paid use or new external settings. [Registration](REGISTRATION.md).

| Issued phase | CPU s | Active wall s | Events | Placement or state cap | Read MiB | Write MiB |
|---|---:|---:|---:|---:|---:|---:|
| Preparation/admission | 1,800 | 3,600 | 400M | 2M | 2,048 | 128 |
| Initial science | 4,800 | 7,200 | 50B | 8.1M | 1,024 | 256 |
| Repair 1 | 600 | 900 | 200M | 1M | 512 | 32 |
| Repair 2 | 600 | 900 | 200M | 1M | 512 | 32 |
| Repair 3 | 600 | 900 | 200M | 1M | 512 | 32 |
| One qualifying rerun | 4,800 | 7,200 | 50B | 8.1M | 1,024 | 256 |
| Final review/archive/publication | 1,200 | 1,800 | 200M | 1M | 1,024 | 64 |
| Aggregate | 14,400 | 22,500 | 101.2B | 22.2M | 6,656 | 800 |

Per A, 2 maps, 50,000 trials and each state count, 500M events, 180 combined CPU s, 300 wall s, 64 MiB reads and 16 MiB writes. Per B, 306 exchanged maps, 6M trials and each state count, 15B events, 1,200 combined CPU s, 1,800 wall s, 128 MiB reads and 32 MiB writes. At most three A plus three gated B, with a shared 800-map cap. The issued raw pre-dedup total is 762 maps and 7,913,984 placements. Local and outer sampled software clocks have receipt headroom. The native worker Job commits at most 512 MiB and contains one worker. The encompassing Job has two active process slots and commits at most 1 GiB. Its native user-only CPU ceiling is supplemented by sampled user+kernel and terminal checks. No changes to the protected supervisor were made.

## Actual disjoint native observations

| Phase | Metered events | Read bytes | Written bytes | Native plus bootstrap CPU s | Native elapsed s |
|---|---:|---:|---:|---:|---:|
| Failed preparation-001 plus first qualification-003, sealed portion | 330,931 | 18,798,450 | 9,030 | 3.046875 | 3.326352 |
| Repair 1 preparation-002 | 311,623 | 9,425,531 | 48,899 | 0.656250 | 0.701943 |
| Repair 2 preparation-003 | 311,961 | 9,427,454 | 34,316 | 0.656250 | 0.632554 |
| Initial science | 924,707,386 | 122,230,582 | 151,474 | 86.562500 | 88.210098 |

Failed prep-001 drained a single controller before any fixture or scientific target. Conservatively book its unsealed controller the full remaining 12M logical events, 96 MiB reads and 6 MiB writes. Both repairs preceded any qualification worker. Repair 1 executed the bad and corrected graph digest checks and refroze. Repair 2 executed the one two-orientation small P4 regression and refroze with identical prelabel scientific hashes. Neither exceeded 12 affected fixture invocations. The initial fixed qualification ran 18 disjoint fixture groups plus two native stale/interruption adverses, within the 24-group cap. It ran 17 named checks, 10 maps, and 36 each trials/generated/expanded. The fixed receipt adds 11 events and 643 bytes. For the deliberately unsealed stale and interrupted workers, conservatively add 600,000 events, 28 MiB reads and 2 MiB writes. These workers and the failed controller are already covered by observed native CPU. [Failed preparation](OUTER-PREPARE-001.json) · [Repair 1 preparation](OUTER-PREPARE-002.json) · [Repair 2 preparation](OUTER-PREPARE-003.json) · [Native qualification](OUTER-QUALIFY-003.json).

Science sealed six starts, 714 maps and 7,059,968 each trials/generated/expanded. Case totals include 924,558,034 events, 112,783,947 read bytes and 100,532 written bytes. The final worker receipts contribute 66 events and 3,862 bytes and final CASE writes contribute 42 events and 2,377 bytes within those totals. When adding controller totals, remove the included case-parent overlap of 3,136 events, 190,438 read bytes and 8,249 output bytes. Then add controller final write (24 events, 1,520 bytes), bootstrap and final outer write (8 events, 455 bytes). Stand-alone Job CPU was 86.234375 seconds, with 0.328125 bootstrap CPU seconds outside it. The group peak was 41,345,024 bytes, individual peak 23,797,760 bytes. Lifetime count was one controller and six serial workers, all drained. No named verifier evaluations in science because it yielded no witness. [Native science](OUTER-SCIENCE.json) · [Case/receipt arithmetic](FINAL_AUDIT.json).

For work without complete disjoint host counters, charge the conservative separate administrative allowances below, inclusive of separate reviewer reads/validation, closed-file overhead, unmetered lifecycle polls, source comparison, documentation and publication as applicable. These are additional to the observations and explicit unsealed allowances above. The native CPU reading already includes native controller/polling CPU and is not counted as administrative CPU a second time.

| Phase | Additional CPU s | Additional events | Additional reads | Additional writes |
|---|---:|---:|---:|---:|
| Preparation/admission | 600 | 15M | 640 MiB | 48 MiB |
| Repair 1 | 120 | 5M | 128 MiB | 8 MiB |
| Repair 2 | 120 | 5M | 128 MiB | 8 MiB |
| Initial science coordination outside Job | 60 | 2M | 128 MiB | 8 MiB |
| Final review/archive/publication | 600 | 10M | 640 MiB | 32 MiB |

All recorded and conservatively charged amounts remain inside the respective phase and aggregate limits. The measured and charged work uses the original continuous intake identity. No cap, transfer, reset, Repair 3, scientific rerun or Certification occurred.
