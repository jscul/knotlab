# Extending two zeros in each strict block

Every strict roster admits both equal majority words on all **14 funded sample stages with at least 60 distinctions**. Twelve come from the newest-shared form of rule Q and two from the oldest-shared form under the arity floor. Five stages of one history have 68, 136, 268, 532 and 1,068 distinctions. They share a ten-law certificate. [Per-stage data](strict_large.json)

Across the full sample above the original 22-distinction cap, this test certifies **824 of 1,194** funded stage occurrences, including **all 32 with at least 50 distinctions**. Its 370 unresolved occurrences range from 23 to 49 distinctions. Each funded round is counted once per sampled start and form. [Counts by form and size, with every unresolved occurrence](strict_large_above_cap.json)

| Form of rule Q | Stages above 22 distinctions | Both equal words certified for every strict roster | Unresolved by deletion |
| --- | ---: | ---: | ---: |
| Oldest shared distinction | 468 | 354 | 114 |
| Newest shared distinction | 475 | 344 | 131 |
| Oldest shared distinction under the arity floor | 251 | 126 | 125 |

## The extension test

Fix three disjoint blocks of three. Omit one distinction in each block and pin the other six to zero. There are 27 choices. An allowed state extending any one choice gives three zero majorities. Complementing the state gives three one majorities. The values of the three omitted distinctions are free to change during extension.

A strict block holds at most one member of any law, so a law contains at most three pins. If a law has four distinctions held nowhere else in the remaining family, at least one is unpinned. Delete the law. When restoring it, give such a distinction the value opposite another member of the law. Successive deletions of this kind preserve the existence of an extension for every eligible pinning. All laws have at least three distinct members.

### Five large stages with the same ten laws left

These are rounds two through six of the newest-shared form grown from the four-knot census start with holdings `(0,1,4,5) (0,2,3,6,7) (1,8,9) (2,3,10,11)`, census index 101. The private-distinction deletion leaves exactly the same ten laws on 28 distinctions at each round.

For fixed pins, continue deleting a law whenever it has even one unpinned private distinction. If this stops early, all distinctions held exactly once in the remaining nonempty family are pinned. Enumerate the 1,023 nonempty subfamilies of the ten laws. Keep the inclusion-minimal sets of once-held distinctions that can fit in six pins and hold at most three members of any law. There are eight, of sizes 3, 4, 5, 5, 5, 5, 6 and 6.

For a set of pins to contain `r` specified distinctions from one block, the omitted distinction has `3 − r` possible positions in that block. Multiply across the three blocks. A specified set of size three can therefore occur in at most eight of the 27 choices. Sizes four, five and six can occur in at most four, two and one choices respectively. The eight sets can obstruct at most **22 of the 27 choices** in total. Every strict roster has at least five choices that delete all ten laws and extend. The bound applies to rosters that include distinctions outside the ten laws too.

### Eliminating an opposite pair

Fix the pins. If every remaining law holding an unpinned distinction `x` also holds the same other distinction `y`, remove all current holders of `x`. An assignment satisfying the remaining laws extends by choosing `x` opposite `y`. This includes the private-distinction step.

The calculation records all small pin sets for which some law survives repeated use of this rule. At the start every law survives for every pinning. In the next round law `L` can survive only if, for every `x` in `L`, one of the following holds.

1. `x` is pinned.
2. For each other `y` in `L`, a previously surviving law holds `x` and omits `y`.

This condition is exact for the deletion rule. A pair that permits deletion continues to permit it in any smaller family that still holds its first distinction. Deletions within one round can therefore be performed in sequence. For a fixed pin set the iteration stabilizes after at most one deletion round per law.

At each law retain the inclusion-minimal pin sets giving survival. A disjunction takes the union of families and removes supersets. A conjunction takes pairwise set unions and removes supersets. Discard any set with more than six members or more than three members in one law. Every subset of an eligible six-pin choice passes these bounds, so both operations preserve their truth for every choice at issue. At the fixed point, a pin set containing none of the recorded minimal sets permits deletion of every law. Its extension follows by restoring the deleted laws in reverse order.

For a roster whose every two-per-block choice stalls, collect the minimal sets contained in its nine distinctions. Their union uses at most nine. Enumerate all such unions. For each, the same bound on the number of choices covered can rule it out immediately. In the remaining cases pad the union to nine places with unconstrained placeholders and try all 280 partitions into three unlabelled triples. Retain the partitions respecting the co-holdings inside the union, then try all 27 pin choices on each. Using unconstrained placeholders allows every actual roster containing the union. For each of the other nine large stages, every possible roster admits a choice that deletes every remaining law.

Failure to find an extension by deletion leaves a roster unresolved. The five-law and six-law positive controls both reach this unresolved result, as they must. Across four small families, all 2,138 pin sets gave the same answer under the symbolic calculation and literal sequential deletion. All 1,448 fully deleted cases had an extension in the directly enumerated allowed states. [Code and fixtures](strict_large.py)

## Reproduction

Run from the repository root. The first command in each pair times a part of the same calculation. The independent growth replay supplies the ordered holdings and sampled census indices. The structural calculation does not use the archived detector. [Growth replay](growth_replay.py)

```sh
ulimit -v 2000000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
d=research/HOLDER-LAW-20261201-001/referee-R1
.venv/bin/python -B "$d/strict_large.py" --start 133 --round 4
.venv/bin/python -B "$d/strict_large.py" --output "$d/strict_large.json"
.venv/bin/python -B "$d/strict_large.py" --min-size 23 --prefix 12 --summary
.venv/bin/python -B "$d/strict_large.py" --min-size 23 --summary --output "$d/strict_large_above_cap.json"
```
