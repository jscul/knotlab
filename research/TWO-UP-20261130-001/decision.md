# Two layers up along chains: what stands


> **Referee R1: confirmed with fixes, no Block** ([report](referee-R1/report.md)). The counts reproduce (1, 6, 15, 28
> patterns; 0 joins). **But the frozen test could not have failed at 8 to 11 knots:** a strict witness needs twelve
> disjoint carriers of at least two distinctions, so 24 distinctions, and those chains have 17 to 23. The referee ran
> the first chain that fits, twelve knots (25 distinctions): 45 patterns, 10 repeated pairs, zero joins in 360
> comparisons. **And with one reading rule the tower does go on with supplied roles:** on the first three knots of a
> bare chain, the ordered signed majority F(a, b; c) = majority(a, b, not c), applied to the distinctions and then again
> to the readings, gives not-all-equal relations at both derived layers (the top three readings take exactly the six
> not-all-equal words on 54 states), with source and intermediate laws needed; the carriers overlap and the negated
> input is chosen (1 of 243 choices works). **Narrowings:** "does not stack in its own form" becomes "no literal disjoint
> alternating join occurs on the tested chains; the same ordered signed-majority reading gives two successive
> not-all-equal relations there with supplied roles"; the advisor's unqualified "no shared pairs" failed (its disjoint-join
> prediction held); the counterfeit motivates the strict test without singling it out; 25 GB was the estimate for the
> dense implementation (the referee's lean search used about 106 MiB at twelve knots). Credit: the counts at eight and
> nine are the FOUR-CLAUSE replay's and the CHAIN-STEP referee's; a chosen third-layer parity witness is prior work.
`TWO-UP-20261130-001`. Frozen in commit c95734e116. Results are in `out/`. Referee pending.

**Answer: no step two layers up in the strict form on bare chains of 8 to 11 knots.** The form is the advisor's (see
`README.md`). A step two layers up needs two steps one layer up that share one pair of agreement readings, with their
other eight readings on carriers disjoint from each other and from the shared pair. `twoup.py` counts such joinable
pairs of patterns on each chain.

| Knots | Patterns (the step one layer up) | Pairs of readings in two or more patterns | Joinable pattern pairs |
| --- | --- | --- | --- |
| 8 | 1 | 0 | 0 |
| 9 | 6 | 4 | 0 |
| 10 | 15 | 6 | 0 |
| 11 | 28 | 8 | 0 |

- **T1 held.** 28 patterns at eleven knots, the advisor's (n − 7)(2n − 15). At eight to ten knots the counts 1, 6 and
  15 were seen before the freeze.
- **T2 held where it was the advisor's:** no joinable pair on any of the four chains, so no step two layers up in the
  strict form. My addition failed: pairs of readings do lie in two patterns (4, 6 and 8 of them at nine to eleven
  knots), but always with the rest of the two patterns overlapping.
- **T3 held.** On the chain of six, [4 = 5 = 10], [7 = 11 = 12] and [2 = 3 = 8] miss only 111, every pair is free, and no
  knot reads any of them: a bond that closes through a knot, as the advisor said.
- **T4 held.** One copy of the advisor's counterfeit, [1 = 2 = 3], [0 = 6] and [4 = 7 = 8] on the chain of four, misses
  only 111 with pairs free and none read at a knot. So the naive form two layers up can be met by four unrelated bonds,
  and the strict form is needed.

Every excluded value is 1, in every pattern.

**Not run:** chains of twelve knots and more (the full search needs about 25 GB there), and grown stages. The advisor's
count is a reason, not a proof, that longer chains give none either. Each reading would need eight partners, while a
carrier of at most three distinctions is reached by at most six other readings, and in the parity reading all patterns
of the eight-knot kind sit on four spine distinctions whose six disjoint witnesses the chain of eight already uses.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Repetition | met before (`CHAIN-STEP-20261127-001`): many copies of the step one layer up, more with length |
| The tower's further step | **not shown** in the strict form: no join on bare chains of 8 to 12 knots (the referee's twelve is the first that fits); with one ordered signed-majority rule and supplied roles, the referee found two successive not-all-equal layers on three knots |
| The tower's every step | not shown |
| Recursion | not shown. A further step would not be recursion either: recursion needs the upper relations to be again an instance of the input kind, fed back by growth (A333) |

Under A332 (a tower step needs the same reading rule and the same kind of relation at every layer), even the step one
layer up does not count, since it changes its reading (agreements, then "both" and "either") and its relation. That is
the next study's question.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: two layers up along chains | **Status:** STOP (T1, T3, T4 held; T2 held for the advisor's part) | No joinable patterns at 8 to 11 knots |
| Local direction: the tower along chains | Stopped, in this form | No disjoint alternating join on the chains read; one fixed reading rule with supplied roles does stack (referee) |
| Long-term goal: G17 with G18 | Narrowed | The step one layer up repeats but does not stack in its own form |

**Next step:** Continue with the coordinator's next study: the tower with one reading rule at every layer, using block
majorities, on stored grown stages.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | One reading rule at every layer: majorities of blocks of three bound by not-all-equal, made by growth? | 3/3 | 3/3 | Search stored grown stages for three block majorities bound by not-all-equal with a birth's law needed → the first one (then one more round), or a clean none naming the missing ingredient | Next (coordinator's) |
| 2 | Chains of twelve knots and more, with a lean search (transfer matrices for candidates) | 1/3 | 2/3 | Only if direction 1 makes chains matter again | Parked |

**Corrections:** none from this study. The coordinator's two narrowings of the same day are logged separately.
**Goals:** checkpoint row added (G17, G18).
**Assumptions:** A332 and A333 added the same day, on the coordinator's request.
**Scaffolds:**
- The strict form.
- The four-clause form and agreement readings (A308, A309).
- Bare chains.
- The length cap of eleven.

**Advisor:** consulted at xhigh before the freeze. Its predictions T1, T2, T3 and T4 held, and its count argument is
untested beyond eleven knots.
