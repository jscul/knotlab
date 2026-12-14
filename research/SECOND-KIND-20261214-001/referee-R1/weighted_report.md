# Independent weighted survey of closed sets

Every surveyed closure and part had two nonempty missing-word fibers, one per
parity, and an empty fiber. This held in all 59,661 observations that met the
frozen inside-birth criterion and in 207,544 additional observations with no
inside birth. Each observation is one closure in one part with unpaid names
both inside and outside it. A surviving closure can recur at later surveys.

| Weighting | Samples and survey times | With an inside birth | Before an inside birth |
| --- | --- | ---: | ---: |
| Uniform name then uniform partner | Five histories of 2,000 births, every 50 | 1,659 | 48,748 |
| Same-six choice with chance 0.5 | Five histories of 2,000 births, every 50 | 12,627 | 60,713 |
| Seed and issued six, inside chance 0.5 | 300 histories of 40 further births, every birth | 7,510 | 310 |
| Seed and issued six, inside chance 0.8 | 300 histories of 40 further births, every birth | 6,826 | 93 |
| Two issued sixes, inside chance 0.5 | 300 histories of 40 further births, every birth | 7,629 | 333 |
| Two issued sixes, inside chance 0.8 | 300 histories of 40 further births, every birth | 6,711 | 78 |
| Two issued sixes, uniform eligible pair, inside chance 0.5 | 150 histories of 40 further births, every birth | 3,424 | 150 |
| Uniform name then uniform partner | One history of 6,000 births, every 100 | 1,353 | 43,701 |
| Same-six choice with chance 0.5 | One history of 6,000 births, every 100 | 11,922 | 53,418 |

All samples finished. In 28,651 eligible observations, the root paid names
of two different issued sixes. The largest eligible observation was in a part
with 8,898 unpaid names. The 2,000-birth histories and the two targeted seed and
issued-six weightings give 28,622 eligible observations comparable with the
authors' 25,027 reported observations. Their targeted source loop also
surveys before the first inside birth, while the frozen checker calls for a
prior inside birth. The table shows both populations. The author-seed replay
is a separate check.

For the same-six weighting, choose a part and issue cohort uniformly from
those with at least two unpaid names, then choose a pair uniformly in it.
The initial seed names form one cohort as in the study's implementation.
Without the same-six choice, choose a uniform name and a uniform other name
in its part. The targeted histories begin by paying `(1, 2), (3, 9)` for
the seed and issued-six case, or `(1, 2), (3, 4), (9, 15)` to pay names
from two genuinely issued sixes. The last listed payment in each prefix
issues the target six. In subsequent births the inside chance chooses between
payments wholly inside and wholly outside its closure. The source weighting
chooses an eligible part uniformly and then a pair uniformly in it. The
uniform-pair check weights eligible parts by their numbers of eligible pairs.

The survey used the earlier independent referee's parity tables for the
part's missing words. Once all names of a branch are given, its one shared
auxiliary bit is forced by parity. Both values have valid words in a
normalized branch. Entirely inside or entirely outside branches therefore
contribute one bit to the exact calculation. On tables that still involve
both sides, the counter keeps each assignment profile by parity and which
excluded rows it matches. It combines these profiles into a canonical
decision diagram over the outside choices and compares the resulting missing
word sets for equality. It counts empty fibers, including infeasibility
within entirely inside branches. The calculation admits arbitrary splits
and uses no closed-set bound. All 580 direct expansions of small part tables
agreed, and two whole jobs repeated with identical counts and history
digests. [Counter](weighted_fibers.py)

For a control with four names taken from the original eight, the algorithm
and direct expansion both find four nonempty fibers. For a closed-set
control, pay `(1, 2), (3, 9), (15, 16)`. The second birth issues the target
six and the last birth pays two of its names. The unpaid names in the
closure are 17 through 26. Enumerating all values of the six paid names in
the four literal knots gives the all-zero inside word an empty fiber. The
inside word with just 21 and 22 set to 1 has the same parity and a fiber of
450 outside words, including the word with ones at 4, 10 and 11. The odd
inside word with ones at 17, 21 and 22 also has a fiber of 450 words,
disjoint from the even fiber. Parity determines the nonempty residual,
conditional on the inside word having any missing completion. [Literal
controls](weighted_controls.json)

The filenames and each JSON record identify the seed and parameters. Each
Python command ran from the repository root under the same resource cap.
An example run and the literal controls can be reproduced with these commands.

```sh
timeout 1200 taskset -c 1 prlimit --as=8589934592 -- .venv/bin/python -B \
  research/SECOND-KIND-20261214-001/referee-R1/weighted_fibers.py plain --seed 1401
timeout 1200 taskset -c 1 prlimit --as=8589934592 -- .venv/bin/python -B \
  research/SECOND-KIND-20261214-001/referee-R1/weighted_controls.py
```
