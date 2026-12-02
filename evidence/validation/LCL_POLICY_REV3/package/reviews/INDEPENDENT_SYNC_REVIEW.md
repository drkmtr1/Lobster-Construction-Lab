# Independent review — revision-3 repository supplement and synchronization packet

**Reviewer:** separate agent `/root/codex_sync_design`.

**Final disposition: PASS.** The initial release-packaging ambiguity (SYNC-01) was corrected and directly rechecked. Synchronization semantics passed the initial review and remain unchanged.

**Final delivered Project-text count after the D300 status refresh: 7,933 Unicode characters, including the terminal LF.** Earlier 7,880-character measurements below identify the earlier reviewed text and are retained as history; the final targeted refresh check appears at the end of this report.

## Scope and independence

I directly read the root-authored `RESEARCH_GOVERNANCE_REV3.md` and `LCL_CODEX_POLICY_SYNC_PROMPT.md`, and compared their actual provisions with the operative revision-3 baseline, the live preparation snapshots and the integration plan. I authored the earlier `repo_sync_plan.md`; this report does not claim that review of my own plan is independent. The independent challenge here concerns the root-authored supplement and packet, their consistency with the baseline, and their deployment instructions.

I did not execute the integration, modify the live repository, verify D300 completion or inspect external Project settings. A semantic PASS does not establish any of those deployment facts, scientific acceptance or computational qualification.

## Initial finding and verified resolution

**SYNC-01 — identify one exact v34 deliverable.** At review time the working directory contains two materially different v34 candidates:

| File | Measured Unicode characters, including terminal newline |
|---|---:|
| `LCL_PROJECT_INSTRUCTIONS_v34.md` | 9,720 |
| `LCL_PROJECT_INSTRUCTIONS_v34_COMPACT.md` | 7,880 |

The packet says to install “the exact v34 text” but does not identify which candidate is canonical. The ordinarily named file exceeds the strict fewer-than-8,000-character limit. The supplement's repository destination is unambiguous, but the supplied source artifact is not yet unambiguous.

**Required resolution:** finalize and independently review the conforming text, make it the single canonical v34 source in the delivery package, explicitly identify its filename in the prompt/manifest, and omit or clearly quarantine the oversized working draft. Re-measure the actual delivered UTF-8 text without newline normalization and include the terminal newline. The installed repository copy must match that reviewed source. This is a packaging correction, not a request for new Owner approval.

**Resolution: CLOSED.** In the targeted follow-up I read the actual bytes of `LCL_PROJECT_INSTRUCTIONS_v34.md`. They are byte-identical to the compact text reviewed separately in the main policy release process, decode as UTF-8 to exactly **7,880 Unicode characters**, contain no carriage returns and include one terminal LF. The synchronization prompt now explicitly names that single canonical file and its count. The parent reports the oversized draft moved to internal working material and excluded from the final package; package-content verification remains the assembler's final check, not a deployment assertion by this reviewer.

## Passed semantic checks

| Check | Result and actual basis |
|---|---|
| Owner authority | PASS. Packet uses the existing explicit instruction to implement these amendments and does not invent a second adoption/hash gate. It separately requires truthful deployment reporting. |
| Active D300 | PASS. Existing prompt, terms, recovery and closeout remain unchanged. Active work is deferred around, not interrupted or restarted. |
| Safe migration boundary | PASS. D300 must be quiescent and its original closeout preserved/published. Both documents expressly say scientific acceptance is not an extra migration prerequisite. Complete, incomplete and blocked closeouts are accommodated. |
| No invented scientific successor | PASS. The packet changes no MT domain, accepts no D300 claim, selects no D301 and stops after governance publication. |
| Live-source continuity | PASS. Four required current sources and affected operative guidance are read again at integration. The preparation SHA is a comparison point, not authority to overwrite later state. |
| Writer ownership | PASS. One writer, actual writer/process/lock checks, separately isolated contributors and read-only reviewers; no reset, force-push or concurrent live edits. |
| v17 custody and explicit supersession | PASS. v17 remains byte-for-byte unchanged. The table expressly addresses its blanket full admission, static-only boundary, two-repair default and zero-recovery allocation. Retained safeguards remain binding. |
| Discovery admission | PASS. It permits only the baseline's bounded, executed, independently reviewed provisional admission. It does not call target discovery validation or treat parse-only checks as qualification. |
| Evidence promotion | PASS. Proof, retained positive certificate and exhaustion/negative routes are distinguished. Full relevant qualification/independent verification precedes evidential reliance. Prior exploratory records remain unchanged. |
| Repair/rerun scope | PASS. Three reviewed separate reserves and one invalidation rerun are shared over the whole hybrid packet/campaign. Modes, stages and branches cannot reset them. Old D300 terms remain historical. |
| Qualified environments | PASS. Alternatives are eligible, not automatically installed/qualified. Existing platform, installation, paid-use and security authority remain necessary. No runtime/config change occurs in this migration. |
| Campaign autonomy | PASS. Objective preselected authorized transitions can proceed, while strategic choices, S04 triggers, independent acceptance prerequisites and unmet gates remain with the Director/applicable reviewer. |
| Operative surfaces | PASS. Packet covers AGENTS, current Project copy, selection/context/operations, both agent handoff routes, both local skill files, STATE's instruction pointer, governance decision and roadmap links. It also inspects startup/setup entry points and handoff templates. |
| Historical surfaces | PASS. Historical worked examples, v17, revision-2 sources, setup snapshots, original prompts and release manifests are preserved rather than rewritten. |
| State and ledger preservation | PASS. Only the current governance pointer and one governance-only decision are amended; actual scientific state and next action must be retained from current sources. |
| Appropriate validation | PASS. Document/count/link/diff/custody checks and necessary existing navigation maintenance only. Zero solver cases, experiments, installs or scientific replay. |
| Actual publication | PASS. Requires reviewed commit/push and actual remote-commit verification, with a report of remaining unsynchronized surfaces. Prepared package or local commit alone cannot count as deployment. |
| Project settings honesty | PASS. Repository installation does not imply external Project settings application. Confirmation/readback and unknown status are explicitly distinguished. |

