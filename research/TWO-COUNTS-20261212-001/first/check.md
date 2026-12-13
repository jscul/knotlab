# Exact updates in the three second-birth controls

The two measurements determine the next measured update on the three tested patterns. Every allowed correspondence of the marked input measurements gives the same two new measurements on the same survivor names. This finite comparison includes proposals in the unchanged components. [Frozen instrument](../instrument.md)

## Physical test and exact counts

Take the least offered pair at each of the six opening steps of the preceding preference. This releases the mixed-even six `39–44`. Spend `(39,40)`. The four surviving names and the new six each admit all their own transpositions. There are 6 second pairs within the four, 15 within the six and 24 between them. The checker makes one representative of each class. At the following cut there are 40 available names in components of sizes 2, 14 and 24. The short comparison includes all legal pairs on these names. [Opening preference](../../READ-THE-NEXT-SIX-20261212-001/policy/proof.md)

| Second birth | Next pairs within the active 14 | Next pairs in unchanged components | Literal next trials |
| --- | ---: | ---: | ---: |
| Within the four | 91 | 277 | 17 |
| Within the six | 91 | 277 | 17 |
| Between the four and six | 91 | 277 | 17 |

The 51 literal trials all pass K1–K3. Each represents an orbit under transpositions with $d=0$. Zero loss under a transposition means that the whole missing list is invariant, so the same relabelling carries the trial and the resulting relation to all other paid pairs in that orbit. This covers 1,104 named next trials. The physical checker conjoins the eight-name knot and forgets the actual paid names. It also checks a raw projection on the first resulting record in each row.

The normalized counts come from the full missing list. For a pair, let $A$ and $B$ be the sets of exterior words supporting `01` and `10`. Then $u=(|A|+|B|)/|H|$ and $d=(|A|+|B|-2|A\cap B|)/|H|$. To reuse counts across independent components, the script verifies their product equals the whole missing relation. It checks fixed parity and complementation in each component. Across components the two letters disagree in half the words, and exchanging two unequal letters violates both component parities, so both measurements are $1/2$. The implementation uses exact fractions throughout. [Code](check.py) · [Receipts](results.json)

## One matching for all survivors

The matcher receives only the two named matrices and the paid pair. It groups names whose transposition preserves the entire weighted matrix. The complete weighted graph on those classes retains class size, the within-class value and every between-class value. Any matrix isomorphism maps whole classes. It preserves the paid mark precisely when it matches the number of paid names in each class. Enumeration of the quotient graph therefore retains both identical unchanged parts and all within-pattern symmetries.

For each marked quotient map, the checker compares the two entire updated matrices using one lift on all survivors. Within a class with $r$ survivors, any lift differs by a permutation of those $r$ names. The checker tests a generating set of transpositions on the actual updated measurements for every such class, and separately verifies that the six fresh names are interchangeable. There were 1,534 survivor generators and 1,632 representative marked quotient maps. All checks passed. The 96 unmarked quotient maps are within patterns. No two different second-birth patterns have equal complete measurements in this comparison.

Counting across ordered pairs of covered marked records, the receipts cover 1,014,384 named marked quotient maps and 14,272,893,597,568,204,800,000 full input permutations. Each quotient map counts $\prod_C |C\setminus I|!\,|C\cap I|!$ input lifts for paid pair $I$. The receipt also counts the lifts on surviving names alone.

## The 41-birth control

Replay the 41 prescribed births from the earlier example. At 172 available names, the full $d$ matrix has a marked alignment from paid pair `(8,14)` to `(219,220)`. The two pairs have $d=0$. Their $u$ values are $1/2$ and $8/15$, an exact gap of $1/30$ on the paid pair, so the alignment fails the second measurement. Both comparison births are legal. Under the same survivor correspondence, the post-birth exchange value of `(20,255)` is $1/62$ and that of its image `(221,255)` is $1/12$.

The three corresponding follow-up trials all succeed in all six orders after spending the odd pair. After spending the mixed-even pair, both early writes succeed and the third fails in each order while its two inputs remain available. The checker tests the three-proposal prediction on the full missing list and independently executes every order. This is a failure for the first measurement alone. [Original 41-birth construction](../../READ-THE-NEXT-SIX-20261212-001/exchange/sixes.md)

## Reproduction

The pilot took 0.25 s at 52,048 KiB peak RSS. The full run took 3.95 s at 98,468 KiB. Both used a 512 MiB address-space cap. The wide control constrains the marked quotient before finding its witness, so interchangeable unchanged factors require no unmarked enumeration there. The comprehensive positive check applies to the three short patterns. The wide control checks the stated obstruction to using only $d$.

```bash
checker=research/TWO-COUNTS-20261212-001/first/check.py
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" --pilot > /dev/null
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" > "${checker%/*}/results.json"
```
