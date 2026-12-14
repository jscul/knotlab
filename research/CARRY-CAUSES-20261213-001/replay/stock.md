# The local supply of the fourteen-name loss type

All 91 pairs in the acting fourteen before birth 35 are legal. Exactly
36 are payments of type `X`. The first service of the sixteen left by
an `X` payment gives one whole twenty. The first service of the twelve
left by the other splitting payment gives one whole sixteen. [Checker](stock.py) ·
[Named loss at birth 35](fork.md)

## Pairs and relabelings in the fourteen

Write `R` for the two old names and `A,B` for the two intact sixes. The
missing relation requires each six mixed, the total parity even, and at
most one of `A,B` odd. There are 5,640 missing words. For each of the
3,003 six-name projections the checker tests the two constant words.
Only `A` and `B` exclude both and are therefore required mixed.

A permutation preserving the whole relation must preserve the unordered
pair of sets `{A,B}`, and hence the set `R`. Conversely every permutation
inside each of these three sets and the exchange of `A,B` preserves the
whole relation. The checker verifies generators for these actions on the
complete table. Thus the full group consists of the two independent
six-name permutations, the optional exchange of the sixes, and the
optional swap of the two old names. It has 2,073,600 permutations. Every
pair taking one name from each six is equivalent to the named payment
at 35, and the orbit has 36 pairs.

| Paid pair | Count | Whole parts after payment |
| --- | ---: | --- |
| One from `A`, one from `B` | 36 | 2 and 16 |
| One from `R`, one from either six | 24 | 6 and 12 |
| Both from the same six | 30 | 18 |
| Both from `R` | 1 | 18 |

For the first row, the pair left on `R` is opposite. The sixteen has
two mixed fives and the new mixed six at even total parity, with 27,900
missing words. For the second row the unspent six separates and is
mixed even. The twelve consists of the remaining old letter, a mixed
five and the new mixed six. The old letter is subject only to the odd
total parity. This twelve has 1,860 missing words. The checker compares
the exact products for both splitting outcomes. It also pays each of
the 91 named pairs directly and reads its resulting complete menus.

The isolated sixteen offers all 120 pairs and the isolated twelve
offers all 66. The checker pays every one independently. The 120
outcomes each give one complete part of twenty, and the 66 outcomes
each give one complete part of sixteen.

## The first two services of a mixed-even six

Every one of the 15 first pairs gives the same whole ten under the
matching by the four remaining old slots and the six new slots. It is
a mixed old four and a mixed six at odd total parity. All 45 second
payments give one whole fourteen. Each first payment gives exactly the
same full ten-name table in that slot order, so the 45 checks apply to
every first payment.

| Second payment in the ten | Count | Mandatory mixed sixes afterwards | Type `X` |
| --- | ---: | ---: | --- |
| Two names of the old four | 6 | 2 | Yes |
| One name in each group | 24 | 175 | No |
| Two names of the fresh six | 15 | 46 | No |

The first row has exactly the original fourteen-name table after the
slot matching. Each other row has more than two mandatory mixed sixes,
an invariant of the whole table under renaming. Thus the eligible
fraction of second services is `6/45 = 2/15` under uniform selection of
a pair in the complete ten.

## Reproduce

The checker stores finite missing sets as integer bitsets. It projects
the two paid inputs by checking all four of their assignments. A word
is missing if each assignment fails either the old table or the new
eight-name knot. A pair is offered when its simultaneous flip takes
some missing word to another missing word. Connected permission parts
are checked to contain all their internal pairs. Symmetry reduces the
projection comparisons, and the local payments themselves are tested
directly. The pilot took 0.21 seconds at 20,672 KiB peak resident memory.
The complete check took 3.14 seconds at 20,432 KiB under a 128 MiB
address-space cap.

```sh
script=research/CARRY-CAUSES-20261213-001/replay/stock.py
timeout 20s prlimit --as=134217728 -- python3 -B "$script" --pilot
timeout 30s prlimit --as=134217728 -- python3 -B "$script"
```

This check concerns the specified local tables and the first services
listed above.
