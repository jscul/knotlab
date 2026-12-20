# Delayed exchanges on reached named tables

All sixteen proper-cross comparisons ended at the same literal missing table on the same names. Each construction started from one eight. I tried either original payer held fixed and either ordering of the two donors. The two donor groups had no names used during any gap. The immediate word counts after the first draw differed in all sixteen trials. After the closing exchange, the complete menus agreed, and one more specified payment in each history had the same price and gave the same table. [Registration](../delay.md)

| First payment | Intervening paid list | Closing check |
| --- | --- | --- |
| Two ordinary mixed fives | Spent all six names of F, then used its first child with a source companion | Identical words in all four orientations |
| Ordinary triple to mixed five | Spent the released pair or its counterpart, then used two slots of its issue | Identical words in all four orientations |
| Guarded six to ordinary four | Used F with a guard companion, then paid its child with another old guarded name | Identical words in all four orientations |
| Guard remainder to ordinary four | The same two uses through the guard | Identical words in all four orientations |

In the mixed-five comparison, the first cuts had 840,821,184 and 871,819,200 missing words. The common final cut had 442,535,425,920,000. In the opposed-pair gap, holding the triple payer fixed preserved the separated pair and gave ordered price 1/32 in both histories. Holding the other payer fixed gave 1/32 on the actual branch and 1/992 on the exchanged branch, where those two names were still in the 32-name continuing part. The closing payment still cost 1/1,160 in both. For the guarded remainder with the ordinary payer fixed, the closing ordered prices were 1/2,160 and 1/2,256. These prices include every eligible name in the whole state and hold in either payer order for the specified pair.

## Where the exchange fails

All four triple-double controls refused the exchanged closing payment. Its displaced original payer belonged to a separate opposed pair, leaving the ordinary donor without that partner. The actual closing payment and the common use of F in the gap paid. For a double on an ordinary four, both histories paid through closure in all four controls. Their missing tables differed. The exchanged table was strictly contained in the actual one, with 108,105,580,800 words in the intersection out of 160,414,732,800 on the actual branch. These failures separate a crossing of distinct conditions from a double inside one condition.

The pilot took 0.06 seconds at 23,372 KiB, projecting under two seconds for the 24 trials. The full process took 0.19 seconds at 40,748 KiB under a 1 GiB cap. The replays are only specified finite histories. They check literal equality after paid gaps, including a gap through a separated pair and its child. The waiting time for unrestricted growth to supply the comparison is a separate question. [Named histories, counts and prices](results.json.gz)

```sh
check=research/COLLECTIVE-RENEWAL-20261219-001/checkF
ulimit -v 1048576
python3 -B "$check/check.py" --pilot
python3 -B "$check/check.py"
```
