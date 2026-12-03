# D316 resources and evidence custody

UTC intake 2026-12-03T03:16:33Z. Absolute expiry 2026-12-03T23:16:33Z. D315 acceptance 6b2ab92d876d26ba9e679a899e5dd5fc658772dd was published and verified before D316 development. One integrator, a native controller and one serial scientific worker at a time, plus separate read-only reviewers. No GPU, installation, paid service, upstream changes or Certification. [Admission](ADMISSION_REVIEWS.md) · [Registration](REGISTRATION.md).

## Disjoint measured native use

| Phase | Events | Read bytes | Written bytes | Combined Job and bootstrap CPU s | Native stage elapsed s |
|---|---:|---:|---:|---:|---:|
| Initial preparation and qualification-001 | 1,343,301 | 28,430,800 | 88,195 | 2.765625 | 4.233047 |
| Repair 1 preparation and qualification-002 | 1,426,733 | 28,444,152 | 45,266 | 2.968750 | 3.264866 |
| Initial science | 76,343,042 | 122,964,360 | 127,861 | 24.937500 | 25.864581 |

Qualification direct I/O/events omit adverse stale/interrupted work whose worker meter never seals. Each such pair is conservatively charged 600,000 events, 28 MiB input and 2 MiB output, including its entire per-worker bounds. Its native CPU is already included. Initial qualification recorded 30 fixed groups and 10 verifier calls, then nine lifecycle controls. Only corrected qualification-002 admitted the release with 35 fixed groups, 11 verifier calls and nine lifecycle controls. Fixed receipt-write additions were 11 events and 646 bytes for 001, and 11 events and 643 bytes for 002. Each first stage uses a fresh native Job and a closed-file nonreplacing release. [Initial receipts](qualification-001) · [Repair receipts](qualification-002) · [Science outer](OUTER-SCIENCE.json).

Six science cases, 23 selected frames, 376 matching evaluations, 24 selected count-vector evaluations and 1,860,130 combined trials. At most two extrema calculations per implementation by construction and all their actual comparisons charged. In this batch both actual extrema were distinct in each implementation for every case. Generated and expanded states were 1,121,361 each, with four complete allocation trials. The maximum L and W trials in a region were 11,780 and 234,128. L charged 2,848,032 events, W 57,570,066, independent audit/setup 13,741,170 and case lifecycle 2,032,370. Both witnesses were checked using the protected original/reversal verifier. No science interruption, invalidation, rerun or repeated case. Two W regions intentionally unvisited. Nineteen optional L audits reached their prospective local bound.

Case receipts sum to 76,191,638 events, 113,369,469 bytes read, 51,031 bytes written, 24.15625 CPU s and 25.168732 summed elapsed s. They include six final worker receipt writes totaling 66 events and 3,879 bytes as well as each final CASE write. To get disjoint science totals, the already included parent overlap of 1,588 events, 91,443 input bytes and 8,242 output bytes is subtracted when adding the phase controller. The controller write 18 events / 1,124 bytes and bootstrap/outer receipt work are included separately. The phase guard conservatively counts some parent I/O twice when bounding the envelope, while the actual totals remove that overlap. The outer Job consumed 24.828125 CPU s, which includes 23.953125 native worker CPU s and the controller. Additional bootstrap CPU was 0.109375 s. The science group peak was 41,545,728 bytes, with maximum process commitment 25,145,344 bytes. Native user-time-only enforcement, sampled combined user/kernel checks and final observed CPU remain distinct. [Exact totals and receipt chains](FINAL_AUDIT.json).

## Bounded conservative administrative accounting

Administrative host commands, separate reviews, file inspection, Git/network, document writing and proof/audit labor do not have complete disjoint OS receipt instrumentation. Conservatively charge them in addition to measured native totals, using the following independent maxima. These include actual intake historical-manifest readback, source qualification probes, failed shell parsing and receipt readback attempts, review operations and publication verification.

| Allowance | Extra CPU s | Extra events | Extra input | Extra output |
|---|---:|---:|---:|---:|
| Initial preparation/admission | 600 | 10M | 1 GiB | 64 MiB |
| Repair 1 administration and separate review | 300 | 5M | 512 MiB | 32 MiB |
| Additional science initialization outside native reads | 30 | 1M | 128 MiB | 8 MiB |
| Final review, archive and publication | 600 | 10M | 1 GiB | 64 MiB |

The independently capped unsealed adverse pairs above are additional to these administrative allowances. All reservations fit their respective phase, concurrent campaign and I/O limits. Repairs 2 and 3 and the qualifying scientific rerun were unused. No authorization was transferred between phases. Observed native times are not full elapsed campaign time. Ceiling remains anchored at actual intake through final publication, including review and waits.
