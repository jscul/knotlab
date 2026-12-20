# One paid trace with eight different rank masks

Three reached records supplied all eight joint settings on the same 144-name ready roster. Each of eight backup-rank masks then ran the same twelve actual payments. All 64 redrawn paths paid through those twelve draws, including one common outside payment. The literal tables were queried with the same first name and candidate order transported by the current name correspondence. Each differing partner exchanged exactly one surviving label, and newborns were matched by slot. The receipts checked all 266 survivor exchanges. [Registered comparison](../dependence.md)

The actual first collection paid (81, 159). With record 1 changed and its backup rank unmasked, the same first paid its rival counterpart of 147, the auxiliary q. The surviving actual label 147 then corresponded to rival slot 159 in the separate X six. Swapping the ranks of 147 and the clean backup 135 kept the actual pair (81, 159) and kept the counterpart of 147 in the continuing part. The other two collections passed the same check. A later collection left an earlier displacement in place.

The next payment using q issued F, names 237–242. The actual F payment (237, 42) issued G, names 243–248. With ranks unmasked, this specified pair was feasible only with all three records kept. Every setting where that pair refused still issued G with a legal alternate partner. The actual ordered payment cost 1/20,828 at 164 eligible names. In the record-1-only changed setting with the ranks unmasked, the alternative (237, 162) had ordered marginal price 1/1,476. These are prices in the respective histories. Each rank mask swaps only the two candidates after the actual accepted partner at the selected collection steps.

| Backup-rank mask | Changed settings in which the specified F payment works |
| ---: | --- |
| 0 | 0 |
| 1 | 0, 1 |
| 2 | 0, 2 |
| 3 | 0, 1, 2, 3 |
| 4 | 0, 4 |
| 5 | 0, 1, 4, 5 |
| 6 | 0, 2, 4, 6 |
| 7 | All eight |

Bits 1, 2 and 4 refer to records 1, 2 and 3. A rank mask removes exactly its selected records from the conjunction. A changed setting changes exactly its selected founding records. The q-to-reference trial already gave the same truth table one draw before F was born.

## Reuse and controls

Three common payments spent the last five F names in every history. G still gave the same truth table with the untouched reference after that cleanup and again after refreshing the three records. Each corresponding spare paid in every setting. Its newly issued six met the reference precisely when its own record was kept, under every rank mask. The check replaces all F names. Other names from the original records can survive.

With the ranks unmasked, none of the 7,519 actual offers avoiding F before its use failed in all three single changes. A longer F-free list paying the three spares with distinct outsiders still gave the conjunction. On separate copies starting at the ready cut, three common internal doubles also paid in all settings. A trial using two of their newborns depended exactly on those two records.

The one-record pilot finished in 0.16 seconds at 40,092 KiB. The three-record single-mask pilot took 0.88 seconds at 103,984 KiB, projecting seconds for all eight masks. The full process took 2.91 seconds at 160,792 KiB under a 1 GiB cap. This replay verifies one selected finite ordered history. The review addresses its occurrence under unrestricted draws. [Exact receipts](results.json.gz) · [Independent review](../reviewD/report.md)

```sh
check=research/COLLECTIVE-RENEWAL-20261219-001/checkD
ulimit -v 1048576
python3 -B "$check/replay.py" --records 1
python3 -B "$check/replay.py" --records 3 --mask 0
python3 -B "$check/replay.py"
```

## Four-draw replacement and a further paid use of G

The second replay reserved five fresh donor sixes on a larger, 204-name ready roster. It checked all 64 paths again. Within this replay, every rank mask has the same fourteen actual payments and the same actual prices. The twelve-draw replay above and its original receipts remain a separate comparison. [Four-draw derivation](../reviewD/report.md#all-successful-redraws)

| Remaining F service | Actual physical pair | Physical pair when only record 1 changes and ranks are unmasked |
| --- | --- | --- |
| F2 issues T | (328, 207) | (328, 329) |
| F4 issues U | (330, 225) | (330, 331) |
| F6 issues V | (332, 243) | (332, 339) |
| The surviving actual F3 pays | (329, 331) | (207, 231) |

After the first three rows, the active histories have an independently opposed F3–F5 pair. On the separate histories all physical F names are already gone, and those two surviving actual labels correspond to the old donors 207 and 225. The fourth payment consumes the last physical F names on the active histories while keeping every G name live on all histories. At 240 eligible names its ordered marginal prices were 1/240 for the forced actual pair and 1/45,360 for the indicated alternate.

The next actual draw paid G1 with the clean outsider (333, 237). That specified pair passed exactly when every unmasked record was kept. Every other history paid G1 with its sibling (333, 334). The ordered marginal prices on the actual and first-changed unmasked histories were 1/48,556 and 1/4,636, respectively, with all 244 names included. G’s new issue retained the same permission to meet the untouched reference. It still did so after the spare refreshes, which again gave the three separate answers under every rank mask.

T2 paid with the untouched reference on separate copies made before using G, exactly in the settings that permit the specified G draw. The same test worked with T2 after the G draw and after the refreshes, so the further use of G had a live bypass. The literal replay verifies these named payments and comparisons. Recurrence and frequency require the separate process argument. [Four-draw receipts](four_draws.json.gz)

The one-record pilot took 0.41 seconds at 67,880 KiB. The three-record single-mask pilot took 1.48 seconds at 141,980 KiB, projecting about twelve seconds for eight masks. The full replay took 6.60 seconds at 229,484 KiB under the 1 GiB cap.

```sh
check=research/COLLECTIVE-RENEWAL-20261219-001/checkD
ulimit -v 1048576
python3 -B "$check/four_draws.py" --records 1
python3 -B "$check/four_draws.py" --mask 0
python3 -B "$check/four_draws.py"
```
