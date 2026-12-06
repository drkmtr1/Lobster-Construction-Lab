# Mathematical knowledge and discovery

Follow [compact intake](CONTEXT_PROTOCOL.md) and verify the actual Owner scope first. The catalog is a partial, source-linked navigation aid. Search results and compatible terminology grant neither mathematical applicability nor execution authority.

## Discovery

- **Targeted** for minor extensions. Confirm the known sources and search for nearby capabilities, ports and scoped obstructions.
- **Exploratory** for a new construction or bottleneck. Independently search by available inputs, desired outputs, mathematical mechanism, alternate terms, restrictions, topology and competing architectures.
- **Comprehensive** at a major transition, repeated failure, stalled coverage or missing supply. Review the relevant LCL, pinned MDL, pinned Bounded Search and primary-literature portfolio, including corrections and adverse results. Start with [the source register](SOURCES.md) and [literature register](LOBSTER_LITERATURE_REGISTER.md).

Before consequential scientific work, retain a scoped discovery record in the existing task materials. Give the obligation, terms and sources searched, relevant results, applicability or rejection reasons, independently discovered dependencies, alternatives and unresolved coverage. Inspect complete primary mathematics and later dispositions before relying on a result. Retain supplier-first reassessment and the [execution protocol](RESEARCH_EXECUTION.md) for newly authorized hybrid work. Historical packets keep their own terms.

## Commands

| Command | Result |
|---|---|
| `python -m lcl capabilities` | Compact overview, at most 8,000 UTF-8 bytes |
| `python -m lcl capabilities reflected palette --input "two host" --page 1` | Ranked matches with exact source locators |
| `python -m lcl claim K-D250-ADJACENT` | Exact navigation record for a stable claim ID |
| `python -m lcl lookup "reserved names" --source` | Existing direct lookup on its declared Markdown corpus |
| `python -m lcl context --task D250` | Live state and references relevant to an investigation |
| `python -m lcl context --full` | Live state, all complete historical state archives and four ledgers |

Free terms rank by number of distinct matching words, weighted field overlap, then claim ID. All words in a facet must appear in that field. Use `--input`, `--output`, `--mechanism`, `--domain`, `--topology`, `--exclusion` or `--kind`; quote a multiword facet. Pages contain at most eight locators and report the remaining matches. For oversized output use the emitted IDs or authoritative source locators. Routine output is limited to 48,000 UTF-8 bytes. `--source` on capability and claim retrieval bypasses the stored catalog; `--out` exclusively creates an export. The default compact context does not load the catalog.

For uncurated material, broken metadata or different terminology, use raw search, for example `git grep -ni -F -e "keyword" -- research references/upstream docs handoffs`, and inspect relevant Git history or pinned sources. Invalid authoritative metadata is reported. Stored generated metadata that differs from current source-derived records is reported and bypassed. A miss never establishes absence.

The [archive crosswalk](../evidence/validation/LCL_GOVERNANCE_REV4/ARCHIVE_LOCATORS.md) identifies earlier historical STATE sources; the [workflow archive map](../evidence/validation/LCL_WORKFLOW_TRANSITION/ARCHIVE_LOCATORS.md) registers the subsequent snapshot. Indexed and direct lookup resolve the archive's relative paths from the original source directory and its recorded checkpoint. Missing trees are reported separately from missing destinations. Archive excerpts stay historical. Store common facts on their existing authoritative source and use [read-only metadata guidance](GOVERNANCE_METADATA.md) for derived views.

## Theorem-first navigation

Start from the [roadmap theorem interfaces](../research/MASTER_THEOREM_ROADMAP.md), then the existing capability facets: required input, supplied conclusion, exact domain, mechanism, dependencies and compatibility. D-numbers are provenance. A matching keyword or pair of separately feasible projections is not a proved composition. Extend an existing authoritative capability block when its accepted disposition changes; do not create a second editable theorem ledger for workflow convenience. Primary proofs retain full mathematical detail.

## Ownership and schema 1

