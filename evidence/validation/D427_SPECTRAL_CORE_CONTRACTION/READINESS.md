# D427 independent implementation readiness

I reviewed the exact source bank, fixed-frame and adaptive kernels, plus the worker/controller interfaces. The structural freeze has a separate independent review. This review binds the implementation, disposable arithmetic and executed native qualification.

| Component | SHA-256 |
|---|---|
| `tools/d427_engine.py` | `8b561055ce6ed5b71e2185bd22250c8aba6b1c8f373581bb2ffc6316e16bcb85` |
| `tools/d427_fixed.py` | `1f73c50179da6b9d1cbef4c5f97f96811960f053bf93bd0248f891487a62053d` |
| `tools/d427_inputs.py` | `66e164be76f038ea7dccc347ec1ce99992ed4870e6f065e042cac7d032deb437` |
| `tools/d427_run.py` | `2b639d2fe087fd68be32c2d004a1ec1ecd9c993361597b5041f5433faccf045d` |
| `tools/d427_worker.py` | `4c6eaae0282966892bd84f7450f5374af3057211126939862cbaeea29565f490` |
| `tools/d427_controls.py` | `48b2cd8dfcba4b3f8fa22c239752a7ffd945fa2e114ce7bc6a656e21a37be935` |

## Exactness and review corrections

- **Independent S supply.** The B and Q sweeps receive only actual topology and run before partial source DFS. They are distinguished by supplier method even when both graphs coincide. Each retained partial map passes the exact old residual-distance equality before any fixed target frame. Root normalization uses source complement and reversal of all component signs independently of the target complement used to orient the split edge. With normalized source root (a\le b/2), the (a) distances above (b-a) must be owned by B edges, justifying the source root bound. The partial distance guard requires enough remaining B labels to consume excess or already-paid root distances and enough remaining B edges to pay currently unsupported residual weights.
- **F/J.** The verifier reconstructs the actual quotient, backbone, pools and boundary owners from the named original. Top-two ownership and anchor alternatives are sound necessary tests. Component offsets retain each branch's signs up to a single reversal, and exact collision masks enforce the range, restored host occupancy and pairwise separation. The canonical F assignment fixes each named leaf's shifted distance and finishes through the degree-two exact matching kernel. J consumes the same geometry with released source owners. Its R226 projection keeps distinct physical host alternatives for one distance and extracts the exact quotas. A positive F frame can supply J existence through the same named witness. The original and quotient checkers remain unchanged.
- **A and carry.** Old/target masks are advanced from the actual retained parent and original attachment host. S-equal frames with decided J outcomes use the sealed result. For an interrupted signed-placement prefix, only strictly earlier completed sign words are considered decided. The exact interrupted orientation remains eligible. An unresolved S geometry does not spend an additional-geometry slot. The registered A boundary stops after its first exact finish at the eighth new source-feasible geometry and preserves INCOMPLETE and the cursor after a negative at that boundary. An exact historical match raises before comparison. The admitted controller authenticates the decoded freeze bytes and whole history index and passes each worker a hash-bound exclusive row.

## Executed independent disposable oracle

The separate support oracle enumerated complete literal target permutations on four fixed graphs of at most seven names. It used physical differences and direct named allocation to check both fixed lane outcomes and all absent maximum anchors. This covered elementary double-star splits, unequal hosts, a zero-pool internal split, and a terminal split with two actual backbone components. It agreed on 180 admitted frames and 308 eliminated translations, with 16 F-positive and 22 J-positive frames. The independent direct host-subset oracle agreed with R226 on all 6,090 tiny cells, including 682 positives. The synthetic interrupted-J test checked exact equality at the current orientation, successful completion, zero additional S-equal geometries and exact historical collision rejection. Every retained disposable witness was checked by its literal named source and target palettes. No registered D427 original was traversed.

The support oracle is `runs/d427-core-a927/support-independent/fixed_oracle_d427.py`, SHA-256 `4860d31963ff102a2375fc9e877ee5d3d934941486809ba07f2aaf6fb74c9c4e`.

## Readiness and scientific accounting

Each fixed frame has a nested 5M-transition and 50,000-state meter. Each fixed source shares a 100M/1M limit across its lanes. S and A use the declared 100M/2M and 150M/3M child limits, with the role cap enforced on every child activation. The native supervisor reserves 450M operations and 7M states per admitted role, debits an unsealed role conservatively, and freezes the source bank before fixed or joint target testing. It seals frame receipts separately and binds the result, source and frame digests at the role boundary. On the 154 actual roles, the conservative controller envelope is 69.8B operations including the 500M controller reservation, 1.078B state visits, 308 S maps and 1,232 additional A geometries. The role-order upper bound for S fixed frames is 11,364. The topology/rank-domain arithmetic gives at most 295,028 A configurations, with maximum 3,279 for one actual role before extra geometry screens. These are scope ceilings rather than estimates of completion before state or transition limits.

I independently read all eight executed `native-qualification-02` control receipts and verified their exact SHA-256 identities, disposable scope, expected dispositions, single-worker peak and zero-active drains. The ordinary and counter fixtures have exact recorded output bindings. Hard interruption, altered inbound input and corrupted sealed output received full role reservation debits. The native qualification record SHA-256 is `264c4d7680337532577b1d2aee178a34585f9edca0ba94352eb16cbdff066473`. [Native controls](NATIVE_CONTROLS.json)

Independent implementation review passes at these exact identities, subject to final same-byte admission readback. All computational Discovery remains provisional. [Source freeze](FROZEN_PUBLIC.json) · [Historical reconciliation](SOURCE_OVERLAP.md) · [Proof](PROOFS.md)
