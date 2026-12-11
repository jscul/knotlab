# The joint reading at the first two selected products

The [width comparison](../width_design.md) retains `V,Y,G,Q` at `(1,5)`
and the same four roles at `(2,14)`, in that order. `Y` is the arriving
`A` at the first count and `B` at the second. The guides and tested `Q`
have kinds `G₀,Q₀` and `G₁,Q₁`, respectively. All eight signal names
come from the actual first-producer [replay](replay.md). The allowed-state
solver leaves `a,b`, all private names and the other signals unmeasured.

## Exact eight-signal relation

All 256 words were tested. The intact system admits 254. Its two missing
words are `0001 1110` and `1110 0001`. Every one of the 255 proper
subsets has its full projection, including all eight seven-signal tests.
The relation written as two clauses passes K1–K3 in `knotlab check` with
minimum width eight. Both replay orders have a common allowed state
where every measured signal flips alone, with `a=0`, `b=1`, each signal
and advance helper zero, and each private `d` one.

The projected result can be read one hidden pair at a time. With
`(a,b)=(0,1)`, each group of four excludes `1110`. Its three input signals
at 1 force both product and guide-meeting intermediates to 1, which
forces `Q=1` through the last meeting. The solver admits all other
choices in each group, independently, for `15×15=225` joint words. For
`(a,b)=(1,0)`, the excluded group is `0001`. Both unequal cases can fail
only if one group is `1110` and the other is `0001`. When the shared
letters agree the intact eight signals all take the opposite letter, so
those cases authorize only the two uniform words, already admitted.

## Physical omissions on the same roster

| Omission | Words with `a,b` hidden | Words for `00`, `01`, `10`, `11` |
| --- | ---: | --- |
| None | 254 | 1, 225, 225, 1 |
| First private knot of the product at `(1,5)` | 256 | 10, 240, 240, 10 |
| First private knot of the product at `(2,14)` | 256 | 2, 240, 240, 2 |
| First knot of the unrelated V advance from `(1,12)` | 254 | 1, 225, 225, 1 |
| Any one knot of the B advance from `(1,5)` to `(2,14)` | 254 | 3, 225, 225, 3 |
| All three knots of that B advance | 254 | 3, 225, 225, 3 |

Either local cut releases both missing words. Both unequal cases then
restrict only the group of four at the untouched count. The full relation
after either cut fails K1 in `knotlab check`. The unrelated cut changes
none of the allowed words in any case. Each cut to the intervening B
advance keeps both unequal cases exactly the same, including the words
they exclude. The equal case `00` expands from `11111111` to
`11111010`, `11111011` and `11111111`, and `11` gives their complements.
The arriving B at the second product consequently loses its forced value
when the shared letters agree. The eight-signal restriction persists
because the remaining two exclusions follow from the two local groups
of meetings using the same hidden choice of `a`.

## Replay

The [checker](width.py) imports the physical writer and checks the lost
words, all projections, four hidden cases and eight single-change source
witnesses on the assembled names. It solves the physical knots as a
separate check of the logical calculation. FIFO and LIFO agree throughout.
At inclusive bounds `(2,14)` the unit took 0.36 s. At `(8,30)` the
[retained run](width.json) took 0.61 s and 22,788 KiB peak resident
memory under a 256 MiB virtual memory cap. Each larger order supplied
281 primaries. FIFO wrote 814 knots and LIFO 813, including the seeds.
The retained result gives the exact clauses used in the canonical check.
