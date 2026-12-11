# Recovering offers from the unordered knots

The [reader](reader.py) takes a JSON array of unordered triples on
integer or string names. It returns the distinct legal old pairs, the
number of valid role assignments from six knots onward, and any input
error. `--assignments` gives all surviving initial role maps in the order
`a,b,e,H,V,A,G0,G1`. Before six knots the reader checks only the common
pair required by the [instrument](../instrument.md).

```bash
python3 -B research/DEFERRED-INPUT-20261211-001/finite/reader.py --assignments < knots.json
```

## Recovering a reading

After initialization the common pair occurs six times. Every other
physical pair occurs at most once. A private distinction appears in its
own claim and possibly its own finish. The helper can first join a
particular completed signal only once. A pair of completed signals
can specify at most one allowed meeting, and its target can be claimed
only once. Finishes are the only later knots containing a member of the
common pair, so every finish identifies the same choice of `a`.

The reader enumerates both choices of `a` and all assignments of the
six third names. In each candidate it starts with the five completed
seeds and the helper. As soon as two names of a remaining claim are
known as inputs, the third must be its private name, and the ordered
meeting or advance rule determines its target. A finish containing that
private name determines the target's new signal. These deductions are
forced in any continuation of the fixed assignment. An unmatched knot,
an illegal address or a competing claim rejects that assignment. This
gives one reconstruction check per candidate without searching through
every permutation of independent writes. The reader recomputes the
remaining pairs for each valid assignment and takes their union.

## Checked histories

All three initial common pairs were tested. After making six knots, all
15 pairs between their third names were tried as first claims. For
example, with common names `0,1` and third names `2` through `7`, the
claim `(2,3,8)` permits both finishes `(0,8)` and `(1,8)`. Either choice
removes every role assignment that would have selected the other common
name for finishes. Adding `(2,4,9)` while the first claim is unfinished
identifies `2` as the helper. Reordering the two ensuing finishes leaves
the final role assignments and offers equal.

| Present | Valid assignments | Distinct offered pairs |
| --- | ---: | ---: |
| Six knots on the common pair | 1,440 | 15 |
| One claim | 480 | 10 |
| Two claims still unfinished | 240 | 7 |
| Both claims finished | 120 | 5 |
| 166 knots from 80 advances on a single chain | 120 | 9 |
| 201 knots under the pair-only FIFO order | 1 | 9 |

The FIFO replay starts with one knot and chooses solely from the
reader's physical offers. A continuously offered pair keeps its position
ahead of later offers. The replay first has one role assignment at knot
127. A separate fixture keeps an H claim unfinished through five V
advances, checking at each write that the held finish stays offered. Its
role count falls to 12, 4, 2 and 1 at knots 19, 21, 25 and 31. The last
two assignments exchange the H and G₁ third names `3` and `7`. The
fixture reaches the V seeds or returns at first counts 1, 2, 4 and 8.
Its 184 knots are assembled only from offers the reader found, and its
externally scripted progress serves only as the expected result.

The chain of 80 advances has no meetings to distinguish the five seed
roles. The same chain of any finite length from two advances onward
fits every permutation of the seed roles, since all five seeded kinds
advance with nonnegative count increments. The finite prefix can be
followed by the FIFO order. A size at which a sampled history identifies
its roles therefore does not give a size bound for identification along
all fair histories. The two finite identification events are evidence
about the tested histories.

The rival meeting at `(4,26)` and the advance from `Q₀(4,25)` are both
offered on the same present. Either can start alone. If the advance is
started, the reader rejects a second physical claim by the rival, both
before and after the advance finishes. It also rejects an incompatible
start, a seventh knot on the common pair, a duplicate knot, an orphan
finish, reuse of a private name as an input, a cycle of mutually required
introductions and the use of both shared names for later finishes.

The [replay](replay.py) shuffles triples and their internal order and
permutes the names at early, interleaved and late snapshots. It compares
offers, role assignments, completed signals and unfinished claims under
the same renamings, including the invalid controls. The timed unit with
one return and 16 FIFO writes took 0.19 seconds. The [retained run](check.json)
used `--rounds 3 --fifo-writes 200 --advance-only 80` and took 2.33 seconds
with 18,564 KiB peak resident memory under a 256 MiB virtual memory cap.
These replays check bounded histories. The common-pair arrangement,
role roster, count arithmetic and whole-present tests are supplied.
