# OpenChamber → Codex handoff protocol

**Revision-3 prospective scope.** Read the [baseline](LCL_DIRECTOR_POLICY_BASELINE.md) and [execution supplement](RESEARCH_GOVERNANCE_REV3.md). A finite declared campaign may checkpoint and advance only through Director-selected, Owner-authorized gates with actual reviews, budget and acceptance dependencies satisfied. Preserve `PENDING_CODEX_REVIEW` for consequential OpenChamber results. Required independent review remains separate from authorship and scientific acceptance stays with the Director. D300 retains its original contract.

## Boundary and authority

This protocol applies to every OpenChamber task that changes LCL mathematics, code, tests, evidence or research state. It does not imply that Codex monitors OpenChamber automatically. An OpenChamber session and Codex session read the same project files only when pointed to the same project folder (or to a separately reconciled worktree).

`STATE.md` owns the current objective and one authorized packet or campaign action. Branches and internal stages remain subordinate. `research/FINDINGS.md`, `FAILED_HYPOTHESES.md`, `PROOF_OBLIGATIONS.md`, and `DECISIONS.md` each own their specified facts. `handoffs/` stores **individual review requests**, not a competing state ledger. `runs/` is Git-ignored; consequential evidence needed for review must be copied/recorded with immutable identifiers in a tracked evidence path before a checkpoint commit.

## Before OpenChamber begins

1. Ensure no Codex/OpenChamber worker is writing the same working tree.
2. Follow [compact intake](CONTEXT_PROTOCOL.md), using `AGENTS.md`, live `STATE.md`, the authorized task and actual relevant primary sources and proofs.
3. Capture `git status --short`, `git rev-parse HEAD`, last reviewed commit or baseline tag, and any existing uncommitted work. Do not hide pre-existing changes or blend unrelated edits into a review request.
4. Record the declared mode, exact claim or bounded Discovery uncertainty, accepted checkpoint, S07 bridge/gap/exit, actual computational inputs, restrictions, outputs and limits. For a campaign, record branch and stage authority, owners, transitions, review and promotion dependencies, and shared limits. Use the baseline's mode-specific admission.
5. Use a separate local branch/worktree for risky exploratory algorithms when justified. Never change upstream repositories; Git and GitHub actions for this project are authorized under `docs/REPOSITORY_CONTINUITY.md`.

## During the bounded packet or campaign

- Preserve original graph, named vertices, branch identities, physical attachment ports and both resource inventories.
- Save raw candidate witnesses, falsifiers, run limits and verifier output. Label Discovery results provisional and follow §D.1 for promotion. Preserve incomplete results and keep any restricted negative at its exact scope.
- Preserve prior baselines and failed evidence; changes to semantics, pruning, symmetry, correctness, completeness or checker need separate review.
- Keep results traceable to source/config/checker identity. Do not silently depend on prior conversation context or an untracked `runs/` directory.

## Internal checkpoints and terminal handoff

At an internal checkpoint record the current stage, retained evidence, remaining shared resources and actual delegated gate decision in the packet materials. Three separately budgeted, independently reviewed repair reserves and at most one qualifying invalidation rerun are shared across a future hybrid packet or campaign without resets. Continue only along the preauthorized transition when all prerequisites hold. A new strategy or S04 trigger returns to the Director.

At terminal closeout or an unresolved gate:

1. Run the relevant authorized checks under the declared mode and retain independent review and evidence requirements. Keep the registered scope.
2. Record the exact changed paths and existing/uncommitted Git changes, including any generated tracked evidence.
3. Write `handoffs/OC-YYYYMMDD-short-id.md` using `handoffs/HANDOFF_TEMPLATE.md`, filling in actual result and commands. Do not invent PASS status when a tool/test is unavailable.
4. Mark consequential new results as **`PENDING_CODEX_REVIEW`**. Provisional findings can be recorded with explicit evidence level, but do not present an AI review as a formal proof or historical novelty.
5. Update existing authoritative state and scientific records as appropriate, leaving exactly one next action. If no mathematical progress, state that precisely.
6. Preserve a local checkpoint commit on the current work branch **after reviewing staged files**; commits do not mean mathematical acceptance. Synchronize the reviewed checkpoint under `docs/REPOSITORY_CONTINUITY.md`; do not apply an acceptance tag. Record the checkpoint SHA in a subsequent receipt or resolve it from Git as described there.
7. Stop at the terminal boundary or unresolved gate. An out-of-campaign successor, continuing Session Goal, scheduled run or unbounded exploration needs separate authority.

## When Codex returns

1. Confirm OpenChamber jobs stopped and working tree is stable.
2. Start from the **last accepted** checkpoint (or `lcl-v0.1.0-baseline` for the first review), not necessarily the newest commit.
3. Inspect `git log <base>..HEAD`, `git diff <base>..HEAD`, `git diff`, `git diff --cached`, `git status --short`, and untracked paths. A clean working tree does not mean no intervening changes.
4. Inspect code, actual mathematical source arguments and real original-target certificates. Cross-check the exact claimed domain and all constraints. Run relevant bounded tests or separately structured exact checks as justified.
5. Issue an **ACCEPT**, **REVISE** or **REJECT** review finding per consequential claim or change at its exact scope. Record reviewer identity, evidence level, reviewed commit and remaining proof obligation. Clear pending Codex review only to the extent actually reviewed. Record scientific acceptance only when issued by the Director. Self-review must be labeled and cannot meet an independence gate. Distinct models alone do not imply external peer review or formal checking.
6. Correct/adopt authoritative records. Preserve failures, and leave one next action. If the code or checker changes during review, that change itself needs suitable regression review.

For first review against tag: `git --no-pager log --oneline lcl-v0.1.0-baseline..HEAD` and `git --no-pager diff --stat lcl-v0.1.0-baseline..HEAD`.