## Nonblocking observations

1. The synchronization prompt specifies three targeted documentation-correction passes. Those are expressly separate from scientific hybrid recovery reserves. This is internally consistent, although an arbitrary pass ceiling can add administrative friction; retain it only as an intentional bound on this migration task.
2. For portability, count the decoded exact UTF-8 bytes with no CRLF-to-LF translation, and preserve the reviewed LF form on installation. The packet already requires exact identity; an explicit encoding/newline phrase would make the check easier to reproduce.
3. This review covers the supplement and packet. The final baseline, exact compact Project text, traceability and package-manifest identity need their separately recorded release checks. Nothing here asserts that unfinished drafts have passed those checks.

## Closeout

SYNC-01 is resolved with direct source-byte and prompt verification. The supplement and synchronization packet are suitable for the authorized prospective integration. No scientific, permission or source-selection issue remains in their present migration semantics. Final archive composition and live repository integration are separately verified actions; this PASS does not assert they have occurred.

## Targeted final follow-up — PASS

I directly inspected the two subsequently revised paragraphs in §4 of `LCL_CODEX_POLICY_SYNC_PROMPT.md`. The count check now explicitly requires byte-identical UTF-8/LF text without a BOM and counts decoded actual bytes without newline normalization. The administrative three-correction-pass ceiling is removed; work remains bounded by the listed governance artifacts, one decision/handoff, at most two independent reviewers, zero scientific/runtime/external expansion, and an explicit stop for out-of-scope policy choices or other material blockers. The independent final-diff review gate remains required.

These changes resolve nonblocking observations 1 and 2 above, whose original wording is retained as review history. They do not amend the scientific three-repair-reserve requirement or the one invalidation-rerun ceiling. This targeted follow-up preserves the final PASS; no full re-audit was necessary because the changes are confined to these two identified administrative issues.

## Final live-status refresh — targeted PASS

I inspected the updated synchronization prompt §2, the final `STATE.md` snapshot under `policy_work/final_live/`, and the actual canonical v34 file. The reported current checkpoint is `a917d2dd60b84f88872f33ac38c9c1c36712fc19`; the supplied live STATE snapshot identifies **Independent Director C01/S04 review of D300** as the one next scientific action. The updated prompt accurately distinguishes published closeout from Director acceptance and current process quiescence. It still requires actual writer-state verification and preserves pending scientific review rather than selecting or authorizing D301.

The canonical `LCL_PROJECT_INSTRUCTIONS_v34.md` now decodes from its exact bytes to **7,933 Unicode characters including the terminal LF**, with no CR and no BOM. The prompt names this single canonical file and matches that count. The new D300-status sentence preserves the original task contract, requires the safe migration boundary and does not infer acceptance from publication. The prior measurements are historical, not conflicting final deliverable instructions.

This is a targeted governance/status check only. I did not review D300's theorem or independently accept its scientific claims. The final semantic PASS remains in force; current runtime quiescence, package assembly, repository installation and remote publication still require their stated actual checks.
