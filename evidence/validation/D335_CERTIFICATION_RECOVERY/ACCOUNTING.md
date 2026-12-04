# D335 finite resource account

This account starts at 2026-12-04T04:34:51Z and expires at 2026-12-06T16:34:51Z, exactly 60 continuous hours. No clocks, caps or balances were reset. The earlier D334 account is closed. [Intake](INTAKE.md) · [Exact per-attempt native and controller values](MEASURED.json).

| Issued phase | CPU h | Active wall h | Jobs | Read/write GiB |
|---|---:|---:|---:|---:|
| Preparation/admission | 12 | 6 | 1,200 | 80/30 |
| Initial Certification | 32 | 10 | 1,000 | 100/20 |
| Repair reserve 1 | 6 | 3 | 300 | 40/10 |
| Repair reserve 2 | 6 | 3 | 300 | 40/10 |
| Repair reserve 3 | 6 | 3 | 300 | 40/10 |
| Qualifying invalidation rerun | 24 | 8 | 1,000 | 100/20 |
| Review/archive/publication | 6 | 4 | 300 | 40/10 |
| Aggregate | 92 | 37 | 4,400 | 440/110 |

Shared ceilings are one serial Lean compiler worker, at most four contained native processes and one controller, 12/24 GiB per-process and per-Job committed memory, 50 GiB aggregate scratch with 60 GiB initial free space, 26 GiB downloads (20 GiB preparation and 2 GiB per repair), 2 GiB raw logs and 64 MiB tracked evidence. At most 40 initial fixture groups and 20 affected groups per repair, 300 CPU seconds, 600 wall seconds and 25 jobs per fixture group. At most 20 helper/target commands in B1, with exactly one initial target audit. B2's alternative limit is 165 commands. At most one actual qualifying invalidation rerun across the packet. No graph traversal or accelerator allocation.

| Phase | Measured native CPU s | Measured controller CPU s | Native wall s | Native lifetime process starts | Native read/write bytes |
|---|---:|---:|---:|---:|---:|
| Preparation and admission | 318.984375 | 23.9375 | 334.840 | 134 | 96,641,037 / 47,171,133 |
| Repair reserve 1 | 19.703125 | 1.2188 | 20.131 | 6 | 3,386,366 / 338,231 |
| Repair reserve 2 | 19.734375 | 1.3125 | 20.752 | 11 | 6,488,735 / 2,697,561 |
| Initial Certification | 33.531250 | 3.3438 | 34.296 | 4 | 4,892,662 / 326,525 |
| Repair reserve 3 and invalidation rerun | 0 | 0 | 0 | 0 | 0 / 0 |

Native CPU charges user and kernel ticks from each drained Job. Controller process CPU is disjoint. Native lifetime starts are separate from submitted Lean commands. The actual Certification used two commands, one freshly built helper and one exact target audit. It sampled at most three active processes and recorded peak committed memory of 444,596,224 bytes in a process and 457,232,384 bytes for the Job. The positive fixture exercise, negative fixtures and both preparation repairs had fresh paths and no target invocation.

| Phase | Conservative additional charges beyond measured native and controller quantities |
|---|---|
| Preparation and admission | 1,200 CPU seconds, 3,600 active-wall seconds, 450 administrative/control jobs, 25/4 GiB read/write. Includes dependency and SDK rehashes, independent custody review, Windows/Git checks, positive and adverse harness wrappers, source and qualification review, bootstrap and marked input/receipt work. |
| Repair reserve 1 | 120 CPU seconds, 300 active-wall seconds, 20 jobs, 1/1 GiB. Includes exact diagnostic custody, independent affected review and re-freeze. |
| Repair reserve 2 | 120 CPU seconds, 300 active-wall seconds, 20 jobs, 1/1 GiB. Includes precise accounting discrepancy diagnosis, independent review, fixture wrappers and terminal custody. |
| Initial Certification | 120 CPU seconds, 300 active-wall seconds, 20 administrative jobs, 12/1 GiB. Includes release-only preflight, opening/importing memory-mapped dependencies not fully covered by native I/O accounting, and terminal capture. |
| Review, archive and publication | 1,200 CPU seconds, 3,600 active-wall seconds, 250 jobs, 20/10 GiB. Includes independent mathematical/evidence readback, full raw/archive hashing, post-run immutable-inventory check, local metadata verification, GitHub readback and terminal sealing. |

Additional entries are conservative allowances for unmeasured work and page mappings. They exclude separately reported native/controller measurements. The 3,600 s wall allowances are conservative exclusive-phase envelopes, with no separate charge for overlapping read-only work. Lifetime starts and administrative jobs cover the distinct launcher and collaborator executions. No target retry or invalidation rerun occurred.

Observed retained predecessor scratch was 7,130,993,692 B including 68,830 files. A late preparation measurement of new scratch was 51,854,922 B. The B1 attempt added 326,525 B under its new-root pressure limits. The charged write and scratch limits plus separately retained old scratch and final archive headroom keep the total below 50 GiB. The native sampled controls use lower tripwires and observed final drain, not exact instantaneous disk enforcement. The zero-cost reused dependency path made no downloads. No accelerator or graph enumeration budget was used.

No per-phase, fixture, aggregate or absolute allowance was exhausted. Repair reserves 1 and 2 were used for the two exact preparation defects. Repair reserve 3 and the one authorized qualifying invalidation rerun were unused and close with this packet. [Admission and controls](ADMISSION.md) · [Raw account inputs](RAW_EVIDENCE.zip).

