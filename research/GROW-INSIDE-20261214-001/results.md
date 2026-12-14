# Does a condition grow when births keep landing inside it? Results

Exact on the stated runs under the [frozen design](instrument.md). Code: [`code/inside.py`](code/inside.py),
[`code/prime_check.py`](code/prime_check.py). Raw: [results/](results/).

## Three choices of inside births

| Rule (a scaffold) | Runs | Dissolved | Censored at the size limit | Through 30 births |
| --- | ---: | ---: | ---: | ---: |
| uniform pair inside the condition | 200 | 140 | 58 | 2 |
| two names of the newest six | 50 | 0 | 50 (by birth 4 or 5) | 0 |
| the two oldest names | 1 (deterministic) | 0 | 1 (at birth 29) | 0 |

**Uniform inside births dissolve the condition at a steady rate.** Among runs still holding a condition, the chance of
dissolving at the next inside birth is 0.07 to 0.09 from birth 3 to 8 and varies afterwards (0.03 to 0.17 on the few
runs left; the referee's counts), with no sign of falling to zero within 30 births: by a survival estimate that allows for the censored runs, half dissolve by birth 11 and 64% by
birth 16. While a condition lasts it grows by four names per
inside birth in 1,915 of 2,272 steps; in 283 it grows by two (the birth also releases an opposite pair from it), and in
the rest it narrows or switches to another condition. Widths of surviving runs: mean 28 at birth 5, 43 at 10, 74 at 20.
The runs produced 1,267 different relation signatures; since a signature includes the counts of variables and words,
this counts sizes as much as kinds. The condition is re-chosen as the widest joint block at each birth, so a run can
switch to a different, disjoint condition (the referee's sample 35).

**The oldest order carries one condition upward without dividing.** Paying the two oldest names each time, the
condition grows by exactly four names per birth, from 10 to 126 names by birth 29, and never divides; an exhaustive test
of every split of its variables finds it prime at every birth through 17 (up to 15 variables), the cap of that test;
the referee's exact factoring extends this through birth 41, and its proof covers every finite birth (below). It
repeats with period three. At births 2, 5, 8, …, 29 it is a relation on the parities of 3, 5, 7, …, 21 untouched sixes
alone, with 7, 24, 82, 279, 952, 3,234, 10,935, 37,296, 126,630 and 427,923 words: each two further sixes multiply the
words by 3.38 to 3.42. A new signature appears at every birth, but these are one family growing by one step each period.

**The newest order** pays inside the six made by the previous birth, which turns four more names explicit at each
birth; this implementation reaches its size limit by birth 4 or 5. The referee's decision diagrams follow it through
birth 30 (130 names, one prime condition) and prove it for every finite birth.

## Referee (R1) and advisor: what the growing condition is

Both read the same structure from the law, independently ([referee](referee-R1/oldest.md),
[newest](referee-R1/newest.md); the advisor's close is logged in `docs/ADVISOR_HIVEMIND.md`). Paying a six with parity
*p* by three births inside it, issuing sixes of parities *a*, *b*, *c*, leaves *p* = 1 + *a* + *b* + *c* and the clause
"not all of *a*, *b*, *c* odd" (if all three were odd, every paid pair would be equal and one completion would make the
old six constant). So along the oldest order the condition is one such clause for every six paid off, with that six's
parity rewritten through its three successors: the relation the seed leaves on its sixes, repeated at every
generation. Counting words with a paid six's bit 0 or 1 as (*p*, *q*), and (1, 1) for an untouched six,

*p* = *q*₁*p*₂*p*₃ + *p*₁*q*₂*p*₃ + *p*₁*p*₂*q*₃ and *q* = *p*₁*p*₂*p*₃ + *q*₁*q*₂*p*₃ + *q*₁*p*₂*q*₃ + *p*₁*q*₂*q*₃,

which reproduces all ten counts above. Along the newest order the counts follow *a*′ = 8*a* + 8*b*, *b*′ = 6*a* + 8*b*
from (16, 14), so the totals satisfy *N*ₜ₊₂ = 16*N*ₜ₊₁ − 16*N*ₜ (30, 448, 6,688, 99,840, …). In both orders the condition
is prime at every finite birth: any two variables can be fixed against the rest so that exactly one of their four
settings is excluded, which no product allows. Growth needs every birth to take both names from one six; paying the
smallest and the largest name of the condition also stays inside it and dissolves it at the fourth birth.

The referee also corrects two scores below: P2 fails (uniform inside births add two names in 283 steps) and P3 fails
(along the newest order the signature changes at every birth).

## How often the plain weighting makes such a run

Under a uniform name then a uniform partner over the whole family, from the same start (2,000 runs of 30 births):

| First k births all inside the condition | k = 1 | 2 | 3 | 5 | 10 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Share of runs | 36.1% | 17.1% | 10.4% | 3.25% | 0.20% |

Over all 60,000 births, 4.5% land inside the condition. The widest condition reached in 30 births is below 50 names in
1,997 of 2,000 runs (widest seen 66). The proved growth uses births that take both names from one six (the advisor reads every other inside birth as
shortening a clause; unverified in general). Such a birth has chance at most 5/(*N* − 1) under the plain weighting in a
part of *N* names, so long growing runs need ever rarer births as the part grows.

## The predictions

| Prediction | Outcome |
| --- | --- |
| P1 no dissolution under oldest and newest; at least a third dissolve under uniform | Held: none and none (both censored); 70% under uniform |
| P2 exactly four names per inside birth while a condition holds | Held for oldest; failed for uniform (two names in 283 steps) |
| P3 newest settles within ten births; oldest a new signature nearly every birth | Failed (referee): newest changes signature at every birth; oldest held (29 of 29) |
| P4 plain: first ten births all inside below 5%; widest below 50 in 90% | Held: 0.20%; 99.85% |
