# Replacing the three old comparisons at birth 35

The first 35 births are the named [three-high advanced history](../../DELAYED-VISITS-20261213-001/advanced/check.md).
On this fixed tape, the only actual losses from birth 16 through birth 35
are 16, 25, 32 and 35. Each of the six possible earlier-to-later links
is genuine. The table counts all actual survivor meetings restored by
the one omitted birth, with every other row retained.

| Omitted birth | At 25 | At 32 | At 35 |
| ---: | ---: | ---: | ---: |
| 16 | 84 | 36 | 20 |
| 25 | | 36 | 20 |
| 32 | | | 20 |

The four actual losses remove 608, 608, 368 and 20 survivor meetings in
order. All other births in this interval remove zero. Each of the seven
nonempty subsets of the three earlier high omissions restores every one
of the 20 meetings at birth 35, including `(151,202)`.

## What can still be used after birth 35

Redeem its opposite pair `(151,152)` into `219…224`. The actual six is
independently mixed even. Each individual omission of birth 16, 25, 32
or 35 supports the full odd slice at a fixed exterior. Double `(219,220)`
and `(221,222)`, then cross `(225,231)`. The actual cross loses 20
meetings, including `(223,226)`. Every earlier single omission restores
all 20, and so does each nonempty subset of the three earlier highs.

All outside controls use the same inputs and output names in the three
local probe payments. The exterior work is paid between redemption and
the first local double. Each control preserves the actual watched loss.

| Exterior payments before the probe | Omitting 16, 25 or 32 individually | Omitting 35 |
| --- | --- | --- |
| None | Each restores 20 | Restores 20 |
| Spend the first two names of each high receipt | Each comparison stops on its missing receipt | Restores 20 |
| Cross `T2,W2` in each of the three old private parts | Each restores 20 | Restores 20 |
| Cross `S2,W2` in each of the three old private parts | Each comparison is defined and restores zero | Restores 20 |
| Spend `(213,214)` from receipt 35 | Each restores 20 | Comparison stops on missing receipt names |

The `S2,W2` controls use `(64,76)`, `(118,130)` and `(172,184)` in
that order. They remove each omitted high's odd support at its own
private payment. Every subset of old high omissions still allowing odd
contains a high whose `S` payment has yet to be made. The final three
crosses remove odd support for all seven nonempty subsets while keeping
all four receipts intact. The neutral `T2,W2` controls instead use
`(70,76)`, `(124,130)` and `(178,184)`. The physical comparisons retain
all exterior work in both cases. [Exact finite results](results.json)

## A full second set of three

At the cut after 35 the untouched receipts of births since 16 are
`16,17,22,25,26,31,32,35`. In that order pay one double on each of the
first seven, using its first two names. All seven actual payments remove
zero survivor meetings. Of those older receipts, only 35 is still
untouched after birth 42. The earlier high omissions first block on their
absent receipt inputs at 36, 39 and 42, respectively.

At birth 43 redeem `(151,152)` as `261…266` and repeat the same three-high
prepaid preparation inside that six. It is mixed even in fact and supports
an entire mixed-odd slice on the omission of 35. The full replay finds
only the following actual losses after 35.

| New loss at birth | Named watch | Survivor meetings lost | Earlier omissions that keep the watch offered |
| ---: | --- | ---: | --- |
| 54 | `(277,279)` | 608 | 35 |
| 63 | `(325,333)` | 608 | 35, 54 |
| 70 | `(379,387)` | 368 | 35, 54, 63 |
| 80 | `(379,472)` | 20 | 54, 63, 70 |

Every watch is offered before its actual loss and refused afterwards.
The positive omissions keep it offered at both cuts with the same
physical inputs. Each of the three new high omissions restores all 20
lost meetings at birth 80.

Between the third new high and the terminal test pay `(213,214)` to spend
receipt 35 at birth 71. Double a pair in each of the six fresh `C` and
`J` receipts at 72–77. All seven payments remove zero survivor meetings.
The actual terminal test at birth 80 splits its acting part into the
opposite pair `(379,380)` and a sixteen. The birth-35 omission stops at 71 on the
absent `(213,214)`. Holding out that one spend, keeping all six other
receipt payments and the terminal input and output names, leaves the
actual terminal watch lost and restores all 20 meetings under the
birth-35 omission. This tests the older shortcut separately.

At birth 80 only 54, 63, 70 and 80 have intact original receipts among
the losses since the preceding terminal cut. Double the first two names
of the receipts of 54, 63 and 70 at 81–83. These three spends lose zero
old meetings, so the actual tape ends with 80 as the only earlier loss
since 16 with its whole receipt available. All preparatory and exterior
births are included in the same named history. [Recharge rows and results](recharge.json)

## Reproduce

The first scan compares complete survivor menus at every birth from 16
through 35 and every single omission of an actual loss in that interval.
The short exterior controls compare complete menus and exact parity
sections. The longer replay splits the actual missing relation only
after checking equality to the product of its projected factors, and
repeats that check after each local update. This gives exact whole-menu
loss counts without storing a whole decision diagram for the 83-birth
tape. An independent raw-roster SAT checker verifies every retained paid
input and each named before/after comparison on the actual and omitted
tapes. The final count of all 20 restorations in each new high omission
is checked on that raw roster as well.

The initial pilot took 2.53 seconds at 59,080 KiB peak resident memory.
The first scan and exterior controls took 26.59 seconds at 91,632 KiB.
The factorwise recharge pilot took 4.28 seconds at 147,120 KiB, and the
full recharge took 48.63 seconds at 145,512 KiB. All runs used a 512 MiB
address-space cap. The result is one fully paid finite replacement of
the set of three earlier comparisons. [Checker](check.py)

```sh
set -o pipefail
part=research/CARRY-CAUSES-20261213-001/replay
timeout 30s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --pilot >/dev/null
timeout 75s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
timeout 45s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --recharge-pilot >/dev/null
timeout 85s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --recharge | cmp - "$part/recharge.json"
```
