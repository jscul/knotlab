# Checking the size-only reader

The [exact replay](check.py) builds the physical incidence tree from the seven opening births, performs the replacements and obtains the two fractions for every named pair by the [older counting procedure](../../TWO-COUNTS-20261212-001/tree/trees.py). The ranks of positions within a producing group are interchangeable. The code computes their ratio once and uses that result with the full multiplicity. This verifies the end-of-round measurements. The [separate physical replay](../spending/check.md) checks the individual paid replacements and the [proof](proof.md) establishes legality in arbitrary subsequent rounds.

Shuffle the individual names in each completed pattern (seed 4380 plus the number of decisions), keeping both measurements on each pair. How the names were made plays no part in the reader. The test for a part uses exchange loss below one half. Within each part the disagreement fraction strictly above one half recovers the sixes, checked against the actual sixes after grouping. The decoding function itself receives just the multiset of sizes divided by six. A separate check confirms the actual continuing six belongs to the set eligible for another round.

All 14 strings of lengths one through three were recovered exactly. The full sizes at these checkpoints are 180, 612 and 1,908 names respectively. These are checks of the schedule and the arithmetic. The result for arbitrary lengths follows from the invariant. [Complete sizes and readings](control.json)

| Original decisions | All part sizes in units of six, including every spare | Eligible sixes |
| --- | --- | ---: |
| XX | 36, 36, 12, 9, 3, 3, 1, 1, 1 | 3 |
| XY | 36, 36, 14, 9, 3, 3, 1 | 14 |
| YX | 52, 36, 9, 3, 1, 1 | 52 |
| YY | 53, 36, 9, 3, 1 | 53 |

The first comparison over one decision took 0.03 s and about 13 MiB. Through three took 6.55 s at 49,212 KiB under a 512 MiB cap. Run from this directory with `timeout 80s prlimit --as=536870912 -- python3 -B check.py 3 | cmp - control.json`. Use 1 instead of 3 and omit the comparison for the pilot.
