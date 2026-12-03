# D315 resource and custody account

UTC intake 2026-12-03 02:21:56; absolute expiry 2026-12-03 22:21:56. The separate verified D314 acceptance came first at a2e906c1fda25f4f979a8e1b336bf9d09af6f683. Intake verified the current D314 and historical manifests, 1,216 entries totaling 16,298,469 raw bytes, eight protected files, baseline tag and peel and both read-only upstream pins. The pre-existing malformed capture ref issued a repack diagnostic; ordinary publication remained successful and the ref stayed unchanged. One sole integrator, one serial scientific worker under one controller, no GPU. [Intake and acceptance](D314_ACCEPTANCE.md) · [Budget and stops](REGISTRATION.md).

| Native phase | Outer wall s | Job user+kernel CPU s | Additional bootstrap CPU s | Lifetime / final active | Peak contained commitment bytes |
|---|---:|---:|---:|---:|---:|
| Prepare | 0.8861 | 0.796875 | 0 | 1 / 0 | 22,306,816 |
| Qualification | 3.0863 | 2.656250 | 0 | 4 / 0 | 38,600,704 |
| Initial Discovery | 24.2412 | 23.296875 | 0.046875 | 9 / 0 | 40,710,144 |

Native user-time Job caps, sampled combined process time and actual terminal CPU totals are distinct. Job totals include controller and nested worker and are not added to overlapping per-case times. Actual science peak process commitment was 24,465,408 bytes, below 512 MiB, with group below 1 GiB. [Prepare](OUTER-PREPARE-001.json) · [Fixed admission](OUTER-QUALIFY-001.json) · [Science](OUTER-SCIENCE.json).

Eight authorized initial case starts and eight sealed terminal receipts, of which four have T resource INCOMPLETE. No dropped duplicate, repair, invalidation, scientific replay or rerun. Fixed report 27 groups and 18 verifier calls, plus stale, interrupted and archive guards. The exact runtime/import binds cover 47 source and 99 runtime objects. [Admission records](ADMISSION_REVIEWS.md).

| Combined case rail | Initial sum | Largest case | Issued cap per case |
|---|---:|---:|---:|
| Matching-mask evaluations | 182 | see per-case audit | 4,096 |
| Count-vector evaluations | 89 | see per-case audit | 4,096 |
| Selected frames | 28 | 4 | 4 |
| Placement trials | 2,463,448 | 500,000 | 500,000 |
| Generated / expanded states | 553,472 each | see per-case audit | 2M each |
| Complete allocations | 14 | see per-case audit | 500,000 |
| C events | 2,206,994 | see per-case audit | 40M |
| T events | 59,599,309 | see per-case audit | 120M |
| Audit events | 5,133,691 | see per-case audit | 80M |
| Lifecycle events | 2,367,968 | 296,088 | 10M |
| Whole case events | 69,307,962 | 15,450,144 | 250M |
| Whole case CPU s | 22.578125 | 4.968750 | 240 |
| Whole case elapsed s | 23.5001 | 5.10994 | 480 |
| Read bytes | 150,734,078 | 18,846,127 | 64 MiB |
| Written bytes | 39,790 | 6,424 | 8 MiB |

Summing nonoverlapping science case and outside-case controller/bootstrap charges, including terminal receipt/CASE/controller/outer writes, gives 69,459,374 charged events, 160,324,080 read bytes, 122,973 written bytes and 23.343750 combined native plus bootstrap CPU seconds. Largest C primary observed CPU/wall were 0.0625/0.0897, T 4.03125/4.1290 and audit-region 0.078125/0.0567. Combined audit/setup/native/seal remainder was audited per case against 40 CPU/80 wall; no allowance was rolled between menus. [Observed exact totals and per-case scope](FINAL_AUDIT.json) · [Controller](science-001/CONTROLLER.json).

Administrative time, source checks, Git/network, separate reviews, shell commands and import initialization lacked complete disjoint OS instrumentation. Charge conservatively up to 600 CPU s, 10M events, 1 GiB reads/64 MiB writes for preparation administration in addition to observed native records, another 600/10M/1 GiB/64 MiB for archival review/publication, and 30 CPU s/1M events/128 MiB reads/8 MiB writes for additional scientific-phase initialization and uncontrolled overhead. One pre-release PowerShell alias refusal occurred before release-identity publication; it is included in preparation overhead and did not enter a runtime phase. All reservations are disjoint conservatively charged work, within individual and aggregate caps. No scientific authority was taken from repair, invalidation rerun or uncertainty allocations.
