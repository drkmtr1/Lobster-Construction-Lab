# D319 resource and custody accounting

Actual intake 2026-12-03T04:57:43Z. Continuous absolute expiry 2026-12-04T00:57:43Z. Separate D318 acceptance was published and read back first at d6d4eaac5feb7e3f16dcb98401bc472a9ef5663e. Intake checked 1,513 historical manifested entries totaling 17,546,209 bytes, eight protected blobs, the baseline tag and peel and both read-only upstream pins. The malformed capture ref was left untouched. One integrator, one serial worker under its native controller, and two independent reviewers. Accelerator usage zero. [Custody](D318_ACCEPTANCE.md) · [Registration](REGISTRATION.md).

| Observed native phase | Metered events | Read bytes | Written bytes | Disjoint native plus bootstrap CPU s | Native elapsed s |
|---|---:|---:|---:|---:|---:|
| Preparation and failed qualification-001, sealed portion | 514,755 | 9,518,135 | 83,666 | 2.000000 | 2.124654 |
| Repair 1, preparation and successful qualification-002, sealed portion | 1,202,006 | 28,401,911 | 48,539 | 3.109375 | 3.333829 |
| Initial science with in-worker independent checker and lifecycle | 9,584,707 | 66,017,752 | 87,087 | 3.984375 | 4.546973 |

Qualification-001 started one failing fixed fixture worker, then drained. It sealed no measurement for that worker or its qualifying controller. Charge their full software allowances in addition to the observed row: 25M events, 176 MiB reads and 19 MiB writes. No extra CPU is charged for that unsealed work because the actual native Job CPU subsumes it. Qualification-002 completed six fixed fixture invocations, 12 named verifier evaluations and two native lifecycle adverses. Repair-only trials/generated/expanded were 273/141/59. The unsealed stale and interrupted workers are conservatively charged an additional 600,000 events, 28 MiB reads and 2 MiB writes. Their CPU is included in the native observation. [Initial failure](OUTER-QUALIFY-001.json) · [Fresh qualification](OUTER-QUALIFY-002.json) · [Executed fixed cases](qualification-002/fixed-002/RESULT.json).

| Actual H start | Trials | Generated | Expanded | Case events | Case read bytes | Case write bytes | Combined case CPU s | Case wall s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| H1/0 | 97,541 | 15,753 | 15,593 | 4,892,522 | 18,835,451 | 5,837 | 1.234375 | 1.320407 |
| H3/2 | 9,283 | 1,637 | 1,513 | 895,620 | 18,835,340 | 5,791 | 0.984375 | 1.188665 |
| H5/0 | 62,899 | 10,559 | 10,361 | 3,646,620 | 18,826,847 | 2,960 | 1.093750 | 1.261138 |
| Sum | 169,723 | 27,949 | 27,467 | 9,434,762 | 56,497,638 | 14,588 | 3.312500 | 3.770210 |

Case totals include each final worker receipt and CASE write, totaling 33 events/1,931 bytes and 21 events/1,175 bytes respectively. When adding the controller totals, remove the shared lifecycle overlap of 455 events, 23,908 read bytes and 4,093 written bytes. Charge the controller terminal write (17 events/1,053 bytes), bootstrap and outer terminal write (8 events/451 bytes). Science stand-alone native Job CPU is 3.968750 seconds. The bootstrap adds 0.015625 seconds. Peak individual and Job commitments are 23,764,992 and 40,710,144 bytes. The native Job's lifetime count was four, with zero active at close. User-only Job enforcement was supplemented by combined user+kernel sampling and terminal native checks. [Exact receipt audit](FINAL_AUDIT.json) · [Outer science receipt](OUTER-SCIENCE.json).

Administrative preparation, separate reviewer follow-through, editorial work, Git/network, audit and publication lack complete disjoint execution receipts. Charge conservative allowances within their own phases, separately from actual native work and the unsealed charges above.

| Phase | Additional CPU s | Additional events | Additional reads | Additional writes |
|---|---:|---:|---:|---:|
| Preparation/admission | 600 | 10M | 1 GiB | 64 MiB |
| Repair 1 administrative review and custody | 120 | 5M | 128 MiB | 8 MiB |
| Initial science coordination beyond native receipts | 30 | 1M | 128 MiB | 8 MiB |
| Final review/archive/publication | 600 | 10M | 512 MiB | 32 MiB |

Including these conservative charges, observed and reserved totals remain within the applicable phase and aggregate limits. The exact proof, fixed controls and archive work are distinct from scientific traversals. The continuous intake-to-publication clock includes reviewer waits. No unspent authority shifted phases. Repair 2, Repair 3 and the one invalidation-rerun allowance remained unused. There were zero F starts, zero scientific reruns and zero Certification runs. [Scope controls](REGISTRATION.md) · [Sole terminal action](CLOSEOUT.md).
