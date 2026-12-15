# Independent replay of two-triple replacements

Start from ordinary groups whose missing words have one fixed total parity and mix in each group. Pay one name from each of the first two triples. Keep the six new names and the remaining ordinary groups as the continuing family. Follow all legal first and second payments in that family, including later payments among descendants of the six. For every newly refused surviving pair, test all other initial pairs in the whole starting part. Keep the names, order and issued names the same throughout the comparison. A rescue requires that the rival offers the same surviving pair both before and after the tested later payment.

The census used both incoming parities. The rows below give counts for **one** parity. The counts agree at the other parity. A watch incidence counts a named later payment sequence and a newly refused surviving pair on that sequence.

| Ordinary group sizes | Early rivals | Legal sequences at lengths 1 / 2 | New watch incidences at lengths 1 / 2 | Rescues |
| --- | ---: | ---: | ---: | ---: |
| 3, 3, 4 | 44 | 45 / 4,095 | 0 / 25,344 | 0 |
| 3, 3, 6 | 65 | 66 / 7,920 | 0 / 0 | 0 |
| 3, 3, 3, 3 | 65 | 66 / 6,084 | 828 / 52,812 | 0 |

The even fixtures give 9,203,472 comparisons across both parities, including those that stop or lose a watched name. In the four-triple fixture at depth two, 723,816 comparisons per parity retain both later payments and offer the same watch just before it is lost. The loss persists in all of them. The remaining comparisons have a missing or refused input, an already refused watch, or a missing watch. The six fixture has no new loss within this bound and therefore supplies no rescue test. An additional odd-size algebraic fixture of three triples gives 180 and 8,100 newly refused watch incidences at lengths one and two per parity. It also has zero rescues. Reachable whole parts have even size.

The replay uses literal Boolean relations and tests offers by flipping both letters. Within each surviving group the exact relation is invariant under its name permutations. This permits one representative for each successive choice of groups, including the watched pair. Each representative is weighted by the corresponding binomial or product count. The entire earlier rival set is checked under the same naming. The ordinary group tables are supplied algebraically. A separate [proof](../relay/twotriples.md) treats all finite lengths for reachable entrances of this form.

## A compatible double rival by hand

Use the even total on groups of sizes 3, 3, 4 and 6. The actual first pair is `(1,4)` and the rival `(11,12)` is a double in the otherwise unused six. Both issue `W = (17,…,22)`. In the rival, the remaining four of the doubled six must mix or `W` must be even. Keep those four mixed, so `W` can fit either parity required by the rest. Both routes next double `(7,8)` in the original four to issue `U = (23,…,28)`. At this point the remaining pair `(9,10)` must differ or `U` must be even.

The watch `(9,24)` is offered on both routes. Start with `9 = 10` and even `U`, leaving the other letters of `U` mixed. The flip makes `(9,10)` differ and makes `U` odd, preserving the total. The next payment `(23,17)` is legal in both routes by choosing `(9,10)` opposite and leaving mixed letters among the survivors of each six. Its two orientations give both values for `23`. Since `17` is outside `U`, these give both parities of `U`. The rule for `(9,10)` therefore forces that pair opposite. The same watch is refused on each route. This explicit example checks a rival that changes the early mixing condition, survives both later payments and fails to rescue the watched permission.

## Replay

```bash
ulimit -v 524288
/usr/bin/time -f '%e s, %M KiB' timeout 30s python3 -B research/CROSSED-RETURN-20261214-001/physical/triples.py --pilot 2
/usr/bin/time -f '%e s, %M KiB' timeout 30s python3 -B research/CROSSED-RETURN-20261214-001/physical/triples.py
```

The two-class pilot took 0.07 seconds and 19,800 KiB. The full census took 0.33 seconds and 27,088 KiB. The output records each failure class separately and a named representative where present.
