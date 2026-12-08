# Can any A454 close within ten births be a paid depth-two join? Contract

Epic `WEAVE-PAID-SEARCH-20261208-001` (`PLANT-WEAVE-JOIN-20261208-001#1`; goal G18), 2026-12-08. The canonical K1–K3 test
is unchanged.

## When this was written

After the reader-graded search had started (`search.py`, 7 births on the 45 stretches of sample 0, 9 on the first) and
after the advisor's check of it, and before the exact search's results beyond 8 births on the first stretch were read.
Already seen when this was written: the reader-graded search on 20 of 45 stretches at 7 births (no depth-two credit); the
exact search on the first stretch to 8 births (no close meets A and B with one free name). Not yet read: the reader runs
in reversed order (22 stretches finished) and every exact run.

## The question

The planted eight-birth A454 join cannot be paid at any of its 52 legal plantings. Can any A454 continuation do it? Search
every legal A454 continuation inside one stretch of six consecutive selvage names of a stored A454 base (the first 60
names of sample 0, read as originals), up to a bound on births, and grade every close that could be the last birth of a
paid depth-two join.

## The search

- **Stages.** Breadth-first over continuations whose births name only the stretch and names born in the continuation,
  each a move of A454's menu (`accretion.Growth`); continuations equal up to renaming new names are merged (`canonical`;
  not a function of the stage, the advisor found, so some stages are kept twice; none is lost).
- **Grading, exact** (`exact.py`, `search_exact.py`). Every close with three upper-born names after two earlier closes,
  with each choice of free name f and operands p, q, is tested exactly over the stretch's 64 patterns of original values
  (the base checked once per pattern) for three conditions every paid close meets: A, four-to-three; B, a pattern where
  every state has p = q and f takes both values (the sibling needs it); C, for each operand, an earlier close holding it
  whose omission returns a state with f at the word's value where the operands are fixed (the part cut needs it). A close
  meeting A, B and C with one free name is a survivor. The test needs no reader and no order of births.
- **Grading, reader** (`search.py`, as launched). Every close with two upper-born names after two earlier closes, read by
  direction 1's reader (A464) along the one kept order; where it credits depth two, the archived paid checks.
- **Controls.** `exact_control.json`: both archived paid depth-two joins (47 originals birth 10, 139 originals birth 10)
  meet A, B and C with their own free name; both planted depth-two credits meet none (their credited free name meets B
  and C, fails A). `control.json`: the reader grader re-finds the two planted credits.

## Reach

Exact: up to 10 births on all 45 stretches of sample 0 at 60 names; up to 9 births on every stretch of samples 1 and 2 at
60 names (a swap of the base). Reader: 7 births on all 45 stretches of sample 0.

## Predictions

| # | Prediction | Credence | Fails when |
| --- | --- | --- | --- |
| P1 | No survivor at up to 10 births on any stretch of sample 0 | 0.6 | any survivor |
| P2 | Some close meets A and B with one free name at 9 or 10 births on some stretch of sample 0 | 0.5 | none |
| P3 | No survivor at up to 9 births on samples 1 and 2 | 0.75 | any survivor |
| P4 | The reader credits no depth-two closing at 7 births on the 45 stretches (advisor: 0.85) | 0.85 | any credit |
| P5 | No reader-graded close is paid (advisor: 0.99) | 0.99 | any |

A survivor stops nothing by itself: it is graded by the reader in every order of its births and by the archived checks; a
paid close is reported at once. An empty search reads "none within this reach", never "never".

## Deviations

- The search was launched before the advisor was consulted. Its check found that the reader search's first reach (7
  births) cannot hold a paid close by its count (seven births at the least, and nine shapes of seven all fail by hand), that
  a four-to-three screen built first tested the wrong free name (stopped, outputs dropped) and that the reader run at 9
  births would take about five hours (stopped after its 7-birth line).
- The ticket's objective named readiness (A471) among the grades; it was not run. Conditions A, B and C replace it: each is
  necessary for the archived paid standard, which is stricter than readiness for this question.
- Reader runs in reversed birth order (sample 0) and on sample 1 were started as scaffold swaps and stopped once the exact
  test made the order moot; the reversed order finished on 22 stretches and is reported as partial.

## Scaffolds

The base (sample 0 at 60 names; swapped for samples 1 and 2), the stretch of six names, the bound on births (10; 9 on the
swaps), the merging of stages, and, for the reader runs only, the reader (A464) and the kept order (swapped once,
partially). One register entry (the reach) is added at the close.
