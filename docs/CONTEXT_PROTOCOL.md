# LCL context and authority protocol

## 1. Mandatory compact session intake

Read the actual [AGENTS.md](../AGENTS.md). Read [live STATE.md](../STATE.md) directly or surface it with `python -m lcl context`. Verify the task ID, explicit Owner scope, accepted and pending checkpoints, and sole next action. Apply [repository continuity](REPOSITORY_CONTINUITY.md) before writes, including same-folder or reconciled worktree identity, one writer, actual local/remote branch and ancestry, outstanding changes, protected refs and tag. A generated handoff or one next action carries no new execution authority. Stop at the packet boundary or an unresolved relevant authority conflict.

## 2. Retrieve the actual sources needed for the task

Use `python -m lcl context --task D250` for task ID navigation, `python -m lcl lookup "reserved names"` for a case-insensitive keyword or phrase, and `python -m lcl lookup "reserved names" --source` to bypass the stored index. Locators are repository-relative even if a handoff is saved elsewhere. Follow the relevant [findings](../research/FINDINGS.md), [failures](../research/FAILED_HYPOTHESES.md), [obligations](../research/PROOF_OBLIGATIONS.md) and [decisions](../research/DECISIONS.md), and inspect the complete primary arguments, restrictions, corrections and exact source/evidence identities on which the task depends. Resolve duplicate records against their actual chronology and accepted dispositions. A search miss never establishes absence of prior work. Check alternate IDs, terms and Git history when applicable.

Routine views target 48,000 UTF-8 bytes. The command reports abbreviated or omitted matches and points to the complete source. An oversized live state produces an explicit error. Neither a retrieval budget nor a summary substitutes for any primary premise required by the task. Use `--out <vacant-file>` for an exclusive UTF-8 LF export. `status --run <directory>` retains the live state followed by the requested saved checkpoint.

The generated [research index](../research/INDEX.json) is navigation metadata only. Its covered corpus is Markdown beneath `research/` and `handoffs/`, selected mathematical guides, and the pre-refactor state archive. It records headings, legacy table rows, exact recognized IDs, cross-references in passages, line ranges and LF-normalized UTF-8 source hashes. Raw evidence identities have their own byte-exact manifests. Stale or missing index metadata leads to a reported source scan. Missing or ambiguous local destination paths are flagged when surfaced. The scanner handles common Markdown link and inline path forms, preserving anchors for manual inspection and leaving other spellings and formats to raw source search. Refresh by generating `python -m lcl research-index --out <vacant-file>`, comparing the result and deliberately replacing the generated file under normal custody and review.

## 3. Hybrid reliability

Apply the mandatory [v17 reliability policy](RESEARCH_RELIABILITY.md) and [recurring defect register](../research/RECURRING_DEFECTS.md) for an authorized hybrid packet. Freeze exact scope and identities, execute scoped positive and adverse tests and readiness fixtures, obtain separate reviews, and use fresh admission. Preserve failures and incomplete attempts. Use a recovery cycle or scientific rerun only under its registered packet authority and limits. The D239 sentence in the policy's opening paragraph describes the policy's historical enactment, while its prospective controls remain operative.

## 4. Review and cross-agent continuity

Work from the same verified committed state or a reconciled worktree. Use [OpenChamber handoff](OPENCHAMBER_HANDOFF.md) and [Codex return review](CODEX_RETURN_PROMPT.md) when changing roles. Inspect the real source, code, evidence and applicable committed and uncommitted diffs. Preserve original-target and independent verification controls, identify actual reviewer independence, keep provisional claims pending, and reconcile each consequential claim before adopting it. Synchronize solely under the existing [LCL GitHub authorization](REPOSITORY_CONTINUITY.md). A commit or a push leaves mathematical acceptance to the applicable reviewer.

## 5. History and evidence on demand

`python -m lcl context --full` emits the live state, complete pre-refactor state and four complete ledgers, with source boundaries. Primary proofs, individual handoffs, Git revisions and evidence are retrieved separately by locator. The [pre-refactor archive](../evidence/validation/LCL_CONTEXT_OPT_001/STATE_PRE_REFACTOR.md) retains the original bytes and [source identity](../evidence/validation/LCL_CONTEXT_OPT_001/BASELINE.json). Use immutable run IDs, raw reports and independent review paths rather than treating a stored digest as a checker invocation. Incomplete and restricted results retain their original scope.

## 6. Full portfolio review at major transitions

When an authorized task changes the principal mathematical dependency, supplier architecture or proof domain, perform a full relevant portfolio review. Read the applicable findings, failed hypotheses, corrections, proof obligations, decisions, primary comparisons and evidence before selecting the new scope. Record what was inspected and what remains open. Routine work needs the complete premises of its affected slice, while a major transition needs the full dependency and comparison picture.

## Governing records

Owner task authority and adopted instructions control. Repository work uses [AGENTS.md](../AGENTS.md), this intake protocol and the applicable operational and continuity controls. [STATE.md](../STATE.md) owns the current task and sole next action. D250 records active Director v22 and adopted repository reliability v17. Earlier instruction labels and the [v0.1.0 ChatGPT Project snapshot](../chatgpt_project/SETUP.md) are historical where recorded. No operative adoption record for a separate proposed Director policy baseline was located in the repository. If a proposed baseline is presented as active later, resolve that specific conflict against actual Owner adoption before relying on it. External Project settings were outside this maintenance task.
