# Two continuing roles with unequal returns

The odd and even roles both contribute to each other’s next loss. On the
same later watched pair, omitting either the preceding loss of that role
or the most recent loss of the other role preserves the meeting. Omitting
both also preserves it. The test reaches nine losses from one eight-name
knot, with two uneven orders of the same payments. [Checker](mutual.py) ·
[Named results](mutual.json)

## Payments and omissions

Double `(1,2)` to make `K0`. Let `K−1` be the original six `(3,…,8)`.
Pay `(3,9)` to make `Z`, then `(4,15)` to leave `Z2=16` available. For
loss index `i≥1`, double slots 3 and 4 of `K[i−2]` to create `K[i]`, then
pay `f_i=(K[i,1],K[i−1,2])`. The generated `K[i]` supplies the next double
of the same role. Indices inside a group start at 1. Watch `(K[i−2,5],16)`
immediately before and after each `f_i`.

| Order of the named payments | Odd loss births | Even loss births |
| --- | --- | --- |
| Double just before its own loss | 5, 9, 13, 17, 21 | 7, 11, 15, 19 |
| Move doubles `j=0 mod 4` before `f_{j−1}` | 5, 10, 13, 18, 21 | 7, 11, 15, 19 |
| Move doubles `j=1 mod 4` before `f_{j−1}`, starting at `j=5` | 5, 9, 13, 17, 21 | 7, 12, 15, 20 |

In all three orders, `f3` through `f9` take their watched meeting from
offered to refused. For each `i`, omitting `f_{i−2}`, `f_{i−1}` or both gives
offered before and after the same physical payment. The comparison keeps
each surviving row, output name and watched pair fixed. If the earlier loss
of the same role is omitted, the other retained payment still loses a
meeting, now on the omitted loss’s watch. If the earlier loss of the other
role is omitted, the retained loss of the same role still loses its usual
watch. Every older defined single omission of a designated `f` leaves the
later watch refused. For example, in the first order `(16,31)` is lost at
birth 9. Each of the two single omissions restores it and 51 other lost
meetings at that birth. Their joint omission restores it and 39 others.

Each uneven order agrees with the first order on the full allowed relation
at 17 cuts with the same paid rows, and at the end of 15 common omission
tapes. In an extra test, the advanced fourth double makes `f3` and `f4`
adjacent. Swapping these two legal payments preserves the final allowed
relation on the same names. In the swapped order `f4` leaves its watched
pair offered and `f3` finds its watched pair already refused. They still
lose 72 and 76 other survivor meetings, respectively. The watched losses
and their before/after tests use the actual payment order.

The test also works through `f7` with a new watch on `(K[i−2,5],K[i,6])`
at each birth. A further run doubles the first two names of each `f_j`
receipt immediately after `f_{j+2}`. All five receipt spends are legal and
remove zero survivor meetings. Each subsequent attempt to omit `f_j`
stops at the receipt spend on unavailable names. The preceding two
designated losses still pass the single and joint omission tests at each
return. [Named results](mutual.json)

## Two returns per one

Use the same opening. At the start of a cycle let `R`, `B`, `N` hold the
red, blue and neutral names. Initially these are `K−1`, `K0` and the six
born on `(4,15)`. Use the following seven payments, in order.

| Payment | Inputs | Output used in the recipe |
| --- | --- | --- |
| Red double | `R3,R4` | `X` |
| First red loss | `X1,N1` | |
| Neutral preparation | `X2,N2` | Next `N` |
| Red double | `X3,X4` | `Y`, next `R` |
| Second red loss | `Y1,B2` | |
| Blue double | `B3,B4` | Next `B` |
| Blue loss | First name of next `B`, `Y2` | |

