# D378 symbolic derivations on three exact retained records

Only B-Q7 recipe 2 offset 2,847,066, B-Q8a recipe 2 offset 7,428,516 and C-Q10b recipe 0 offset 31,603 were selected. Their lineages, exact frame identities and compact source SHA are in [PRIMARY_SOURCES.json](PRIMARY_SOURCES.json). The compact records remain **PROVISIONAL** at their original Discovery status. The proofs below establish separate exact symbolic facts about the specified named frames. No coefficient count program, research sweep or raw Discovery archive reader was run.

## B. Interior growth on the dispersed three-branch original

Use actual spine p0–p1–p2–p3–p4 with b1,b2,b3 attached at p1,p2,p3 respectively, and v₀=l:p4:0. The B-Q7 old residual is (R,D,q*) in the issue. At p=2 the only B vertices below the cut are v₀ at 0 and p3 at 1. Their actual crossed edges are

| Crossed edge | Old difference |
|---|---:|
| p2–p3 | 11 |
| b3–p3 | 12 |
| p3–p4 | 13 |
| v₀–p4 | 14 |

Thus d=11 and m=14. The old B differences off the cut are 2,4,9,10, so the stated D is exactly the complement. All old rows lie at 4 or above, all positive residual hosts lie at 2 or above, and U=p2 has coordinate 12=p+d−1. Among old positive residual hosts and U the extrema are 2 and 13, while R has extremes 4 and 11. The maximum old distance is max(11−2,13−4)=9<11. The offsets at (b1,b2,b3,p0) are (−5,−10,1,−7). The only positive non-U offset has physical capacity one, so the negative terms cannot cancel it unless every non-U load vanishes. The new band is wholly forced at p2 and the full fiber count is constant for all L.

For the old allocation write each option as host/difference. Quota-zero hosts are omitted.

| Old label | Literal eligible choices in D |
|---:|---|
| 4 | b1/3, p0/1 |
| 6 | b1/1, b3/7, p0/1 |
| 8 | b1/1, b2/6, b3/5, p0/3 |
| 9 | b2/7 |
| 10 | b1/3, b2/8, b3/3, p0/5 |
| 11 | p0/6 |

Rows 9 and 11 force b2/7 and p0/6, exhausting p0. Row 4 gives b1/3 and row 6 gives b1/1 because 7 is spent. Row 8 must then use b3/5, and row 10 uses b2/8. This realizes both exact alphabets and physical quotas, with label 0 assigned to actual v₀. Thus N₀=1. For any L≥0, shift each old free label and each affected core coordinate, preserve every old pendant incidence/name, and assign the new labels 2,…,1+L to the L pendants at p2 in the chosen name order. Their weights are 11+L−1,…,11. This proves full N_L=A_L=1 on these independently specified stretched frames.

Independence for the given original follows from a direct physical template. Recognize the five-spine, three one-branch incidence pattern with the ordered actual quotas (1,0,L,0,1,2,2,1) on (p0,p1,p2,p3,p4,b1,b2,b3). Give the actual p4 pendant the designated name v₀, and delete only the L actual pendants at p2. Apply D290 on B=C+v₀ starting at v₀ then p4,p3,p2,p1,p0. The raw rank order in compact host order is (5,2,7,4,3,6,1,8), and the independently specified width template (0,0,0,1,1,4,0,0) produces the old h. This construction uses no target answer, then applies the cut theorem. The old actual core remains unchanged by deletion. At L=1 it gives the B-Q8a extra receipt (2,11,p2), h and bands in the compact record; its old W pair and its four auxiliary receipts translate by one. The L=0 and L=1 computational results remain PROVISIONAL. The symbolic theorem yields other L by proof, without presuming a strict ordinary-union expansion.

There is a repeatability limit even in this tractable example. After L>0, b3 has positive offset +1, so distance from new label p=2 to shifted b3 is d+L, the new minimum crossed threshold. It fails the strict separation guard for another application to that already grown frame. The theorem from the **fixed original seed** handles all L directly. It does not establish unrestricted successive insertions.

