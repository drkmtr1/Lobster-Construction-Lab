# D394 independent implementation readiness

**PASS** on the final exact conditional implementation. The separate reviewer checked 21 source and 131 runtime identities totaling 10,217,507 bytes with no mismatch. The unchanged original checker Git is `d008f35f0843e1a5c770db3e7f42ed7d987360d7`. Roster, runtime, protected checker and controller are unchanged from the held freeze. The affected source and fixed controls correct only prior-scope errors in partial cursor custody. The actual stop preserves distinct cuts (2,4), full word (0,1,1,2), tiling prefix (1,1), one literal matching receipt, used mask 1 and remaining quota (3). The final exact SHA-bound controls gained four specific interrupted-cursor regressions and all 28 checks passed. Both negative-release paths and actual positive/partial denial boundaries, native watchdog drain, combined I/O preflight and literal witness checking were reviewed. [Recovery](RECOVERY.md) · [Resource plan](ACCOUNT_PLAN.md)

| File | SHA-256 |
|---|---|
| SOURCE_FREEZE.json | `c58f261ece8ed4856308988378d77d068c79d4fb7f41a099af5fbd080b78194c` |
| CONTROL_RECEIPT.json | `4e7e743388b3ce8bbb4871c8e4d687fe05f2bbec2f16d498f83c6ad805fbba5e` |
| STOP_RECEIPT.json | `b13622d236379e1e3e9fdbb0577ec91d451373ec1a2b8b41848459a811bf4370` |
| worker394.py | `5c1d825985bb98a9b6929ea9bbfc44a7650ce9f719d934aafc8b5d47d6b32ecb` |
| fiber394.py | `198ab3c8d7a884b2f1513bc752dbab422474f618a30928f77d2499c719b17c5b` |
| controls394.py | `ba9b88613ed28876aad87275267eb9acc8bb885c214fd0771e79c933dff29c6e` |

The final independent hash interval was 0.187562 wall seconds and 0.1875 CPU seconds, with 45,330,432 bytes PowerShell peak paged memory. Earlier held interval was 0.281366 wall seconds, 0.234375 CPU seconds and 45,895,680 peak paged bytes. The reviewer ran no registered candidate or fixed control. This PASS concerns implementation readiness for the declared PROVISIONAL comparison only.
