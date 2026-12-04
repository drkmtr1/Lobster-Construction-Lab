# D337 finite resource account

Intake 2026-12-04T06:01:45Z, absolute expiry 2026-12-06T06:01:45Z. All allocations are shared across the exact packet and never reset.

| Issued phase | CPU h | Active wall h | Jobs | Read/write GiB |
|---|---:|---:|---:|---:|
| Preparation/admission | 2 | 2 | 200 | 8/2 |
| Initial Discovery | 4 | 4 | 100 | 8/4 |
| Repair reserve 1 | 0.5 | 0.75 | 30 | 4/1 |
| Repair reserve 2 | 0.5 | 0.75 | 30 | 4/1 |
| Repair reserve 3 | 0.5 | 0.75 | 30 | 4/1 |
| One qualifying invalidation rerun | 4 | 4 | 100 | 8/4 |
| Review/archive/publication | 2 | 2 | 100 | 8/4 |
| Aggregate | 13.5 | 14.25 | 590 | 44/17 |

Directional ceiling shared by M and H is 12,000 each evaluations, retained projections and expansions, 300,000 attempted macro neighbors, 4,000,000 recursion nodes, 1,500,000 completed allocations, 1,200 CPU seconds, 1,800 active wall seconds and 32 MiB raw. M gets at most half independently. At each direction the initial tranche forecast enforces remaining ceilings of 80,000 each evaluations, retentions and expansions, 2,400,000 neighbors, 30,000,000 nodes and 10,000,000 completions. The same ceilings apply to an actual qualifying invalidation rerun under the separate reserve. Preparation and each repair independently cap 2,000 each of the three core quantities, 100,000 neighbors, 600,000 nodes and 240,000 completions. Each fixture group caps 100 each core quantities, 5,000 neighbors, 30,000 recursion nodes, 12,000 completed allocations, 90 CPU seconds, 120 wall seconds and five jobs. There are at most 20 initial groups and ten per repair.

Shared aggregate science/preparation ceilings are 168,000 each core evaluations, retentions and expansions, 5,200,000 neighbors, 62,400,000 recursion nodes and 20,960,000 completed allocations. Reviews check at most 6,000,000 retained records. Other shared limits are 4 GiB scratch, 1.5 GiB raw archive, 256 MiB tracked evidence and 64 MiB per tracked object without LFS. One controller and one serial scientific worker, with two attributed controlled processes and 2 GiB individual/4 GiB enclosing committed memory. Downloads, installations, accelerator allocation and external settings changes are zero. [Admission and stops](ADMISSION.md).

| Actual phase | Native user+kernel CPU s | Recorded disjoint controller CPU s | Measured native wall s | Native worker I/O bytes, read/write |
|---|---:|---:|---:|---:|
| Nine production fixed controls | 0.968750 | 0.1874 | 2.841 | 95,638,367 / 16,881 |
| Eight Discovery directions | 2.453125 | 0.3437 | 3.398 | 85,439,440 / 677,369 |
| All repair reserves and qualifying rerun | 0 | 0 | 0 | 0 / 0 |

Preparation also includes two independently attributed native probes, the seven gate adverses and the archive control. The qualification recorded 43 evaluator calls, 8 retentions, 3 expansions, 5 macro neighbor checks, 632 allocation nodes and 208 completed allocations before independent reference costs. Charge 30 additional literal core oracle rows, at most 4,034 reference allocation prefix nodes, 1,488 completed named reference permutations, and six literal P4 candidate checks to preparation. Each qualified group is inside its own cap. The supervisor and nine workers are accounted distinctly from the two attribution probes. Conservatively charge up to 900 additional CPU seconds, 3,600 active-wall seconds, 150 administrative jobs and 2/0.5 GiB reads/writes beyond reported controls to cover intake, primary source reads, setup, source/runtime hashing, bootstrap, probes and reviewers.

Discovery recorded 3,103 actual uncached evaluations, 2,193 retentions, 104 expansions, 4,314 macro-neighbor evaluations, 240,928 allocation nodes and 85,366 terminal assignments. There were eight actual M lane starts, eight inherited H slots with zero computation, and zero capped directions. The complete controller loop measured 4.023 seconds of active wall. One supervisor and eight serial worker processes were attributed. Max observed encompassing committed process and Job peaks were 14,049,280 and 27,086,848 bytes respectively. The greatest sampled output pressure for a direction was 178,515 bytes. Conservatively charge 20 additional CPU seconds, 60 active seconds and 0.25/0.1 GiB beyond reported inner/controller deltas for bootstrap, output and sampled overhead. [Native receipts](RAW_EVIDENCE.zip) · [Outcome](OUTCOME.md).

Final scratch sealed at 805,245 bytes across 178 archive members (118,872 compressed bytes). Retained readback charged 7,704 records, including 2,304 literal assignments of only recorded path fibers, and independent final math checked another 2,304. A conservative additional 20,000 record observations bounds other custody and review scans of retained rows. Review and publication conservatively charge 600 CPU seconds, 2,700 active seconds, 80 jobs and 2/1 GiB for retained rechecks, archive verification, metadata, Git and readback. Unknown or overlapping charges are segregated from disjoint CPU measurements. All three independent defect reserves and the qualifying rerun remained unused and close with this packet.
