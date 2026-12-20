# A matched choice changes which issue separates

One birth and three crossings from the seed give two mixed triples and three mixed sixes in one part. Use one triple A and one six C, with the other triple held in reserve. The two histories spend the same four names.

| Matching | First issue X | Second issue Y | Issue that can meet the reserve |
| --- | --- | --- | --- |
| Within first | A1 with A2 | A3 with C1 | Y |
| Across first | A1 with C1 | A3 with A2 | X |

In both histories the within-A birth is a separate mixed even six. The other issue meets the same continuing collection of 26 names. The actual tables equal the product of the mixed groups at the measured total in each part. Swapping X and Y maps the whole table while fixing the surviving common names. The paid named pair with the reserve has conditional price 1/400 in both histories.

With one overall total and the same mixed groups, the table has 643,485,600 missing words out of a reference of 1,329,870,240. The survival ratio is exactly 15/31, an expense of 1.0473057 bits. With two independently matched triples, the four histories have a continuing part of 40 and two separate sixes, and the reserve identifies both memberships. The survival ratio is ((15/31)^2). Charging each measured total and group within each named part leaves zero further deficit at both sizes.

The single-payment omissions identify the separation. Retaining only the within payment releases a mixed even six. Retaining only the across payment leaves an opposed pair from A and keeps its newly issued six open in the continuing part. One representative later split also leaves an opposed pair whose two missing words exhaust the mixed-pair reference.

## The same named suffix changes the next free draw

After each matching, double on X and cross a further X name with its new issue. Double twice on Y. The two resulting parts have sizes 14 and 34 in both histories. All 91 potential pairs of the 14-name part pay, and the replay enumerates their actual successor parts.

| Initial matching | Part of 14 descends from | Splits of that part into 2 and 16 | Chance given a draw in that part | Chance on the next whole-system draw |
| --- | --- | ---: | ---: | ---: |
| Within first | X | 33 of 91 | 33/91 | 11/104 |
| Across first | Y | 36 of 91 | 36/91 | 3/26 |

The first-name draw chooses the 14-name part with chance (14/48). A draw in the continuing part keeps the untouched part of 14, which rules out the target anonymous size profile ((2,16,34)). The event prices therefore include all competing draws.

The continuing part also differs in its actual word count after the detached factor is projected away. The double-and-cross suffix has 5,580 and 7,440 local words at the two entering signs. Two doubles give 5,640 and 7,688. The full continuing parts have 4,610,954,880 missing words in the within-first arm, which retains the two doubles, and 4,504,399,200 in the across-first arm. A post-score control follows the issue swap when assigning the suffix to the across-first arm. It reproduces all split counts and both continuing local counts of the within-first arm. The free-draw difference is measured after the prescribed named suffix.

## The six-slot matching at its earlier cut

Starting on the independently released even six, replaying the previous Copy and Clear treatments through X, Y and Z gives parts of sizes 10 and 20 among their descendants, in addition to the unrelated 24 and 2. Within the descendants there are 432 and 376,704 missing words, respectively, with every mixed word present at the part's measured total. The local overall-total reference gives ratio (23328/46873), or 1.0066945 bits. A fixed surviving B name meets Y only in Copy and X only in Clear, at conditional price 1/532. Exchanging the indicated remainders and issues is an exact renaming of these matched cuts.

## Reproduction

```sh
check=research/PRODUCT-REUSE-20261219-001/separate_checks
ulimit -v 1048576
python3 -B "$check/run.py" 1 --pilot
python3 -B "$check/run.py" 1
python3 -B "$check/run.py" 2
```

The [pilot](pilot.json) took 0.06 seconds and 25,344 KiB peak RSS. Scaling its five successor trials to the full menu gave an estimate under four seconds for these runs. The [one-choice replay and successor census](m1.json) took 0.40 seconds and 90,036 KiB, and the [two-choice comparison](m2.json) took 0.07 seconds and 26,112 KiB. Every priced transition uses the full legal menu. When checking factorization, the program independently projects the literal missing-word table onto each menu part and checks that the product of the projection counts equals the full missing count.