## C. Partial-band exchange at the heterogeneous average-two frame

The actual C-Q10b core spine is p0–p1–p2–p3 with b1 at p1. v₀=l:p0:0 uses zero, p0=14 is its actual host, and the four core differences are 12,13,3,2 in edge order b1p1,p0p1,p1p2,p2p3. The complement after weight 14 is therefore the stated D. At post-debit h, b1=13 and p0=14 are above all nine free labels and occupy four slots. The other hosts p1=1,p2=4,p3=2 occupy five slots. The only exception to the lower-host sign is label 3 at p2=4. Let ε indicate this receipt, and let S_H be the sum of the four labels assigned to high hosts. The residual free-label sum is 71. The high coordinate-quota sum is 3·13+14=53 and the low one is 1+2·4+2·2=13. Summing literal weights gives
```text
61 = 71 + 53 − 13 − 2 S_H + 2 ε = 111 − 2 S_H + 2 ε.
S_H = 25 + ε.
```

Label 3 can only use high hosts, p2 at weight 1 or p3 at weight 1. At p3, ε=0 but the smallest four possible high labels sum to 5+6+7+8=26. At p2, ε=1, hence the high set is exactly {5,6,7,8}. Receiving any of 6,7,8 at p0 would duplicate the weight of its immediate predecessor at b1. Thus p0 must take 5, and high weights are {5,6,7,9}. Weight 4 then remains mandatory for the low labels 9,10,11,12, all of whose eligible low differences are at least 5. This case is impossible.

Thus label 3 is high and the other three high labels sum to 22. Label 12 cannot be among them, since even 5+6+12=23. Weight 1 can now come only from 5 at p2: label 3 is high, label 12 cannot be high, and all other row/host options of distance 1 are absent. The remaining three high labels therefore lie in {6,…,11}; the minimum triple has sum 21 and the only increase of one is {6,7,9}. The four high labels are {3,6,7,9}.

| Recipient of sole remaining p0 slot | Exact consequence after debit of x5→p2/1 |
|---:|---|
| 3 | Remaining required low weights are {5,8,9,10}. Row 8 has low differences 7,4,6, none available. |
| 6 | Remaining low weights are {5,7,9,11}. Row 8 must take p1/7. Then row 10 has only its p1/9 option, with p1 already spent. |
| 7 | Weight 14−7=7 duplicates 13−6=7 at b1. |
| 9 | Remaining low weights are {4,8,9,11}. Row 8 forces p2/4, completing p2. Row 12 then forces p1/11; rows 10,11 use p3/8 and p3/9. |

The unique pools are b1←{3,6,7}, p0←{9} after its forced named zero, p1←{12}, p2←{5,8}, and p3←{10,11}. The row weights on increasing R are (10,1,7,6,4,5,8,9,11), exactly D. This hand proof independently gives N=A=1 on these coordinates. In the nested band convention the singleton x3 has own weight 1, and the other eight rows have weights 4,…,11. Only x3→b1/10 and x5→p2/1 cross. Their actual hosts differ, and the exchanged bands have sizes one and eight. The other seven rows use their own band. This is a genuine partial-band mechanism outside both registered W and O, with no arbitrary claim about the architecture.

For exact independent construction on this given core, select the endpoint p0 and name one of its original pendants v₀. The D290 base along v₀,p0,p1,p2,p3 gives raw rank order (4,5,1,3,2) in compact host order; its fixed widths (0,0,1,8,0) give the specified h without reference to a completed original. From this independent named source the endpoint cut p=1,d=14,U=p0 supplies count-preserving growth of the p0 quota while all other original quotas remain fixed. This endpoint example differs from B's genuinely interior cut. The two examples motivate general moment and cut selection rather than substitute for it. [General proofs](PROOFS.md) · [Given-original development and exact limitations](SUPPLY.md)
