# One paid six mediates separate matched answers

The literal replay starts from the seed's first birth and three direct crosses of its two remaining sixes. It tests the first two crossing issues, with an odd reader on the unused third, and then all three crossing issues. All four settings at two selectors and all eight at three complete every prescribed reader and issue F on the same original pair, names 6 and 12. F has names 261–266 in the two-selector replay and 339–344 in the three-selector replay.

At the cut after F, each selector leaves two mixed fours with signs 01 or 10. A within choice adds 00 for that selector alone. F is even or odd according to the parity of the number of selectors using 00 in that word. The literal projections give exactly the predicted actual words, including every mixed word of each recorded sign and excluding both constants in each mixed group.

| Question at the same cut on separate copies | Exact result at two and three selectors |
| --- | --- |
| Pay F1 with the first name of either surviving four of selector i | Pays exactly when i was within |
| Pay a pair between different selectors | Pays exactly when both were within |
| Read F odd through its own four-payment reader | Pays exactly when some selector was within |

The two or three separate verdicts are therefore jointly recoverable through the same paid F, while a reader confined to F alone obtains the disjunction. Spending successive distinct F names on successive selectors completes in both tested orders when all choices are within. In mixed cases the scheduled sequence reaches a refusal at the first across selector it tries.

## Full replacement

The marked cut is immediately after all matchings, before issuing D on each remaining original input pair. All X, Y and D odd readers run after that cut, along with the unused issue's reader when present. The fourth cross and the two payments on the original opposed pairs spend the remaining original A and B names. Two doubles on each surviving L and M four spend their last marked names. The marked sets have 56 and 72 names, respectively. Every marked name is spent in every branch and the same F is available at the resulting cut.

Each former four's two children support 00, 01 or 10 according to its old sign. The child signs sum to the old sign and never give 11. Either child of either former four meets F exactly when that selector was within. The pairwise conjunction and the F-reader disjunction both retain their truth tables. The same successive probes on one history also complete after replacement at the all-within settings. Reversing the X, Y and D reading order in both two-selector units leaves the observed words and verdicts equal in all four settings.

## Companion controls

Before F is issued, the tested names remaining in A or B can already meet a chosen selector exactly when that selector was within. The result therefore concerns the aligned cut after F and its continuation through replacement. After that cut, excluding F from the menu leaves the same named offers at all-across and at each singleton-within setting. The projected companion words still differ. At two selectors an exact check of positive sequences of length two gave identical second menus as well. It checked six legal first-payment types per comparison before replacement and twenty afterward, with every named realization covered by verified exchanges within each group. Companion factors outside the selectors are identical and independent of the core. Between two within selectors, a direct companion pair does pay. The finite companion checks cover these menus and two-payment lists.

## Prices and counts

All readers and probes count every separated spectator. At two selectors the eligible roster is 180 at F and 220 after replacement. At three selectors it is 232 and 288, respectively. In the two-selector all-within history after replacement, F and the tested child have 53 partners each. Their named price is (2/(220·53)=1/5830). Counting only their own 54-name part would give (1/1431). The positive final F-reader prices over two selectors are 1/2400 or 1/3168 before replacement and 1/4756 or 1/7540 afterward. Over three selectors they range from 1/3050 to 1/5002 before replacement and 1/6150 to 1/13350 afterward. The records also price the common fourth birth and every earlier paid prefix.

The check counts missing words separately from sign rows. For instance, at two selectors with all choices across, the core after F has 276,480 missing words and four sign rows. Its deficit relative to all mixed core words at the same total is 2.10678 bits, versus exactly two bits on equally weighted sign lists. Including the spectator groups in a single whole-table reference gives 9.10680 bits. After replacement the corresponding deficits are 4.23953, 4, and 13.33414 bits. The other settings and the three-selector counts are in the records.

## Reproduction

The checker retains actual names and uses the committed literal update inside each factor. When a factor separates, it measures each exact projection, verifies the product of their sizes against the whole missing table, and checks that each extracted table equals its projection. The full, unfactored replay through the matched cut also agrees on every price and the exact extracted tables in all four two-selector settings.

```sh
check=research/KEEP-BOTH-20261219-001/replayA
ulimit -v 1048576
python3 -B "$check/run.py" 2 --case 11 --audit-prefix
python3 -B "$check/run.py" 3 --case 111
python3 -B "$check/run.py" 2 --two-step-companions --audit-prefix
python3 -B "$check/run.py" 2 --reverse-readers
for bits in 000 001 010 011 100 101 110 111
do
    python3 -B "$check/run.py" 3 --case "$bits"
done
```

The audited two-selector pilot took about 0.3 seconds. The all-within three-selector scaling run took under two seconds at about 141,000 KiB, projecting under 17 seconds for the separate capped processes. The recorded three-selector cases finished in 0.24–1.67 seconds each. The [two-selector](m2.json), [reversed reader order](reverse.json), and [three-selector](m3.json) records give the exact named traces and weights. These are finite prescribed preparations and continuations.
