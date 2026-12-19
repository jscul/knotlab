# Literal replay of matched births

All named histories from the frozen comparison with two or four original sixes were replayed from the one-knot seed. Each binary choice uses two legal births on the same four jointly available names. A 1 is the within matching, a 0 is the across matching, and the reserved last unit always goes across. The continuation spends every living name at the end of the choices and proposes the same last pair on all branches of each size.

| Original sixes | Living names all replaced | Immediate menu after replacement | Last proposal |
| --- | ---: | --- | --- |
| 2 | 44 | Same 8,646 named pairs among 132 names on both branches | Refused at 0, pays at 1 |
| 4 | 92 | Same 34,746 named pairs, in complete parts of sizes 264, 6 and 6, on all eight branches | Refused at 000, pays at all seven other settings |

Every earlier trial paid. The last proposal at four original sixes is sensitive to each of the three choices at 000 and to one choice at each setting with one within matching. The cut at four has eight different named tables and four different missing-word totals, one per count of within matchings. The vector of exact conditional prices of the four trials also differs across all eight histories. These prices follow from the available partners at the actual successive draws. Identifying a history from those prices is an observation about the draws.

| Original sixes | Within choices | Exclusion in bits over all living words | Missing share among same-total mixed sixes |
| --- | ---: | ---: | ---: |
| 2 | 0 | 0.0280004 | 0.0772956 |
| 2 | 1 | 0.0435079 | 0.1194631 |
| 4 | 0 | 0.0002993 | 0.0017875 |
| 4 | 1 | 0.0004423 | 0.0026412 |
| 4 | 2 | 0.0006522 | 0.0038943 |
| 4 | 3 | 0.0009606 | 0.0057345 |

The bit measure is minus the base-two logarithm of the allowed fraction over all living words. The right column instead divides the exact missing count by the number of words whose intact sixes are mixed and whose total parity matches the missing words. The missing words at every main cut have odd total. The all-across cut at two has 2,820 joint D words out of 3,844 in the product of the separate D supports and 3 joint D signs out of 4. The corresponding counts at four are 13,727,760 out of 14,776,336 and 15 out of 16. With any within matching the joint D projection has the full product of the separate supports at the replayed sizes.

The first matching payment at four, offered to a name with 55 partners, has price 1/1,650 with all 60 eligible names counted, including the two separate pairs. Just before the last trial all 336 living names are eligible. The named pair has price zero at 000, 1/23,016 at each setting with one within matching, 1/33,096 with two, and 1/43,176 with three.

## Controls at two original sixes

- Changing the across partners leaves the entire named missing table equal at the cut. Reversing choice and replacement order leaves it equal for the all-across history. Reversing the read order moves the refusal to the other D, still on the last trial.
- Omitting the variable quartet lets both readings pay and leaves 108 names at the cut. Leaving X and Y intact retains 24 of the old names and keeps the baseline refusal in the all-across case.
- After full replacement, two further across payments on the first two names of the first X and Y children make the entire named missing tables of the two earlier branches equal. Either across matching does this. Two within payments leave the same named menus across the branches and preserve their difference at the final trial.
- After the first D reading, a second matched choice made solely using descendants of the actual unspent D passed the previous dependence through its across branch. The newly issued D has 30 even missing-word projections on one branch and 62 mixed projections on the other. Its further reader refuses or pays accordingly. A within choice makes the further reader pay on both branches and leaves different whole tables and draw prices.
- Before the original final trial, the two proposed payers have 11 and 5 other partners in common in the two histories. The registered birth pays only on the within history, and reading its new six pays there. A shared rival using the first proposed payer and the least-named common partner also produces a new six whose reader pays on both histories. The reader of the actual born product therefore fails this bypass control for necessary reuse.

## Reading a selected subset at four original sixes

The same six additional payments are made on all four tested histories, with a within matching on the descendants of the first and third variable units and an across matching on those of the middle unit. The four resulting cuts all have the same menu in parts of sizes 288, 6 and 6. The cuts at 000 and 010 have the same named missing-table digest and the last D trial refuses in both. The cuts at 001 and 100 retain different named table digests and the trial pays in both. In particular, the three one-switch histories had identical word counts before the six additional payments, and the common continuation distinguishes the erased switch from either retained switch.

All six additional payments are priced with full competition. The four later D readers in this subset comparison use the exact literal legality check. Pricing those later trials with complete menus exceeded the 1 GiB limit in the pilot.

## Reproduction

The program imports the committed [missing-word engine](../../DRAWN-CHOICE-20261218-001/bench/words.py) by path and checks its SHA-256. It first independently enumerates all 4,096 words after the first birth and verifies all 66 pair verdicts. Subsequent updates keep explicit living names and exact branch support for individual binary words in a canonical decision diagram. Every priced transition compares the literal update against the complete legal menu. Menus count the eligible first names and all legal partners. Each price is an exact rational under uniform eligible first name then uniform legal partner. D counts use checked transpositions within each intact issue, then count all words from their attained weights.

```sh
replay=research/NEEDED-CHOICES-20261219-001/replay
ulimit -v 1048576
python3 -B "$replay/replay.py" 2 controls
for choices in 000 001 010 011 100 101 110 111
do
    python3 -B "$replay/replay.py" 4 core --choices "$choices"
done
for choices in 000 001 010 100
do
    python3 -B "$replay/replay.py" 4 core --choices "$choices" --keep 101
done
```

The first assay at two original sixes took 0.51 seconds and 142,100 KiB peak RSS. The first assay at four took 8.10 seconds and 1,027,484 KiB. Freeing transient caches reduced the largest measured peak for the eight main four-original-six replays to 486,284 KiB. Each replay ran in a fresh process in 5.02–11.52 seconds. The [two-original-six controls](k2-controls.json) took 3.54 seconds of measured replay time and 215,428 KiB. The [main four-original-six replays](k4-core.json) include named payers, available competitors, exact draw prices, and table and menu digests.

The [subset replays](k4-keep101.json) ran in 9.34–12.41 seconds each, with peak RSS between 555,156 and 638,764 KiB. This checks one subset at four original sixes.

The finite check covers the supplied schedules and named controls. Each completing schedule has positive probability under the declared weighting. It leaves open free discovery of such schedules, linked renewal, and an all-size bound.
