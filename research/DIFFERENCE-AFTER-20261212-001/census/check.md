# Common interruptions in the four ordinary slots

Start at the two seven-knot records with the common last six
`Q = 39–44`. Keep both physical preparations in every legality
test. On the internal record Q is marked as a set of six names,
and the later knots have eight names each. To compute the relevant
isomorphisms, use only holding knots, multiplicities of shared names,
and the numbers of available names at each holder. The marked
boundary cannot move to another knot. Compare exact holder-map
enumeration with permutation of the nonboundary knots, and lift
each pair transport explicitly to individual names. Independently
reproject each representative's two full physical records.
[Prior physical replay](../../MEETINGS-AND-RETURNS-20261212-001/replay/check.py)

| Slot before ordinary birth | Legal pairs after the original crosses | Legal pairs after the original doubles | Common interruption pairs | Distinct input classes and enlarged records | Ordinary input orbit |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 15 | 15 | 15 | 1 | 15 |
| 2 | 45 | 45 | 45 | 3 | 24 |
| 3 | 91 | 91 | 91 | 6 | 15 |
| 4 | 121 | 153 | 121 | 5 | 1 |

The 272 labeled common interruptions give 15 input classes and
15 distinct enlarged records when H's identity is erased. Each
slot has exactly one class that produces the ordinary next record.
It is the whole ordinary input orbit. Thus the 55 ordinary-like
interruption pairs are included. After the extra birth, the counts
of enlarged classes with equal menus are respectively 1, 3, 3, and
zero. The three first differences at slot 3 are precisely the
interruptions touching Q. The double on Q at that slot leaves
81 offers after the original crosses and 153 after the original
doubles. A cross using Q at the same slot leaves 121 versus 153.

## Order and freshness

For each enlarged record, delete each possible last fresh knot and
test whether the remaining holdings agree with the relevant ordinary
prefix. Enumerate the compatible orders of the ordinary crosses
and replay every resulting marked order in both preparations.
There are 22 such orders. An extra double on Q at slot 2 leaves
two identical double children of Q. Either can be H. If the extra
imitates the ordinary cross at slot 3, either cross output can be H.
Their exchange also preserves the ordinary records that follow.

The first ordinary comparison compares row 3 with row 4, counting
only births after Q. The complete physical comparison class also
contains rows 2 and 4. When the extra imitates birth 2, the literal
latest pair is later than H, but the complete physical class contains
a group that can be H. When the extra imitates birth 3 or 4 even
the literal latest pair fails the strict age requirement.

A supplied ordinary continuation at all the imitating records gives
zero versus 36 offers at births 4, 8 and 12. The comparisons at
8 and 12 have all groups strictly after any of those extra births.
The final group of the comparison at 8 supplies the first double
in the next block. Its descendants make both compared groups at 12.
The odd parity on the last six occurs in a missing word after the
original doubles at all three times, and is absent after the
original crosses. This is a control with supplied writes and
observations. [Schedules and counts](results.json)

## Literal continuation and negative controls

The counts of interruptions leaving both named inputs of the
immediate next ordinary write available are 6, 28, 66 and 120.
For the entire nominal suffix, the counts leaving every original
named input untouched are zero, 6, 45 and 120. These counts use
the literal name choices in the supplied ordinary schedule.

At slot 2, an extra double `(42,43)` leaves the next literal
cross `(41,45)` common legal, then blocks the following literal
write by having consumed `42`. After an extra double on Q at that
slot, either of the two indistinguishable new sixes can serve as
the old U for a cross with a remaining Q name. Each gives 12
common legal pairs.

At slot 4, extra double `(57,58)` on W preserves the literal last
write `(43,44)`. That write is common legal and still makes V.
W now has only four available names. An extra on `(51,52)` in T
gives the same unmarked interruption up to physical renaming and
leaves the literal W intact. Its W–V comparison gives zero versus
36 but is too early because W precedes H. The recorded physical
bijection preserves the full projected words in both histories.

Taking three doubles on the original Q gives another negative
control. All 36 crosses between any pair of the three new groups
are offered in both histories. Their possible parity triples in
missing words nevertheless differ. The cross history admits just
`001,010,100`. The double history admits those and the four even
triples. Differences in those parity triples do not produce the
requested pair comparison by this shortcut.

## Outside values

Fixing a single outside word that admits even Q in both preparations
makes their projected internal readings identical at every ordinary
prefix and all 15 early interruptions. At a different fixed outside
word admitting odd Q only after the original doubles, find two
exterior words differing on just one W name and one V name.
Literal SAT accepts both words after the original crosses and
rejects both after the original doubles. The two rejecting words
have the same outside values. [Exact records and named words](results.json)

## Replay

From the repository root using the existing Python environment, run

```bash
set -o pipefail
/usr/bin/time -f 'pilot %e s %M KiB' timeout 40s prlimit --as=536870912 -- \
  env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/DIFFERENCE-AFTER-20261212-001/census/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 70s prlimit --as=536870912 -- \
  env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/DIFFERENCE-AFTER-20261212-001/census/check.py \
  | cmp - research/DIFFERENCE-AFTER-20261212-001/census/results.json
```

The pilot took 1.92 seconds and peaked at 72,568 KiB. The full run
took 8.21 seconds and peaked at 92,204 KiB under the 512 MiB cap.
The census covers all legal early interruptions under the fixed
four choices. The suffix tests use a named representative per
eligible class and the stated additional controls.
