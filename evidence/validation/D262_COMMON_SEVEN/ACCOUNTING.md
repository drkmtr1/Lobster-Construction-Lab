# D262 fixed verification accounting

The [registration](REGISTRATION.json) keeps the preparation/fixed/closeout allowance separate from the two possible science release envelopes and each of the three Owner-authorized repair reserves. Across those disjoint maximum reservations the events, search charges, CPU, executable wall, input, output and protected-call counts are 64M, 56M, 850 s, 1,350 s, 256 MiB, 96 MiB and 128 respectively, within the packet hard ceilings. The initial science release, its rerun and all three repair reserves were unused after hand supply closed the finite gate.

| Sample boundary | CPU s | Wall s | Charged events | Protected checks |
| --- | ---: | ---: | ---: | ---: |
| Named freeze | 0.0 | 0.0063008 internal | — | 0 |
| Fixed preflight through initial identity snapshot | 0.125 | 0.1203316 internal | — | 0 |
| Fixed meter through certificate write | 0.125 | 0.1448455 internal | 74,668 | 16 |
| Fixed meter including its measurement write | 0.125 | 0.1459045 internal | 74,671 | 16 |
| Fixed preflight and verifier through Job readback | 0.359375 | 0.3812463 internal | nested | 16 |

The full fixed child took 0.7362308 outer wall seconds. These intervals overlap. The native Job CPU counters were 0.390625 user and 0.203125 kernel seconds at readback, an inclusive Job observation with a different boundary from the process timer in main. Do not add them to the nested main, preflight or verifier samples. The actual Job used one fixed worker and one lifetime member, with one active at readback, and enforced 536,870,912 bytes of per-process commitment. Native peak process commitment was 21,135,360 bytes. The Job was attached by the retained native API with layout, membership and limit readback, before fixed outputs. This was a fixed-worker Job, not admission to an unused science engine.

The fixed metered input was 15,936 bytes and the complete metered output was 97,049 bytes. Fixed outputs were exclusive. The positive, bad-inventory and interrupted fixtures independently archived exact raw bytes by SHA-256; a wrong binding produced no admitted completion. The interrupted fixture used a controlled Python exception after writing the raw completion, before audit, and its archival terminal remained unaudited. No native hard-interruption branch is claimed. Scope and retained byte identities were checked before and after the same verified 20-source runtime and no existing project bytecode candidates were found. The historical D261 isolated-width attempt, anchor index and the missing/duplicate/unexpected restoration projections were exercised on isolated known fixtures.

The separate audit and raw counts are recorded in [reviews](REVIEWS.md). Input/source inspection, wrapper work, Git and publication costs outside the measured intervals belong to the preparation/closeout reserve. No fully sampled aggregate is asserted. All sixteen protected calls were for eight independently frozen named originals and their literal reversals, maximum order 198. All seven finite systems and the extra rays used fixed arithmetic. No repair, solver, discovery charge, scientific release, native science interruption trial or historical campaign replay occurred.
