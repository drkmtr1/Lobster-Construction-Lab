# D325 accounting and continuity

Actual UTC intake was 2026-12-03T14:46:04Z. Absolute expiry is 2026-12-04T10:46:04Z, without a reset. Preparation, four serial science cases, one separately charged defect repair and final verification are disjoint for charging. Native ticks measure cumulative user plus kernel CPU. The outer records include nested Jobs, so this account does not add the separate case reports again to outer CPU. Bootstrap CPU is separately sampled outside the encompassing Job. Native Job limits are for user CPU with separate combined sampled guards. Time-column use is upper-bounded active wall time, and the separate absolute continuous deadline applies throughout.

| Scope | Observed native CPU plus outside bootstrap (s) | Observed native wall (s) | Generated / expanded | Conservative total phase charge, CPU s / active wall s / events / reads MiB / writes MiB |
|---|---:|---:|---:|---|
| Preparation and admission 001 | 3.078125 | 4.672 | 266 / 266 fixed | 480 / 1,500 / 40M / 768 / 24 |
| Initial science 001 | 24.453125 | 24.855 | 6,720,100 / 6,720,100 | 40 / 90 / 380M / 256 / 4 |
| Repair reserve 1 and native 002 | 2.937500 | 3.160 | 0 / 0 fixed traversal states | 180 / 600 / 25M / 256 / 24 |
| Repair reserves 2 and 3 | 0 | 0 | 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| Qualifying scientific rerun | 0 | 0 | 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| Final review, archive and publication | No new scientific Job | No new scientific Job | 0 / 0 new scientific states | 480 / 1,500 / 80M / 768 / 48 |
| Aggregate charged ceiling for this execution | 30.468750 observed in native + bootstrap | 32.686 bounded observed native | 6,720,366 / 6,720,366 | 1,180 / 3,690 / 525M / 2,048 / 100 |

Conservative phase charges include the observed native pieces, reviewer/source inspection and independently checking witnesses, preserved failed audit, adverse processes, unmetered imports/startup, local commands, terminal receipt bytes and publication. They are inclusive upper charges, not measurements or additions to the same CPU. No combined CPU sample duplicates a child. The native peaks were at most 23,220,224 bytes for an individual native process and 39,636,992 bytes for an encompassing Job against 512 MiB / 1 GiB, with at most two native slots and zero accelerator/device time. Outer science accounted for one controller and four serial workers, with all processes drained. Both qualification native controllers drained three workers including stale and interruption adverses. [Preparation 001](OUTER-PREPARE-001.json) · [Qualification 001](OUTER-QUALIFY-001.json) · [Initial science](OUTER-SCIENCE.json) · [Preparation 002](OUTER-PREPARE-002.json) · [Qualification 002](OUTER-QUALIFY-002.json).

| Case | Combined CPU (s) | Combined elapsed (s) | Frames | States each | Charged case events | Case reads / writes (bytes) |
|---|---:|---:|---:|---:|---:|---:|
| G1 | 13.890625 | 14.068 | 79,168 | 3,981,191 | 214,477,913 | 18,952,369 / 84,759 |
| G2 | 1.140625 | 1.191 | 12,879 | 360,792 | 28,692,151 | 18,902,471 / 68,113 |
| G3 | 7.500000 | 7.608 | 36,615 | 2,018,913 | 105,392,207 | 18,917,369 / 73,082 |
| G4 | 1.453125 | 1.497 | 10,973 | 359,204 | 21,797,091 | 18,893,592 / 65,155 |
| Case sum | 23.984375 | 24.364 bounded | 139,635 | 6,720,100 | 370,359,362 | 75,665,801 / 291,109 |

These case totals include the measured worker and case supervisor scope, excluding overlapping outer totals. The science controller independently charged 679,040 events, 9,444,421 read bytes and 62,291 written bytes before its terminal receipt. The phase upper charges include those counters and bounded headroom. Each case met its caps, and the separate phase limits in the original packet remained in force. No cap interrupted science. Qualification 001 recorded 9 fixed groups plus lifecycle controls. Qualification 002 exercised one affected fixture plus lifecycle controls, with no added science counter. No installed runtime, authoritative checker, limits, policy, upstream or Project settings were changed. [Nested receipt and disposition map](science-001/CONTROLLER.json) · [Repair history](repair-01/ROOT_CAUSE.md) · [Issued phase ceilings](ORIGINAL_PACKET.md).
