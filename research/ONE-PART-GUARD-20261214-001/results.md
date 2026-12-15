# Results

Engine: the KEPT-CHANGES referee engine (`code/ref_engine.py`). Outputs in [results/](results/).

## Free growth reaches wide parts

[groups_first](results/groups_first_1_101_1600.json), [groups_pairs](results/groups_pairs_1_101_1600.json); the largest
number of untouched sixes in one part, over 100 histories per draw:

| Window (births) | First names: largest, median | Histories with 50 or more | Pairs: largest, median | Histories with 50 or more |
| --- | --- | --- | --- | --- |
| 1–200 | 44, 33 | 0 | 53, 46 | 16 |
| 201–400 | 88, 60 | 85 | 102, 91 | 100 |
| 401–800 | 145, 110 | 100 | 199, 179 | 100 |
| 801–1,600 | 267, 205 | 100 | 386, 362 | 100 |

The largest part holds up to 4,162 names under first names and 5,640 under pairs by birth 1,600. These counts test no
relation among the sixes. **The referee checked the guard itself** ([report](referee-R1/report.md)): over 320,000 free
births it found six whole parts that are an exact one-odd guard of three sixes under first names, and none of four or
more under either draw. (My first draft said untouched sixes in a free part are coupled only through its total parity;
the three-six guards show otherwise.)

## The fan-out of a loss on a one-odd guard

After X_n the part divides into n − 2 separate six-name parts and a sixteen, as the record says (checked at every n).

| Groups n | Expansion order | Samples | Family births | Mean direct successors | From spectators | Per spectator |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | oldest first | 100 | 40 | 0.08 | 0.08 | 0.04 |
| 8 | oldest first | 100 | 80 | 0.15 | 0.15 | 0.025 |
| 16 | oldest first | 300 | 160 | 0.52 | 0.50 | 0.036 |
| 16 | newest first | 300 | 160 | 0.41 | 0.37 | 0.027 |
| 32 | oldest first | 300 | 320 | 0.89 | 0.83 | 0.028 |
| 32 | newest first | 300 | 320 | 1.15 | 1.06 | 0.035 |
| 64 | oldest first | 300 | 640 | 2.08 | 1.93 | 0.031 |
| 64 | newest first | 300 | 640 | 1.71 | 1.56 | 0.025 |

([seed 11](results/fanout_breadth_11_100_0.json), [seed 12](results/fanout_breadth_12_300_0.json),
[seed 13, newest first](results/fanout_depth_13_300_0.json).)

* The mean number of later losses that each need X_n grows about linearly with n, near 0.03 per spectator, under both
  expansion orders, and passes one between 32 and 64 groups. At 64 groups a loss has 1.7 to 2.1 direct successors on
  average; the distribution is wide (0 for more than half the samples, up to 40 in one).
* **Corrected by the referee:** my counter took one representative name per side of a loss and missed 41 losing births
  over the 2,200 histories; my "spectator" tag also counted the ten old names left in the sixteen. The referee's complete
  counts give corrected means 0.17, 0.19, 0.54 and 0.45, 0.90 and 1.15, 2.08 and 1.73 (n = 4 to 64), with 1,102 of the
  1,143 successors at 64 groups in spectator families (0.030 per spectator); at 4 groups only 2 of 17 come from
  spectators. The result above one at 64 groups stands.

So neither of the advisor's stops applies: free growth reaches parts with more than 50 untouched sixes, and a loss on a
one-odd guard of 64 groups has more than one direct successor on average.

## Prepared spectators and generations (the advisor's next step)

The advisor proposed laying the doubles before the cross: double the three pairs of every terminal except X_n's two, so
each spectator is released as three sixes with one odd (an 18-name part) whose first cross can need X_n; one level deeper
doubles each of those three sixes again. Generations: the direct successors of X_n, then the later losses that need one
of them (withheld alone, same window rule), then the next. 200 samples per row, seed 41
([prep0](results/generations_prep0.out), [prep1](results/generations_prep1.out), [prep2](results/generations_prep2.out)).

| Preparation | Groups n | Sixes before X_n | Generation 1 | Generation 2 | Generation 3 |
| --- | --- | --- | --- | --- | --- |
| none | 4 | 4 | 0.09 | 0.01 | 0 |
| none | 8 | 8 | 0.18 | 0.01 | 0 |
| none | 16 | 16 | 0.31 | 0.02 | 0.01 |
| one level | 4 | 8 | 1.12 | 0.10 | 0 |
| one level | 8 | 20 | 2.98 | 0.26 | 0.01 |
| one level | 16 | 44 | 7.41 | 0.68 | 0.04 |
| two levels | 4 | 20 | 2.37 | 1.45 | 0.12 |
| two levels | 8 | 56 | 6.52 | 4.14 | 0.23 |
| two levels | 16 | 128 | 14.82 | 9.21 | 0.42 |

* One level of preparation raises the successors to about 0.53 per spectator (from about 0.03) and the mean crosses one
  near four groups, as the advisor predicted (0.3 to 0.5).
* **Depth equals the nesting of the preparation.** Each level of doubles adds one generation of many dependent losses;
  past the prepared depth the next generation falls to near zero. The tree is stored by the preparation and spent by
  growth, not grown by it.
* Not literally replayed (the referee's check covered the unprepared guard); one engine.

## What was not run

Whether free growth makes a guard of four or more sixes beyond the referee's 320,000 births (none seen); draws other
than the family-restricted first names; a literal check of the prepared variants; a fourth generation or a third level
of preparation.
