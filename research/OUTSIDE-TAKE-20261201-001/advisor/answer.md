False success
Advisor's answer for `OUTSIDE-TAKE-20261201-001`. I ran nothing. Tags: **[read]** = opened at the cited place; **[by hand]** = my derivation, unverified; **[guess]** = prediction.

## Change before freezing

1. **The 24-knot control does not fit your time limit.** [read] `out/controls.json`, `four`: 28,606 strict bound triples, 79.79 s, against the 60 s alarm (`outside_take.py` 173, 192). The file predates the current `controls.py`: both carriers show `"two-layer screen": "undecided"` and there are no "own grouping" keys. It does not show the 36-knot carrier passing the screen.
2. **M1 is the twin of the wrong form.** [read] Pilot starts with a strict bound triple: MN 7 of 30 (395, 475, 484, 1235, 2995, 3425, 3552), MO 1 of 30 (1014), M1 0 of 30. The choice carries the result, not the ration. Add FLOOR1 with NEWEST.
3. **Count carriers, not triples**, and replace "every law of the stage needed" (question 3).

## 1. The law and its traps

- **MET is the right law.** [read] `definitions.md` 148, `pm.py` 688–715: it uses no birth record, both clauses take outside the parents, and the referee has replayed it.
- **IMPLIED is not a trap.** [read] `pm.py` 59, 947–953: `implied` is set only under parity. Drop it from the forms' names.
- **The guard is not a trap.** [read] No guard outcome, residual stall or unfinished screen in the 90 pilot records.
- **Zero-fresh joins.** [read] `pm.py` 121–124, 996: FLOOR0 and FLOOR1 differ only at births of three or more inputs (a join that takes, a join of three or more parents). Such a join is a law laid on old distinctions, which is already known to make first layers. The free control is to record the kind and fresh count of every needed birth.
- **Most MN hits are not of that kind.** [read, then arithmetic] At 475, 484, 2995, 3425 and 3552, MN's knot and distinction counts equal M1's in every round. Where I read the takes (2995, 3425, 3552, rounds 2–6), each birth has one loose input, one take and one fresh distinction. Only 395 is clearly a zero-fresh join, and 1235 may be.
  - [guess] FLOOR1 with NEWEST reproduces those five and loses 395.
- **The choice is the trap.** [by hand; agrees with the pilot's holder counts; births' inputs not opened]
  - On a lone chain of one-parent births, NEWEST settles to K_t = (f_{t−1}, f_{t−3}, f_t). Eight single-chain MN runs stay at most holders 3.
  - OLDEST alternates between the two oldest eligible distinctions; most holders rises by one every two rounds.
  - Both are repeating patterns (A333's first rung), and both read the start's numbering (`definitions.md` 87).
- **Controls for the choice**, all on the unchanged engine:
  - `from_stars(reverse_names=True)` on MO (`pm.py` 320–330).
  - A choice that does not use the names: BY-COUNT, or a seeded `ctx['chooser']` (928–929).
  - The bare chain of laws (f_{t−3}, f_{t−1}, f_t) to length 30, read once. If it binds by itself, MN's first layer is a statement about one pattern, and two layers on a single chain can be decided exactly.
- **The knot test is not run.** [read] `definitions.md` 273–274 asks for it at every round under FLOOR0. Check that each needed law keeps exactly its own relation on its places.

## 2. The two-layer screen

- **Inside your definition I find no false negative except the budget.** [by hand] "Bound" is read on the image, so an exactly not-all-equal crossing triple is in T however it is carried. The cut is sound because the stage's image lies inside the free model's. This is not a proof of the code.
- **A top it drops.** [by hand, not run]
  - Take the 36-knot carrier and remove the components on (2,5,8) and (2,5,6).
  - For i = 1, 2, 3 add (x_i, y_i, a), (x_i, y_i, b), (a, b, c), (a, b, d), (c, d, x_i), with fresh a to d, x_i in block 2 and y_i in block 5. This forces m_2 ≠ m_5.
  - The top then takes exactly the six words, but only four crossing bound triples exist and they hold neither block, so the screen returns nothing.
  - Under A332 a tie is not the same kind of relation, so this is a near miss, not a hit. It should still be reported: run the exact top check on every nine-block grouping placed with four or more triples.
- **A top it wrongly admits.** [read] Nothing tests strictness one layer up: a bound triple of T with two blocks in one upper block.
- **"U holds all nine readings" is stricter than the first layer's own standard.** [read] Gap A triples count at layer one (`TWO-STACK` decision 38). The 24-knot carrier's crossing triples each read third members their four needed laws do not hold (`controls.py` 12–15). Freeze two named classes, covering (five or more) and six-reading (four triples in the Pasch pattern), and say beforehand which one is the rung.
- **Censoring.** [read] Reader and screen share one alarm. The unread MN stages (1235 and 3425, round 6) are the ones with the most triples. Split the budgets and log the triples found before a timeout.
- **Cheap sign to log per stage:** the number of blocks lying in two triples whose other four blocks are pairwise disjoint.

## 3. The standard

- **"Every law in the connected part" changes nothing.** [read] Census starts are connected (`forbid.py` 73) and every birth holds a loose distinction of each parent (`pm.py` 848–854).
- **Proposed: the needed laws N alone forbid 000.** This costs one more SAT call. [by hand] It holds exactly when the triple is strict-bound with every law needed on the stage N. If N does not bind there are several least sets; report that and pick none.
- **Controls to run:** G5 and C6 should pass, Gap A should pass with its four laws, and the `four` triples with three needed laws should fail.
- **Count distinct N per stage.** The 2, 7, 32, 72 is probably a few carriers with free third members. [guess]
- **Two more columns:**
  - "full": N holds all nine read distinctions.
  - "born": N is all births. [read] MN start 395, round 4, needs laws 4, 5, 7–13 and reads distinctions 10–18.

## 4. Predictions

[guess, weakly held] Shares of funded starts of the seeded sample by round 6, on stages read.

| | MO | MN | M1 | FLOOR1 with NEWEST |
| --- | --- | --- | --- | --- |
| (a) a birth needed | 2–8% | 15–32% | 0–1.5% | 10–27% |
| (b) bound by N alone, a birth in N | 1–7% | 10–28% | at most 1% | 7–24% |
| (b) born carrier | at most 1% | 1–7% | none | 1–6% |
| every law of the stage needed | none | none | none | none |
| (c) covering candidate | none | none (my credence for one or more: 5%) | none | none |
| (c) four triples in the Pasch pattern | none | none (15%) | none | none |
| (d) hit | none | none (3%) | none | none |

The hivemind has one consultation entry and one standing fact on `pm.py`, both marked unverified.
