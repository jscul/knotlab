# One sixteen produces two new tens and repeats

The two repeated histories start from the eight-name seed. Pay `(1,2)`,
`(3,9)`, `(4,10)`, `(5,11)`, then double `(6,7)` in the residual mixed
triple. The new `Q=33–38` is a separate mixed-even six. Double `(33,34)`
and `(35,36)` to get `A` and `B`, then cross `g=(39,45)`. This loses
`(37,41)`, separates the opposite pair `(37,38)`, and leaves two mixed
fives and a mixed six at even total on the sixteen. Both named
filtered comparisons with exterior payments use the six-birth opening
that redeems the opposite pair. [Frozen test](../instrument.md)

All preparations for each return take place inside the preceding
sixteen or names it makes, after that sixteen has formed. At a split
`f`, the full missing relation factors into separate tens with 432
words apiece. Each daughter loss again leaves an opposite pair and an
independent sixteen with 27,900 missing words. These are whole-relation
product tests. The two daughter losses are paid on the same physical
tape and both are retained in every common-cut comparison.

| Return | Actual births after seed | Generations tested | Omitting entry `g` restores first daughter offers | Paying both restored pairs after omitting `f` |
| --- | ---: | ---: | --- | --- |
| Double both shortened fives and prepare both outputs | 38 | 2 | both | both orders |
| Paid high and exterior filter | 28 | 1 | neither | refused in both orders |
| Four-birth preparation inside `Q` and then the last-original-name payment | 59 | 2 | neither | refused in both orders at each split |
| Two independent parity choices and exterior filter | 26 | 1 | neither | both orders |

## Short repeat and its earlier restorations

First pay `(40,46)`, `(41,42)`, `(47,48)`, `(63,64)`, `(69,70)` in the
sixteen and then `f=(43,49)`. The cross-ten watch `(76,82)` is restored
with only `g` omitted. The two next local doubles and the daughter
losses `(75,93)` and `(81,99)` retain their names when `f` is omitted.
Their watched pairs `(67,76)` and `(73,82)` are both restored, and can
both be paid after the two daughter losses. The same calculation is
repeated inside each daughter on the 38-birth tape. At each split the
block's entry `g` also restores its two daughter offers. The earlier
designated losses were individually withheld through each later
designated watch. The other nonadjacent comparisons in that set keep
their refusals. [Short construction](../short/proof.md)

Swapping the order of the initial `g=(39,45)` and the first shortening
`(40,46)` keeps the first watched loss and gives the identical allowed
relation on the same names immediately after both crosses and at the
end. Withholding the shortening alone restores the first split watch
and both daughter watches. A fresh name born at `f` cannot meet the
watched name in either separated ten. The two names of a trial on
that receipt are absent if `f` is omitted. Withholding a double that
made `U` or `V` instead blocks the next double reading those names.

## Removing the shortcuts

On the 59-birth history the first `f=(79,106)` comes after the four
local preparations involving `J` and its outputs. Immediately after
`f`, pay `(44,48)` using the last original name of the first five.
The daughter losses `(93,135)` and `(99,147)` are now restored with
`f` omitted. They both keep their refusals with `g` omitted. Withholding
`g` and the payment `(44,48)` together restores both, while withholding
that last-name payment alone preserves both refusals. Omitting the
producer of `Q=69–74` leaves the first later pair `(69,70)` unavailable.

Apply all seventeen steps again inside each actual daughter. The ten
designated losses on the one tape give nine adjacent dependencies.
All 45 comparisons that omit an earlier designated loss through a
later designated watch are defined. Every watched meeting is available
immediately before the later loss. Within these comparisons only the
designated predecessor restores each of the nine lost meetings. With
each split omitted, the two daughter offers survive
individually through the same last cut. Paying either restored pair
first makes the other fail K1.

The 28-birth comparison using a paid high gives the same pattern at
its first return, again with a refused joint payment. The 26-birth
comparison uses two independently variable terminal parities. There
the four monitored births are 9, 21, 24, 26. With both daughters paid,
omitting just the common birth at 21 permits `(109,118)` and `(115,124)`
to be paid together in either order with identical final allowed
relations. Withholding birth 9 alone preserves both refusals through
the daughters. Withholding births 9 and 22 together restores only
`(109,118)`. This is the predicted one-terminal-per-tree case of the
general formula. [Paid-high comparison](../inside/proof.md) · [Two-tree joint rule](../inside/joint.md)

## Census of losing births and omissions

The separate audit reads every offered pair just before and after
each actual birth. It counts a loss only when both names survive the
birth. It then omits every earlier birth in turn through each later
designated watch. A restoration requires the watched pair to be offered
both before and after the later birth. The audit records the first
unavailable input or refused retained birth separately. It fixes the
later watched pairs and varies the omitted births.

| Tape | Actual births with an old offer lost | Designated losses | Restorations omitting an actual losing birth | Restorations omitting a birth with zero actual losses |
| --- | ---: | ---: | ---: | ---: |
| 59-birth internal filter | 13 | 10 | 9 | 18 |
| 38-birth short repeat | 10 | 10 | 15 | 12 |

On the 59-birth tape, the three additional losing births are the
last-name payments at slots 21, 38, and 55. Each removes 36 old offers.
The 60 comparisons omitting an earlier actual losing birth give nine
restorations, all at the designated predecessor, and 51 refusals.
Omitting a birth with zero actual losses can still restore a watch.
For instance, omitting the preparatory cross at slot 19 restores the
split watch at 20 and both daughter watches at 23 and 25. Among all
355 earlier-birth comparisons, 202 end at an unavailable input to a
retained birth, 126 keep the refusal, and 27 restore the watch.

On the short tape, all actual losing births are designated. Its 15
actual-loss restorations are nine predecessor restorations and six
earlier shortcuts. Of all 235 comparisons, 130 end at an unavailable
input to a retained birth, six leave a watched name unavailable, 72
keep the refusal, and 27 restore the watch. The 28- and 26-birth
receipts use the watches and omissions listed for those two comparisons.
[Audit checker](audit.py) · [Per-birth census and per-omission results](audit.json)

## Reproduce

Run from the repository root. The short pilot took 1.10 seconds at
54,000 KiB peak resident memory. The first internal-filter return took
1.63 seconds at 57,760 KiB, and the joint-positive check took 1.61
seconds at 54,012 KiB. The four full tapes and their controls took
34.21 seconds at 114,424 KiB under the 512 MiB cap. The checker conjoins
the eight-name rule and forgets both inputs, checks K1–K3 at all retained
writes, and compares the whole result with a separate backward
completion. It records refusals and absent inputs separately. The
evidence concerns prescribed finite histories and literal named
omissions. [Checker](check.py) · [Exact results](results.json)

```sh
set -o pipefail
part=research/REBUILD-SPLITS-20261213-001/replay
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --internal-pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --joint-only >/dev/null
timeout 120s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```

The first-generation audit pilot took 2.54 seconds at 58,824 KiB.
The audit of both tapes took 61.59 seconds at 129,788 KiB.

```sh
set -o pipefail
part=research/REBUILD-SPLITS-20261213-001/replay
timeout 75s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/audit.py" --pilot >/dev/null
timeout 120s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/audit.py" | cmp - "$part/audit.json"
```
