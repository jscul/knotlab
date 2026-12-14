# Two fresh copies reached past the first physical copy

On the prescribed history below, birth 35 reaches a first copy `X` at
birth 39 and later reaches two fresh copies through the high at 50.
Both later causal paths bypass 39 while keeping that physical payment
on the tape. Counting the first reached copy on this physical
branch gives one, while the actual final cut contains two fresh copies
reached from 35. [Checker](bypass.py) · [Named results](bypass.json)

## Paid order

Start at the [observed history through birth 35](check.md). Every new
payment is in the descendants of its opposite-pair daughter `(151,152)`.
The other daughter of birth 35 stays unused.

| Birth | Payment | Effect |
| ---: | --- | --- |
| 36 | `(151,152)` | Redeems the first pair as `219…224` |
| 37, 38 | `(219,220)`, `(221,222)` | Prepare another `X` fourteen |
| 39 | `(225,231)` | First new `X`, with opposite pair `(223,224)` |
| 40 | `(223,224)` | Redeems the next six, `243…248` |
| 41 | `(237,238)` | Spends the receipt of birth 39 |
| 42–50 | One canonical nine-payment high in `243…248` | Releases two separate mixed-even sixes |
| 51–53 | Two doubles and a cross in the first of those sixes | Pays the first final copy of type `X` |
| 54–56 | Two doubles and a cross in the other six | Pays the second final copy of type `X` |

The matched control changes only the payment at birth 41 to
`(226,232)`, crossing the two fives left by 39. Both exterior payments
remove zero survivor meetings on the actual tapes. After birth 41 all
paid inputs are in descendants of the six redeemed at 40.

## Literal comparisons and earlier visits

| Paid loss | Watch | Actual meetings lost | Earlier omission keeping the watch offered before and after |
| ---: | --- | ---: | --- |
| 39 | `(223,226)` | 20 | 35 |
| 50 | `(259,265)` | 368 | 35 |
| 53 | `(259,304)` | 20 | 35 or 50 |
| 56 | `(265,322)` | 20 | 35 or 50 |

At 39 and each final copy, each positive omission restores all 20
survivor meetings. With 35 omitted, the six redeemed at 40 supports
both even and odd entrance parity before and after either exterior
payment. With 39 omitted, spending its receipt stops the comparison
at 41 on the unavailable names `(237,238)`. In the cross control, the
39 omission remains legal through 56. The cross at 41 gives its
redeemed six the same independent mixed-even factor as the actual tape.
The named watch at 50 is still lost, and the 39 omission restores zero
of the 20 losses at either final copy.

All actual losses after 35 are listed in the table. Before the final cut,
the only cuts with a whole factor ready to pay `X` are 38, 43, 52 and 55.
The actual payment at 44 spends the two old names of the fourteen and
completes the third disjoint double. Birth 39 is the first actual `X`
after 35. Births 53 and 56 each reproduce the full 14-name
missing relation and its paid pair under an explicit relabeling. Each
leaves an opposite pair and a sixteen. No subsequent input uses a
name of either of those two parts before the common final cut. The
paths `35 → 50 → 53` and `35 → 50 → 56` are therefore genuine causal
paths to fresh copies on the branch whose first physical copy was 39.

## Cost and reproduction

There are 21 specified consecutive global draws after the observed
birth 35. At each draw let `N` be the number of eligible names, `s` the
size of the selected complete part and `L` the total number of legal
unordered pairs. The specified unordered pair has probability
`2/(N(s−1))` under uniform eligible first names followed by uniform legal
partners, and `1/L` under uniform legal pairs. The checker reads the
whole component sizes and charges both probabilities at every birth,
including the exterior payment at 41. The two prescribed suffixes have
equal prices. Their individual probabilities are approximately
`7.884e−63` and `9.958e−70`, respectively. The exact rational products
and each paid factor are in the results.

The actual factor updates verify exact product equality at every split,
and compare the full acting table and paid pair for each `X` copy. An
independent raw-roster SAT check verifies all retained inputs and each
named before/after verdict. The pilot through 41 took 7.15 seconds at
61,168 KiB peak resident memory. The two full controls took 44.00
seconds at 66,872 KiB under a 512 MiB address-space cap. The counterexample
concerns the count on these histories.

```sh
set -o pipefail
part=research/CARRY-CAUSES-20261213-001/replay
timeout 35s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/bypass.py" --pilot >/dev/null
timeout 105s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/bypass.py" | cmp - "$part/bypass.json"
```
