# Replaying the two starts from unordered knots

The [reader](reader.py) implements the [registered rule](../instrument.md)
for either number of initial knots. It accepts an array of unordered
triples on integer or string names and returns the union of legal physical
pairs. The version is given as input. The six-knot version uses `E` only
for a seed's first advance. `--assignments` also prints every surviving
initial role map.

```bash
python3 -B research/PRODUCT-HELPER-20261211-001/finite/reader.py --seeds 5 --assignments < knots.json
```

For each role map, the reader builds completed signals from the current
knots. A claim with two already decoded inputs fixes its own producer.
The finish then attaches that producer to the newly completed signal.
This matters when the same address could have been named by a different
producer. Each newly decoded signal retains its actual producer within
this read, so its later use takes the premise specified by the rule.
The reader starts over on the next call. It receives neither the
writer's role map nor its earlier claim order.

The [replay](replay.py) compares the inferred producer, its ordered inputs
and its address with separate construction records at every write of a
guided fixture. It also starts from one knot and runs a queue choosing
solely among the reader's offers. At selected prefixes it shuffles the
knots and their names and verifies that the offers and interpretations
are transported by the same renaming.

| Present | Five start, assignments / offers | Six start, assignments / offers |
| --- | ---: | ---: |
| Completed common pair start | 240 / 10 | 1,440 / 15 |
| One pending first claim | 120 / 11 | 480 / 10 |
| Two specified overlapping claims | 40 / 9 | 240 / 7 |
| Both claims finished | 20 / 9 | 120 / 5 |

All three choices of the first common pair and all ten or fifteen first
claim pairs were tested. The same physical claim on `2,3` has ten readings
of its producer at first. Either order of its two inputs can occur, and
the target can be the first advance of any seed. Reordering the finishes
of two claims with both names already known leaves the offers and role
maps equal. The guided fixtures hold one H claim open through five V
advances, with its finish remaining offered after each write.

## Returns and the producer test

| Completed return | Five start, physical knots | Six start, physical knots |
| --- | ---: | ---: |
| `V(2,0)` | 31 | 32 |
| `V(4,0)` | 79 | 80 |
| `V(8,0)` | 183 | 184 |

In both fixtures `H(1,0)`, `H(2,0)` and `H(4,0)` advance with the
actual products `B(1,5)`, `A(2,14)` and `B(4,20)`. Between these
uses, the advances use the completed intermediate `R` signals. The
six-knot fixture uses E to advance the three seeds it advances, to
`H(1,0)`, `V(1,1)` and `G₀(4,20)`. Its later advances have other
partners. Every tested return has its completed meeting in the record.

To exercise the producer condition, make `A(5,35)` by advancing from
`A(4,32)`. Keep `H(6,0)` absent and unclaimed. `A(5,35)` fits the
requested address for a meeting product to advance `H(5,0)`, but its
actual producer was an advance. The reader omits that pair and offers
`H(5,0)` with `R₀(5,15)` instead. Appending the knot on the omitted
pair with a fresh name rejects every role assignment. Other controls
reject the wrong start version, duplicate knots, orphan finishes, a
cycle of introductions, and one finish using each of the shared names.

The role map becomes unique at knot 20 in the five-knot guided fixture
and 27 in the six-knot fixture. In the pair-only queue the corresponding
counts are 19 and 62. Both queues run through 161 knots. These counts
describe the tested schedules.

## From complete states and reproduction

The [predecessor's flip test](../../DEFERRED-INPUT-20261211-001/recovery.md)
recovers the actual knots from the full named state table on a small
interleaved prefix of each version. On 12 names it recovered all ten
knots from 458 states and gave the same eight assignments and seven
offers. On 13 names it recovered all eleven knots from 914 states and
gave the same 96 assignments and five offers. The inferred producer
records agree with the direct reading in both cases.

The timed unit with one return and 20 queue writes took 0.47 s. The
[retained run](check.json) with `--rounds 3 --fifo-writes 160` took
1.47 s and 19,956 KiB peak resident memory under a 256 MiB virtual memory
cap. The executable evidence is bounded. It uses the supplied count
arithmetic, role rules, and access to the whole current pattern.

```bash
(ulimit -v 262144
python3 -B research/PRODUCT-HELPER-20261211-001/finite/replay.py --rounds 3 --fifo-writes 160)
```
