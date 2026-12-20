# What survives a second successful product

Each of the four histories was rebuilt from the seed through the [closed A cut](../replayA/report.md), with the same named payments, prices and literal table factors as in its saved trace. The two continuations below start on separate copies of that cut. They both spend the actual F issued there.

## Copy and Clear on F

All eight routes pay through the same G, names 315–320, on the same pair 271 and 272. The projected literal words on G and the old fours give the following results.

| Treatment on F | Odd reader on G | G1 with an old mark (i) | B3 with an old mark (i), leaving G untouched |
| --- | --- | --- | --- |
| Copy | Pays if at least one old choice was within | Pays exactly when (i) was within | Pays exactly when (i) was within |
| Clear | Refuses in every setting | Refuses in every setting | Pays exactly when (i) was within |

The two marks of each old unit, in its surviving L and M fours, give the same verdict. B3 is the first surviving B name from the new Copy/Clear preparation. X3 gives the same bypass as B3. On Clear the whole table factors across the separate even G, while its companions still give the earlier answers. On Copy, the final odd-reader pair has price 1/6,954 with one old within choice and 1/7,866 with both. The direct G-to-mark prices are 1/5,292 and 1/6,156, respectively, with all 216 eligible names counted.

## A new choice made from F

The alternative continuation doubles F into three siblings. It makes three crosses of the first two siblings, uses the first crossing issue for the new matched selector, and reads its D, X and Y odd. It also reads the other two crossing issues odd. All 32 payments through the fourth cross pay in each of the eight old-and-new settings. The new product (F') is always 453–458 from the common pair 270 and 276. The third sibling C, names 279–284, remains intact.

Let (e_i) equal one plus the sum of the two signs of the surviving fours of selector (i), with sums modulo two. Each across setting forces (e_i=0), and each within setting permits either value. At the new cut the exact projected words obey

[
h=e_1+e_2,qquad cleq h,qquad f'=h+c+e_3 .
]

The inequality compares actual bits. Each projected group is mixed, and its support includes every word counted by those rules.

| Actual continuation from the new cut | Answer across all eight settings |
| --- | --- |
| (F') with either mark of unit (i) | Whether (i) was within, for all three units |
| Read (F') odd | Whether any of the three choices was within |
| C with either old mark (i) | Whether that old choice was within |
| C with either new mark | Whether the new choice and at least one old choice were within |
| Read C odd, or pay (F') with C | Whether at least one old choice was within |

The separate readings of the three marks all use the same actual paid (F'), on separate copies of its cut. In the new-only setting 001, the (F')-to-new-mark pair has price 1/2,002 and the final odd-reader pair costs 1/4,000. C refuses both tests there. Excluding (F') from the immediate menu gives identical named offers in 000 and 001. In 111, every one of the six tested (F')-to-mark pairs has price 1/5,390 with 308 eligible names. The sibling tests exhibit a direct bypass for any old mark and a conditional bypass for the new one.

## Reproduction

```sh
check=research/KEEP-BOTH-20261219-001/replayC
ulimit -v 1048576
for bits in 00 01 10 11
do
    python3 -B "$check/run.py" gates --case "$bits"
done
for bits in 000 001 010 011 100 101 110 111
do
    python3 -B "$check/run.py" return --case "$bits"
done
```

The exact named factor engine checks each separated factor by projection and multiplication of actual word counts. Each price is uniform over eligible first names and their legal partners, including every detached part. The first serial pilot caught an implementation that recorded the odd readers on copies of the state. The corrected runs apply the readings in order on one state and check the resulting live names and draw receipts. The [Copy/Clear pilot](gates-pilot.json) and [serial pilot](return-pilot.json) took 0.26 seconds each and at most 68,876 KiB, projecting a few seconds for the separate capped runs. The [eight gate routes](gates.json) and [eight serial routes](returns.json) finished in at most 0.25 seconds per process. The evidence covers these prescribed histories and the named bypasses above.
