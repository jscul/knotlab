# Exact pair statistics and future menus through six knots

The [frozen comparison](../instrument.md) samples uniformly from satisfying assignments of the complete physical record and then observes the available names. A pair's statistic is its agreement probability minus its disagreement probability. This census covers every legal six-name history through six written knots after removing permutations of available names within each maker. It permits a maker with one visible name or none.

## Coverage and outcome

| Written knots | Chronological histories | Physical records up to renaming | Records with fewer than two visible names at a maker | Exact table classes up to relabeling | Exact maps of twin blocks | Common-write comparisons by maker |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 0 | 1 | 1 | 1 |
| 2 | 1 | 1 | 0 | 1 | 2 | 6 |
| 3 | 3 | 2 | 0 | 2 | 4 | 24 |
| 4 | 18 | 7 | 2 | 7 | 18 | 123 |
| 5 | 131 | 25 | 12 | 25 | 45 | 382 |
| 6 | 1,063 | 106 | 69 | 106 | 188 | 1,771 |

No two different physical records in the census have isomorphic correlation tables. An invariant of the exact table already separates every pair of different records at each size. All 258 exact maps of the twin blocks and their visible lifts extend to physical relabelings. Seventy records have a symmetry moving at least one twin block. The tests also cover the permutations inside the blocks. There are zero current-menu collisions, zero successor-menu collisions and zero table symmetries that fail to extend physically. At six knots, 37 records have a maker with no visible names, and 32 have a maker with just one and no completely hidden maker.

The 2,307 direct common-write comparisons represent 663,201,648 combinations of an exact visible relabeling and an actual old pair. The number comes from the sizes of the twin blocks and the multiplicity of each choice of makers. Fresh names are mapped in arrival order. Any other bijection of the fresh names is a physical symmetry of their new maker. The canonical representative uses sequential fresh names at each birth. Each member counted as a distinct chronology preserves knot birth order. A physical record may have several such chronologies, and the table classes make no claim to reconstruct this order. [Exact data](results.json)

## Complete assignments and multiplicity

At a maker with $a$ private names, a fixed hidden assignment with $h$ ones leaves private count $k$ available exactly when $k+h$ avoids 2 and 4. Sum binomial coefficients for the number of local completions, and take the signed sums for one specified private name and for two. At a fixed hidden assignment, private names at different makers are independent. The product of the local completion counts is the multiplicity of that assignment. A cross-maker numerator uses the two one-name signed sums in that product. A same-maker numerator uses the two-name signed sum instead. Hidden names shared by the same two knots contribute every orientation, with the binomial multiplicity of their count. Denominator and signed numerators remain integers until normalization.

The exact sums account for 115,429 hidden assignments across all the reached physical records, including all $2^{10}$ choices for each six-knot record. Direct full-assignment enumeration checked 1,868,864 complete candidate words through four knots. All 81 independently projected successor tables through four match the word-level joining and forgetting rule used on later common writes. A second calculation expands each copy into its odd and two constant alternatives. It agrees on all 59 records where every maker has at least two visible names.

Three explicit controls show why these details matter.

- **Physical weights change observed correlations.** The first meeting has 290 full satisfying assignments and 160 distinct visible words. Under complete-assignment weighting the same-maker statistic is $18/290=9/145$ and the cross-maker statistic is $2/290=1/145$. Giving each of the 160 distinct visible words equal weight instead yields $1/10$ and zero.
- **The odd two-name contribution can be negative.** Append `(2,3,10,11,12,13)` after the first write `(0,1,6,7,8,9)` from the seed `(0,1,2,3,4,5)`. Names `(4,5)` of the doubly attached maker have an exact signed numerator of 154 over 2,474. The cases in which that maker is odd contribute a signed sum of −8. The constant-maker terms alone would give 162.
- **Dropping the visibility hypothesis changes the expansion.** Start with the same first two writes and append `(4,6,14,15,16,17)`. Only name `5` remains visible at the seed. Pair `(5,7)` has signed numerator 158 over 21,038 complete assignments. Using the two-visible formula while omitting cross terms from singly visible odd makers would give 162 over the same denominator. The difference concerns the expansion of the statistic. This record's table still identifies its incidence within the census.

## Why the finite comparison covers every relabeling

Two available names are twins when their rows agree on every third name. Any interchange of twins preserves the entire table. Pair values inside and between twin blocks, along with block sizes, determine the table up to arbitrary permutations inside each block. The comparison enumerates every compatible map of the twin blocks. In this census each block consists exactly of the available names of one maker. Within-block bijections are covered by the interchangeable available names, and the physical maps check all permutations of makers with no visible names as needed.

For each block map the checker compares current pair permissions and then all common choices of input makers. After the write, remove the consumed pair from those blocks and include the four fresh names as a block. It checks whether every permitted map of the surviving and fresh names preserves the resulting menu. The retained grouped relations allow detection of a mismatch even if a statistical twin block were to mix physical makers.

Right before the write, a pair is offered precisely when an old missing word and its two-letter change are both missing. The literal successor projection from a fixed old remainder and four fresh letters checks whether every input assignment allowed by the new physical knot is missing from the old list. Old missing words have fixed parity. If the old two missing input assignments are equal, the fresh words excluded are exactly the weights one and three. If the inputs differ, the fresh words excluded have weight two. The exact comparison checks resulting physical permissions, including those on names that have changed their partners since the first menu.

## Finite thresholds and reproducibility

For the tested records, the three successive thresholds $1/512$, $1/192$ and $1/32$ distinguish shares of zero, one and two names between makers, and the same-maker case. They still separate the tested pairs outside the two-visible hypothesis. The smallest exact margin from these thresholds is $19233/30032384>1/1600$. Under the stated independent physical draws this gives a finite sample bound for **those four visible-pair classes**. With at most 16 visible names, $5{,}120{,}000\log(240/\delta)$ observations suffice by the bounded-sign concentration inequality and the union bound. Recovering a maker with no visible name uses the full exact table comparison rather than just these thresholds. The largest denominator in this finite comparison is 1,536,098. Distinct pair values with denominators at most that large differ by at least the reciprocal of its square, giving a conservative separation for identification by the finite catalogue of exact tables.

The computational pilot through four knots, with literal checks through three, took 0.09 seconds. The final run through six knots, with literal controls through four, took 4.97 seconds at a peak of 40,900 KiB under a 384 MiB address-space cap. Each record's exact integer moments, sample counts, automorphism coverage, ranges and concrete controls are in [results.json](results.json).

```sh
prlimit --as=402653184 .venv/bin/python -B research/PAIRED-STATS-20261211-001/census/census.py --max-size 4
prlimit --as=402653184 .venv/bin/python -B research/PAIRED-STATS-20261211-001/census/census.py \
  --max-size 6 --literal-size 4 --output research/PAIRED-STATS-20261211-001/census/results.json
```

The comparisons here end at six written knots, with menus also checked after one common successor write at that bound. No distribution on histories was used. The sample thresholds in this section apply only to the complete bounded roster tested here.