Each loss watches slot 5 of its old group and slot 6 of the corresponding
new group. Across three cycles the red losses are at births 5, 8, 12,
15, 19 and 22, and the blue losses are at 10, 17 and 24. From cycle two,
the first red and the blue loss each need their own previous loss and the
latest opposite loss on the same watch. Both omissions also work together.
Under the own-role omission the retained opposite payment still loses the
earlier watch. Each second red loss needs the first red loss and the
neutral preparation of that cycle. The neutral preparations themselves
remove zero survivor meetings, and omitting the previous blue restores
zero meetings lost at the second red birth in cycles two and three.
Advancing the second blue double by one birth preserves these comparisons
and the complete final allowed relation on 104 names. [Checker](skew.py) ·
[Named results](skew.json)

## Two successors that separate

The further control begins at the advanced loss at birth 22. Its two
separate parts have 12 and 24 names. The full missing relation in the
24 is mixed on `U,V,B,F`, even in total, with at most one of `U,V` odd.
Here `U,V` and `F` are intact sixes, `B` is a five and `t=116` is the
remaining singleton. Cross `(123,129)` for `C`. In the other family double
`(118,119)` and `(120,121)` and cross the two output sixes on `(147,153)`
for `D`. [Advanced opening](../../PAY-RETURNS-20261213-001/returns/advance.md)

| Order | Payment and watch | Actual meetings lost | Restored when birth 22 is omitted |
| --- | --- | ---: | ---: |
| `C` first | `C`, `(116,124)` | 120 | 60 |
| `C` first | `D`, `(122,148)` | 80 | 20 |
| `D` first | `D`, `(122,148)` | 200 | 140 |
| `D` first | `C`, `(116,124)` | 80 | 20 |

Both named watches are restored by the omission in both orders. The
earlier `h` and `G` omissions restore zero of either loss. Omitting the
first of `C,D` leaves the other a loss on its usual watch and restores
zero of its lost meetings. After both, the complete relations agree on
112 names, including two separate sixteen-name parts of the form five,
five and six, all mixed and even in total. The fresh controls `(124,141)`
and `(148,159)` are offered at their respective births and after both.
Two doubles followed by an output cross in each sixteen give one further
loss apiece. Only the corresponding `C` or `D` omission restores the
watched meeting, with 60 restored out of 120 lost at each return. The
final whole relations agree on 136 names. [Checker](advance.py) ·
[Named results](advance.json)

The sibling comparison from the predecessor’s physical replay gives the
same separation of effects across two levels. Defer the sibling receipt
spends to keep the comparisons defined. Each sibling’s omission restores
its own two watched grandchildren, and both watches across the other branch
are still lost. The common ancestor’s receipt is still spent at birth 25.
[Earlier sibling replay](../../PAY-RETURNS-20261213-001/replay/another.md)

## Reproduce

The checker conjoins the exact eight-name relation, forgets the two paid
inputs, and checks K1–K3 on every retained birth. The backward check uses
the two orientations of each paid pair. It also tries each named watched
meeting as a new knot. Survivor counts intersect the complete pre- and
post-payment menus while keeping only surviving names. A restored meeting
must be offered at both corresponding cuts on the exact omission tape.
Whole-relation comparisons use decision diagrams on identical names. The
orders and watched names are prescribed for these finite replays. They
give no frequency or survival claim under either random weighting, and
the named omissions do not exhaust unrestricted earlier histories.

The pilots for `mutual`, `skew` and `advance` took 0.32, 0.30 and 0.87
seconds, respectively. Their full runs took 12.24, 4.33 and 6.32 seconds,
each under a 512 MiB address-space cap and under 138 MiB peak resident
memory.

```sh
set -o pipefail
part=research/COMPETING-RETURNS-20261213-001/replay
for test in mutual skew advance; do
  timeout 25s prlimit --as=536870912 -- env PYTHONPATH=tools \
    .venv/bin/python -B "$part/$test.py" --pilot >/dev/null
  timeout 45s prlimit --as=536870912 -- env PYTHONPATH=tools \
    .venv/bin/python -B "$part/$test.py" | cmp - "$part/$test.json"
done
```
