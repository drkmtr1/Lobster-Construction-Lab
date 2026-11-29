# First post-attempt audit invocation

The first independent read-only audit exited 1 in the named restoration control. Its exact source is retained as `AUDIT_001_FAILED_SOURCE.txt`, SHA-256 `809b5465270cb341d144005f9022c0b4431e86c7bca85992610280b0acb0fad5`. The terminal and archive had already been published. No scientific source, raw file or terminal was changed and no checker was invoked by the audit.

```text
  File "C:\Users\Will\Projects\Lobster_Construction_Lab\evidence\validation\D253_SIZE_SIX_CAP\audit_archive.py", line 227, in main
    edges,num_rows=variant(t,stage,result,q,(unit,wide)[stage])
  File "C:\Users\Will\Projects\Lobster_Construction_Lab\evidence\validation\D253_SIZE_SIX_CAP\audit_archive.py", line 146, in variant
    check(diff0==diff1[::-1] and sorted(diff0)==[3,m-h+1],"literal outside exchange")
TypeError: unsupported operand type(s) for -: 'int' and 'str'
```

The restoration loop reused the local name `h` for an incoming host. This overwrote the numerical multiplicity parameter read by the exterior exchange assertion. Inspection of adjacent loops found their host slots used distinct locals or comprehension scope. Rename the restoration loop variable to `host`. The unchanged P1 and P3 original/reversal records reproduce the failing branch and are included in the corrected audit, with the same size and spectra requirements. Conservatively debit the entire failed audit reservation (150 CPU seconds, 240 wall seconds, 240 MiB input and five million events), plus up to 7,896 arithmetic named evaluations. This is the one bounded defect repair, confined to the post-attempt audit. No scientific rerun was attempted.
