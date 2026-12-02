# LCL-POLICY-REV3-SYNC integration verification

## Starting custody

- Local main and live GitHub main matched a917d2dd60b84f88872f33ac38c9c1c36712fc19. Separate D299 acceptance parent: 6821a2f35daa7ab777c3cf01ca4c813b2b658712. The D300 handoff was read as a pending-review closeout. The four refreshed source blobs matched the verified starting checkpoint.
- One worktree, clean before integration. No active D300 or other research writer process was observed. Both pre-existing zero-byte D212 lock markers could be opened exclusively for read and were left in place. The historical malformed Codex capture ref remained untouched. A sandboxed network probe could not resolve GitHub; the scoped read-only live verification then succeeded.
- Local and live baseline tag object fddfc1dd9541324b2ed2de2505bc750b3e3f0b9d and peel 36ea1603602491bf3c1c5b81ed4c23aaa2210e70 matched. Both live read-only upstream main pins matched, MDL 858a8c1fcfda87ba40bb1adee498a6131504a803 and Bounded Search e48b94eec4091b4fe189e325cab2eda464409943.

## Exact-byte and scope checks

- ZIP SHA-256 43dd1f2fcd79641ebc0a550bbd2ba452e1a0ddbc4d65529e854197c57c4d611e. All 16 declared payload identities matched. The delivery manifest itself and all payloads are retained under [package](package/). The [pre-edit manifest](PRE_EDIT_MANIFEST.json) identifies 23 exact working-tree snapshots and their original Git blobs.
- The installed baseline, prospective supplement and canonical v34 match the corresponding supplied bytes. Exact v34 UTF-8 decoding without newline translation yielded **7,933 Unicode characters** including the final LF, 7,964 bytes, no CR or BOM. SHA-256 ac784ada726e687d370e66a9e5923d30943c1f9aca9f8f6551eb5c3c5fbbe1b2.
- All 27 unique protected IDs matched the old register. M01–M05, S07, P01, historical §§H–K and Appendix 1 compare exactly. V34 retains the exact v33 S07 paragraph, and baseline §M preserves the v33 priority body. Semantic equivalence and changed-duty review are separate from these exact comparisons.
- Reliability v17 is unchanged (Git blob 9707a9d551103c1437e4d0e99f762c6924667441; current raw SHA-256 401952d9cb94df6cf5daf561043d1d42363b4521df9a6e3b8cb14950a40acbb3). The historical revision-2 Git blob is byte-identical to the supplied archive. Its pre-existing raw checkout CRLF form is unchanged; current raw SHA-256 f605e291194f8237628fcd52375ecd8a5b6901b6901662ccde34212755d56015. The original pack metadata is unchanged and its original relative instruction text is retained in the pre-edit setup pack.
- All 28 D300 manifested artifacts matched actual raw bytes, SHA-256 values and original Git blobs at intake and closeout. The D300 manifest itself is unchanged, SHA-256 09a8ae1f3466c1101b0f5953d0842f84f26c538cefbdd16bc2e0a82efb85bd59. STATE differs only in its Instructions pointer. The scientific next action and historical selection suffix compare exactly.
- Checked 73 added or changed local Markdown references in the operative surfaces and handoff; generated navigation was refreshed under the existing documented procedure. Document/custody checks did not run any solver or scientific regression. No scientific authority was consumed.

## Operative and generated paths

- `.gitattributes`
- `.opencode/skills/lcl-bounded-research/SKILL.md`
- `.opencode/skills/lcl-handoff/SKILL.md`
- `AGENTS.md`
- `README.md`
- `START_HERE.md`
- `STATE.md`
- `chatgpt_project/KICKOFF.md`
- `chatgpt_project/PROJECT_INSTRUCTIONS.md`
- `chatgpt_project/SETUP.md`
- `chatgpt_project/UPLOAD_CONTEXT.md`
- `docs/CODEX_RETURN_PROMPT.md`
- `docs/CONTEXT_PROTOCOL.md`
- `docs/LCL_DIRECTOR_POLICY_BASELINE.md`
- `docs/OPENCHAMBER_HANDOFF.md`
- `docs/OPERATIONS.md`
- `docs/RESEARCH_GOVERNANCE_REV3.md`
- `docs/RESEARCH_SELECTION.md`
- `evidence/validation/LCL_POLICY_REV3/OWNER_DIRECTION.md`
- `handoffs/CODEX-20261201-lcl-policy-rev3.md`
- `handoffs/CONTINUITY_TEMPLATE.md`
- `handoffs/HANDOFF_TEMPLATE.md`
- `research/CAPABILITY_CATALOG.json`
- `research/DECISIONS.md`
- `research/INDEX.json`
- `research/MASTER_THEOREM_ROADMAP.md`

The archive contains the complete package, immutable pre-edit snapshots, authority record and separate governance review. External Project settings and uploaded-source deployment are not independently verified. The publishing session reports the verified live governance commit and final worktree.

## Independent review and exact applied diff

Final independent governance review PASS after resolving REV3-R1 on Director acceptance authority. The reviewer separately checked 75 added or changed local destinations/anchors, including the verification-record links. [Independent review](INDEPENDENT_INTEGRATION_REVIEW.md).

The [operative repository diff](REPOSITORY_INTEGRATION.diff) excludes the evidence archive itself and has SHA-256 55fce322334e0595b15e980bc84aa717aa7557f24795d4507bf8b4020733a489. Both generated navigation checks passed after the correction. Working-tree and staged whitespace checks passed, with only the archived exact-source/diff whitespace excluded under path-specific attributes.