| Record | Owns |
|---|---|
| [STATE](../STATE.md) | Current status, authority and exactly one action. Replace obsolete live text and link history. |
| [FINDINGS](../research/FINDINGS.md) | Scoped claims and accepted or provisional scientific dispositions. |
| [FAILED_HYPOTHESES](../research/FAILED_HYPOTHESES.md) | Exact refutations, adverse controls and limitations. |
| [PROOF_OBLIGATIONS](../research/PROOF_OBLIGATIONS.md) | Open, discharged, deferred and superseded duties. |
| [DECISIONS](../research/DECISIONS.md) | Consequential choices, rationale and authority. |
| Primary proofs | Complete premises, mathematics, construction and named reconstruction. |
| Evidence and handoffs | Immutable attempts, actual reviews and continuity. |
| Generated index and catalog | Navigation only. |

Each consequential future capability has one JSON object in a fenced `lcl-capability` block beside its authoritative finding, failure or obligation. This example describes a synthetic fixture.

~~~text
```lcl-capability
{
  "schema": 1, "id": "K-FIXTURE", "investigations": ["SYNTHETIC-001"],
  "kind": "exact-extractor", "status": "pending",
  "title": "Synthetic pair assembly", "aliases": ["mirror packing"],
  "mechanism": "reflected pairs", "input": "independent balanced core",
  "topology": "named two-host tree", "domain": "ordinary, exact named fixture only",
  "ports": "two old physical hosts", "resources": "both residual alphabets",
  "output": "complete named attachments", "exclusion": "no general supply claim",
  "dependencies": [], "compatibility": [],
  "primary": ["research/example.md::## Exact construction"],
  "disposition": ["research/FINDINGS.md::## Synthetic fixture"],
  "navigation": [], "supersedes": []
}
```
~~~

Use a unique stable `K-` claim ID independent of investigation IDs and graph digests. Multiple narrowly scoped claims may share one investigation ID. The overview lists the available kinds. Use `pending`, `accepted`, `conditional`, `incomplete`, `refuted`, `open`, `deferred` or `superseded` according to the cited disposition. For a refuted hypothesis state the exact restriction. A conditional claim must identify its independently supplied input. Record ordinary versus alpha restrictions, all resource and physical-interface conditions, and known exclusions explicitly.

Reference repository paths or `path::unique text on one source line`. Generation binds the resolved locators and LF SHA-256 identities. Scientific evidence retains separate raw hashes. Optional `navigation` paths support primary-source discovery. A compatibility entry has `mode`, `target` and `basis`. Use `verified` only with exact proved compatibility and premises in the basis and citations. Use `analogy` for a lead requiring further proof. Similar tags, names and outputs do not imply compatibility.

The bounded [legacy map](../research/CAPABILITY_LEGACY.json) navigates pre-convention material and does not amend its records. Future claims use the ledger convention without a parallel editable copy. Record acceptance and corrections in the affected authoritative text, then update its navigation block. Preserve earlier prose and evidence, link the old and corrected dispositions, mark the predecessor superseded as applicable and name its ID in the new block. Explicitly retain unresolved and incomplete outcomes.

## Durable checkpoint

1. Preserve complete proofs and evidence under unique identities. Update only affected authoritative records and compact live state.
   At every acceptance, status-changing publication and terminal closeout, synchronize the opening of `research/MASTER_THEOREM_ROADMAP.md` with the authoritative `STATE.md` and the actual completion and separate disposition records. Update the completed and accepted navigation locators, the current-action link and the anchored primary objective, and reconcile affected milestone prose and later disposition links. Keep evidence scope explicit and preserve prior text through anchored Git history. The roadmap does not authorize work or accept results.
2. Finalize all indexed sources, including the scoped handoff and later dispositions. Generate `python -m lcl research-index --out <vacant-file>` and `python -m lcl research-catalog --out <vacant-file>`. Review differences and replace only the generated views at their declared paths. Retain immutable evidence.
3. Run `python -m lcl research-index --check` and `python -m lcl research-catalog --check`. The index check also checks the roadmap checkpoint against explicit STATE locators. Check affected references, metadata, duplicate or ambiguous references, actual authority and disposition, context budgets and historical custody. Verify the published checkpoint and navigation on live GitHub. Schema and consistency checks do not decide mathematical correctness.
4. Record discovery and knowledge-maintenance results in the scoped handoff. Record final generated-view checks in separately linked evidence so the indexed handoff stays final. An edit to an indexed source after a check requires refreshing and rechecking its affected view. An unexplained missing mandatory record blocks complete closeout. An explicit unresolved result retains its scope. Apply this cycle when Codex accepts or revises OpenChamber work and on a separate Director disposition change. Temporary edits need no regeneration or portfolio reread.
