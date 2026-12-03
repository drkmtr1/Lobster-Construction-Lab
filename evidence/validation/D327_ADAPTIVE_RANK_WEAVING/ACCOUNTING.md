# D327 bounded execution accounting

UTC intake was 2026-12-03T15:54:47Z; continuous expiry 2026-12-04T11:54:47Z, including publication. One serial worker and one controller were active under the native two-slot encompassing Job and one-slot inner worker Job. Zero accelerator/device use. Native process and group committed-memory maxima across observed scopes were 24,158,208 and 42,262,528 bytes, below 512 MiB and 1 GiB respectively. Native counters distinguish user-time enforcement from the summed user-plus-kernel sample guard.

| Case | Combined CPU s | Wall s | Assignment states each | Full frame attempts | DP states | DP transitions | Named membership calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| W1 | 3.031250 | 3.325 | 599,459 | 14,992 | 21,032 | 24,017 | 9,588 |
| W2 | 3.406250 | 3.620 | 703,373 | 18,908 | 18,525 | 24,773 | 7,710 |
| W3 | 10.984375 | 11.260 | 2,882,807 | 49,764 | 47,122 | 60,066 | 20,133 |
| W4 | 14.187500 | 14.510 | 3,258,037 | 55,106 | 45,520 | 65,146 | 20,664 |
| Case subtotal | 31.609375 | 32.715 bounded | 7,443,676 | 138,770 | 132,199 | 174,002 | 58,095 |

The completed primary traversal counted 7,433 canonical graceful placements. The per-case state model counts each attempted assignment and anchor, including repeated-difference rejections. DP states and transitions are separate counters and each was charged events. The four case scopes account for 427,765,598 events, 78,903,266 read bytes and 255,717 write bytes including case receipts. The science controller adds 278,981 events, 9,880,470 read bytes and 74,534 write bytes before its terminal snapshot. Bootstrap/lifecycle and administrative work are included below conservatively. [Raw controller](science-001/CONTROLLER.json) · [Native outer science](OUTER-SCIENCE.json).

| Phase | Disjoint observed native CPU with bootstrap s | Observed native elapsed s | Scientific starts | Conservative inclusive charge (CPU s / wall s / events / read MiB / write MiB) |
|---|---:|---:|---:|---|
| Preparation and executed fixed admission | 3.359375 | 4.906 bounded | 0 | 480 / 1500 / 40M / 768 / 24 |
| Initial Discovery | 32.343750 | 33.459 bounded | 4 | 60 / 120 / 450M / 256 / 8 |
| Repair reserves 1, 2 and 3 | 0 | 0 | 0 | 0 / 0 / 0 / 0 / 0 |
| Qualifying invalidation rerun | 0 | 0 | 0 | 0 / 0 / 0 / 0 / 0 |
| Final review, archive and publication | No scientific Job | No scientific Job | 0 | 480 / 1500 / 80M / 768 / 48 |
| Charged aggregate | 35.703125 observed | 38.365 bounded observed | 4 | 1020 / 3120 / 570M / 1792 / 80 |

The observed phase totals are from encompassing Windows Job user and kernel time with separate outer bootstrap samples. Case totals are contained in those readings, so no nested CPU is added twice. Conservative charges cover observers and reviewer/source checks, administrative and I/O work, import/startup not directly metered, audit and terminal publication headroom. They are inclusive allowances charged within the corresponding phase ceilings rather than new measurements. The fixed suite had 14 reported fixture groups plus applicable lifecycle controls, 65 charged assignment states, 72 independent small endpoint choices, and actual stale refusal/interruption/drain. Native qualification and science ended with no active processes. No cap interrupted science. No repair, rerun, installation, settings change, external paid work or Certification occurred. [Preparation](OUTER-PREPARE-001.json) · [Qualification](OUTER-QUALIFY-001.json) · [Actual case scopes](science-001/CONTROLLER.json) · [Hard packet bounds](REGISTRATION.md).
