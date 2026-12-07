# D408 scientific allocation and separate support

## Scientific I — closed after normal drain

| Counter | Per-allocation ceiling | Actual charged or measured I |
|---|---:|---:|
| Physical roles / role-lane jobs | 11 / 22 | 11 / 22 |
| Entered complete cut/marked-rank frames | 22,000,000 | 787,135 |
| Decision and propagation states | 220,000,000 | 6,089,130 |
| Conservative primitive transitions | 4,400,000,000 | 2,158,247,885 |
| Conservative actual difference evaluations | 4,400,000,000 | 47,174,623 |
| Full named checks | 5,632 | 22 checks on 11 joint source/target pairs |
| Combined CPU seconds / active wall seconds | 40,000 / 5,400 | 198.015625 / 19.622 |
| Maximum role CPU seconds / wall seconds | 2,400 / 3,600 | 19.03125 / 19.244898 |
| Simultaneous tree commitment | 12 GiB | 281,812,992 B conservative controller-inclusive |
| Native reads / new evidence | 4 GiB / 1 GiB | 26,631,710 B / 5,889,257 B final sealed |
| Native writes before sealing | Within 768 MiB guard | 5,888,314 B |
| Mathematical workers / accelerator dispatches | 32 / 0 | 22 independent lanes / 0 |
| Native processes | 24 enforced for this run | 24 total, 24 sampled active peak, 0 final |

G opened 7,155 geometries and sealed 7,011, with 144 partially opened and 70,467 unvisited. D opened 351 and sealed 175, with 176 partially opened and 77,271 unvisited. A geometry is opened when it receives a registered live cursor. Some partially opened entries were queued and their first state remained unvisited. Exact open prefixes and all counters are retained. Lane G entered 767,210 marked frames; Lane D entered 19,925. Nine jobs validly stopped at the transition precharge, and all other jobs closed by checked first positive or complete restricted scope. [Per-role exact scope](RESULTS.json) · [Native account and guard settings](NATIVE_I.json)

There were zero generated research originals, unrestricted target-solver nodes, accelerators, CPS database access or historical science replay. Native exit was zero and no global guard fired. The issued I envelope and the distinct R1–R3 reservations formed four times the per-allocation consumptive ceiling with unchanged concurrency. I alone ran. All three replacement allocations closed unused. [Exact release](RELEASE_I.json) · [Recovery](RECOVERY.md)

## Separately metered support

- The freeze used 0.09375 CPU s and 0.083694 active wall s, 5,381,423 native read bytes, 119,321 write bytes and 16,871,424 B peak. Independent roster and historical checks have their own measurements. [Immutable freeze receipt](CUSTODY_I.json) · [Freeze review](ROSTER_REVIEW.md)
- The accepted 22-lane native run, two cap and two forced drain jobs, and the separate hard-commit control have native counters in the exact control artifact. Independent affected reviews also ran their own disposable controls. Historical support failures remain isolated from science. [Controls](CONTROLS.json) · [Readiness](READINESS.md) · [Recovery](RECOVERY.md)
- Publication shaping and byte verification used 0.03125 CPU s, 0.196302 wall s, 13,076,799 read bytes, 405,920 write bytes and 15,110,144 B peak. Retained checks, mathematical review and both navigation views were separately metered. [Custody shaping](CUSTODY_SUPPORT.json) · [Independent audit](AUDIT.md) · [Mathematics review](MATH_REVIEW.md) · [Terminal navigation](TERMINAL_NAVIGATION.json)
