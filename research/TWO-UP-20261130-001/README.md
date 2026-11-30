# Two layers up along chains


> **Referee R1: confirmed with fixes** ([report](referee-R1/report.md); notice in [decision.md](decision.md)). A strict witness needs
> 24 distinctions, so the frozen chains of 8 to 11 knots could not hold one; at twelve knots there are zero joins.
> "The advisor showed that the naive form cannot fail" becomes "four unrelated bonds on a 19-knot chain supply a false
> positive under the weaker test".
`TWO-UP-20261130-001`, on the coordinator's go-ahead. A bare chain of eight three-place not-all-equal knots carries the
four-clause step one layer up (`CHAIN-STEP-20261127-001`, refereed, with `why_eight.md`). The question here is whether a
longer chain carries a step two layers up.

## The form (the advisor's strict form, hivemind 2026-11-30)

The advisor showed that the naive form cannot fail: four unrelated bonds on a 19-knot chain pass it. So a **step two
layers up** has six layer-three readings P0, P1, Q0, Q1, R0, R1, each the "both" or "either" of one pair of a step one
layer up. It must meet six conditions:
- **(a) Each relation is a step.** Each of the four layer-three relations (P_i, Q_j, R_k), i = j + k mod 2, is a step one
  layer up: its four alternating bonds are present, exactly one of its three readings is a "both", and dropping either
  member of that "both" lets 111 occur.
- **(b) Roles.** The "both" readings form one whole pair, and the top "both" goes on another pair.
- **(c) No flattening.** It is not one wider step one layer up.
- **(d) The top "both" is needed.** Every triple of the other arrangement takes 111.
- **(e) Locality at every lower layer.** No top reading is a function of any one layer-three relation or any one bond of
  the stage.
- **(f) Laws.** Each law in the witness is needed, and no single layer-three relation needs all of them.

By (a), two of the four relations share one upper reading, so two steps one layer up share one pair of agreement
readings. Their other eight readings must lie on carriers disjoint from each other and from the shared pair.
`twoup.py` counts such **joinable** pairs of patterns. **None joinable rules out the strict step two layers up on that
chain.** If any is found, the full check of (a) to (f) is built for it before anything is claimed.

## Explored before freezing (not evidence)

- Pattern counts on bare chains of 8, 9 and 10 knots: 1, 6 and 15. This agrees with the advisor's formula
  (n − 7)(2n − 15), given without that run.
- The chain of eight: 1 pattern, span 8, nothing shared.

## Frozen predictions (`twoup.py`, `checks.py`)

- T1. A chain of eleven knots carries (11 − 7)(22 − 15) = 28 patterns (the advisor).
- T2. On bare chains of 8 to 11 knots, no two patterns are joinable, so there is no step two layers up in the strict
  form on any of them (the advisor). Mine: no pair of readings lies in two patterns at all.
- T3. On the chain of six, [4 = 5 = 10], [7 = 11 = 12] and [2 = 3 = 8] form a bond that closes through a knot: one
  word missing, pairs free, none read at a knot (the advisor's hand claim).
- T4. On the chain of four, [1 = 2 = 3], [0 = 6] and [4 = 7 = 8] miss exactly 111, with pairs free and none read at a
  knot: one copy of the advisor's counterfeit, which justifies the strict form.

**Not run:** chains of twelve knots and more. The full bond search needs about 25 GB there. The advisor's count argument
(each reading would need eight partners, while a carrier of at most three is reached by at most six) is reported as a
reason, not a proof.

**Rungs (kept apart).** A step two layers up in the strict form would be the tower's further step. It would not be
recursion: recursion needs the upper relations to be again an instance of the input kind, fed back by growth and not by
the thread.

**Scaffolds:** the four-clause form and the strict form, the agreement readings on carriers of two or three (A308,
A309), bare chains, and the length cap of eleven.
**Advisor:** consulted at xhigh before the freeze (answer in `advisor/answer.md`).
**Compute:** chains of 8 to 10 take about 3 minutes. The chain of eleven is estimated at 10 to 30 minutes and about
7 GB. It runs under a 12 GB memory cap and a 60-minute stop.
