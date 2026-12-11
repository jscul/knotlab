# Two meeting products with interchangeable readings

The [frozen challenge](../instrument.md) asks for a stage
where two actual meeting products have exchangeable
readings and different eligibility. The replay uses the
two starts in the [closed physical writer](../../PRODUCT-HELPER-20261211-001/referee/replay.py).
At each selected guide the arriving carrier Y and the
guide G are distinct. The two meetings read the same V.
The first makes X from V and Y. The second makes P from
G and V. The prefix ends when both products are complete
and neither has been used.

The [unordered reader](../../PRODUCT-HELPER-20261211-001/finite/reader.py)
permits each recorded write as it is made. At the final
stage it offers the pair of H with X and refuses the
pair of H with P. Both completion orders give the same
offers. Permuting actual names and reversing the order
of the input triples carries the offer set along with
the permutation. The same control also preserves every
word of the smallest joint reading under that relabeling.

## Whole joint reading

Keep the two old lists B(T/2) and B(T), with every repeated
name shared. Keep V, Y, G, both private names and both
products. The exact exchange fixes both old lists,
including the shared finishing name a and H, and also
fixes V. It swaps Y with G, the two private names with
each other and X with P.

The solver reads every word on the old union and V on
the portion before the two meetings. For every allowed
word, all four assignments on Y and G extend to that
actual portion. The tests use one representative of each
complementary pair, since all written constraints are
not-all-equal knots. The only new constraints are the
four displayed physical knots. Each maker's private name
and output are fresh, and the two makers intersect exactly in
a and V. Hence for a fixed old word the remaining table
is a product of two identical local relations. Each
local relation permits five triples on its nonshared
names if V equals a and four otherwise. This checks
whole-word exchange, including the actual maker groupings
and words on both private distinctions.

| Guide count | Knots, five- and six-knot starts | Names read jointly | Words on the old union and V | Allowed whole words per start |
| --- | --- | --- | --- | --- |
| 4 | 129 and 130 | 14 | 208 | 4,264 |
| 8 | 279 and 280 | 17 | 1,796 | 36,260 |
| 16 | 505 and 506 | 20 | 14,788 | 298,564 |

The first two sizes also enumerate the complete joint
relation directly against all the written knots. Every
word agrees with the independently assembled product
of local relations and with the exchanged table. The
last size uses the exact extension check on all old
words, with 29,576 conditional Y and G queries per start
up to complementation. Quantifying either private name
away, or keeping just one maker with the two old lists,
preserves the corresponding exchange.

Each four-name maker reading in the order
`(a,V,input,output)` omits only `0110` and `1001`.
Each physical knot admits the six mixed words. Canonical
`knotlab check` gives K1–K3 on these actual projections.
The rival-premise tests give the same verdict for both
candidates and both values of a. At 4 only an explicit
premise on V forces V. At 8 and 16 the older conditions
already force V. The candidate's nonshared input remains
free under each corresponding premise. All tested
conditions admit some state.

The exchange is a symmetry of the old readings and the
two immediate making bindings. The actual current
pattern gives different offers. The observation stops
at the candidates' immediate makers.

The [full replay](results.json) took 6.598 seconds
under a 768 MiB address-space cap. The capped pilot at
4 took 0.969 seconds. Run from the repository root.

```sh
prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B research/CANDIDATE-BINDINGS-20261211-001/stress/check.py --pilot
prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B research/CANDIDATE-BINDINGS-20261211-001/stress/check.py
```
