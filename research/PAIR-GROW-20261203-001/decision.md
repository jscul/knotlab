# Grow the tower one pair of crossings at a time — what stands

`PAIR-GROW-20261203-001`. An exploratory study, one design with a second choice of its written pieces (`README.md`);
outputs in `out/`. **Refereed** ([referee-R1/report.md](referee-R1/report.md)): confirmed with fixes, no Block; the
narrowings are folded in below (3 December 2026, `docs/CORRECTIONS.md`). The advisor wrote the directions at the close (`docs/ADVISOR_HIVEMIND.md`,
3 December 2026).

**Answer: growing one unit of crossings at a time, and growing a stuck unit again, makes layers reach the stop. At
height 2 beneath P6 every layer did, in every arm (30 of 30 each, against about 1 in 3 with one attempt), and the 170
strict layers after thinning are all different up to relabelling, from CHECK-ABOVE's 88 and from P6². At height 3,
beneath four thinned height-2 layers grown here, 7 of 9 layers grown with the bound reached the stop: a second height
reached under written units, retry and stop, binding every crossing of both layers above and keeping every state of
the layer above (by construction at k = 0, whose pool is the crossing knots). None of the seven is strict: after
thinning, 65 to 78% of their knots are needed at the top, so each is the second kind of tower layer (binding, with
spare knots). Even the written substitution (P6's cover beneath every knot) is not strict beneath three of the four
grown layers above, so strictness two layers up depends on the layer above, not only on the covers laid. The third
height did not grow: the one run beneath a grown height-3 layer stopped at the cap of 20 attempts on a unit of 14
crossings; whether a unit that size can finish in more attempts is not measured. Beside the controls: the bound's arm
(crossing knots only) finished 7 of 9, on the same three layers above 4 of 6 against the no-check control's 0 of 6, and
on the one common layer above 1 of 2 against the full check's 0 of 2. The enlarged pool does not forbid a finish: a
legal 365-knot layer with one knot off the crossings reaches the stop and passes even the full check (the referee), so
how often knots off the crossings stop a layer is not measured. At height 2 the control's grown layers lose states of
P6 in 26 of 30, and none after thinning.**

- **Units and retry** (written; A357). A unit is the set of crossings of the layer above joined by sharing two
  distinctions (at height 2, P6's three pairs; at height 3, 11 to 13 units of 1 to 9 crossings; at height 4, 58 units
  of 1 to 27). Births are drawn evenly over the legal knots of the current unit's pool, the registered gate read on the
  whole stage after every birth; a unit stuck before its crossings are bound loses its knots and is grown again, up to
  20 attempts. Units are independent at height 2 (the rest never restricts a pair; CHECK-ABOVE), so a layer's chance
  with one attempt is the product of its pairs' (11 of 30 with the bound, 11 of 30 with no check, 10 of 30 with the full
  check, against 9 of 15 runs of earlier held-pair births in CHECK-ABOVE binding both crossings of a pair).
- **Height 2: every layer reaches the stop** (computed; `out/h2_*.json`). With 20 attempts: the bound at k = 0, 30 of
  30 (3 to 6 attempts over the three pairs), all strict after thinning (28 to 34 knots); no check, 30 of 30, the grown
  layers losing states of P6 in 26, the thinned ones in none, 24 strict; every realisation counted, 30 of 30, none
  losing a state, 24 strict, 27 keeping knots off the crossings after thinning; single crossings as units, 30 of 30, all
  strict; units in a seeded order, 30 of 30, all strict. No grown layer is strict when growth stops; thinning makes
  them. The 170 strict layers fall into 170 classes up to relabelling (`out/iso_h2.json`, CHECK-ABOVE's `iso.py`).
- **Height 3: a second height reaches the stop, not strict** (computed; `out/h3_*.json`). Beneath four grown height-2 layers
  (runs 0, 1, 2 of the bound arm, 33 knots each, and run 0 of the full-check arm, 35 knots), with the bound: 7 of 9
  reach the stop (312 to 378 knots grown, 168 to 189 after thinning), each binding all crossings of both layers above
  and losing no state of the layer above, every knot on a crossing's blocks (both by construction at k = 0), the gate
  passing; 115 to 143 of their knots are needed at the top (65 to 78%), so none is strict. Two stopped at a unit of 8 and of 9 crossings after 20
  attempts. With single crossings as units, 1 of 2 (one crossing failed 20 attempts). The control (no check) finished
  0 of 6, its units of 3 or more crossings failing; the full check 0 of 2, both runs stopping at a unit of one crossing
  that the bound's arm grew in one attempt. Both take knots off the crossings, but that does not forbid a finish: the
  referee inserted (24,51,61) before the first layer's last birth, and the 365-knot layer passes the gate and the full
  check and reaches the stop. The spare knots at the top lie beneath 19 to 25 of the 33 to 35 parents, more often beneath parents
  in units of one crossing whose own knots bind them alone (87 of 219 knots spare in the seven main layers) than
  elsewhere (256 of 1,029; the referee's recount of `spare.py`). The written substitution beneath the same four layers above (`subst.py`) is strict
  beneath the full-check layer (210 of 210 knots needed) and not beneath the three bound-arm layers (168 of 198, 192 of
  198, 192 of 198): beneath a grown layer even the plain cover does not carry strictness up.
- **Height 4: not reached** (computed; `out/log_h4_*.txt`). Beneath the first grown height-3 layer (177 knots, 58
  units of 1 to 27 crossings), with the bound: the first six units done (169 knots; a unit of 10 crossings at its third
  attempt), then a unit of 14 crossings failed 20 attempts in 19.5 minutes. How often a unit of 14 fails 20 attempts is not
  measured; the outcome was decided at the cap. The control was censored at one hour after two units (units of one crossing took 190 and 131 knots: its pool
  lets in knots off the crossings). Thinning at height 4 was not run (about 40 minutes a pass).
- **Big units fail more often** (computed). Successes per attempt at height 3 with the bound over the nine layers:
  units of 1 crossing 43 of 55, 2 to 3 32 of 54, 4 to 7 23 of 79, 8 or 9 5 of 76; at height 4 one unit of 14
  crossings, 0 of 20. No arm repairs part of a unit, so this does not show that restarting whole units is the cause.
  43/55 raised to the powers 8 and 9 gives 0.140 and 0.109 against 5 of 76, and the two units of 8 gave 2 of 44 and 2 of
  6, but these comparisons mix units and stages; dependence between crossings is not measured.

## Counts

| Height, arm | Layers | Reached the stop | Strict after thinning | Knots, thinned | States of the layer above lost (grown / thinned) |
| --- | ---: | ---: | ---: | --- | --- |
| 2, bound k = 0, pairs, 20 attempts | 33 | 33 | 33 | 28–34 | 0 / 0 |
| 2, no check, pairs, 20 attempts | 30 | 30 | 24 | 30–40 | 26 / 0 |
| 2, every realisation counted, pairs, 20 attempts | 30 | 30 | 24 | 30–39 | 0 / 0 |
| 2, bound, single crossings, 20 attempts | 30 | 30 | 30 | 30–35 | 0 / 0 |
| 2, bound, pairs in a seeded order, 20 attempts | 30 | 30 | 30 | 29–35 | 0 / 0 |
| 2, one attempt: bound / no check / every realisation | 30 each | 11 / 11 / 10 | 11 / 8 / 10 | 28–40 | 0 / 0 (no check: 9 of its 11 finishes lose states when grown, 13 of 30 with the runs that stopped) |
| 3, bound, pairs | 9 | 7 | 0 (65–78% needed) | 168–189 | 0 / 0 |
| 3, bound, single crossings | 2 | 1 | 0 (137 of 178) | 178 | 0 / 0 |
| 3, no check, pairs | 6 | 0 | — | — | — |
| 3, every realisation counted, pairs | 2 | 0 | — | — | — |
| 4, bound, pairs | 1 | 0 (6 of 58 units) | not run | — | — |
| 4, no check, pairs | 1 (censored at one hour) | censored (2 of 58 units) | not run | — | — |

## Scaffolds (A357)

- **Units and retry** (written): the second choices ran. Single crossings as units finish every layer at height 2 and
  1 of 2 at height 3; one attempt finishes about a third at height 2. That layers reach the stop is about the retry and
  its cap; at height 4 the cap of 20 decided the outcome. The model is not expected to keep a retry rule.
- **The layer above** (the thinned layer, by a written thinning): height 3 was grown beneath thinned layers only; an
  unthinned layer above was not tried.
- **The pool** (written): the enlarged pool lets the control take knots off the crossings, which costs it its units at
  height 3; at k = 0 the pool is the crossing knots (a fixed list, CHECK-ABOVE).
- **Order of units**: seeded order gives the same at height 2; not varied higher.
- **Thinning** (written): strict at height 2 is close to forced for crossing knots (CHECK-ABOVE); at height 3 it is not,
  and the layers are not strict. Not run at height 4.
- **The layers above** at heights 3 and 4 are grown here; P6 at height 1 is a sample (A347).

## On the coordinator's question, plainly

Does growing a pair at a time, with retries, build the tower? Under written units, pool, order, retry and stop, and
beneath thinned layers, forward growth now reaches a second height, which whole-layer growth had not (0 of 50; strict
second heights had been reached before only by written substitution). At height 2 every layer finishes and each
thinned layer is different. At height 3 most layers reach the stop under the written units and retry, every
crossing of the layer above bound and its every state kept. But those layers carry spare knots at the top, so they are
the weaker kind of tower; and beneath these grown layers even the plain cover laid by hand is not strict, so the
strict kind may need a different layer above. At height 4 the units of crossings that must be grown together get
large (up to 27 crossings), and the one run stopped at the cap on a unit of 14. Keeping to the crossing knots finished
more height-3 layers than the arms that let in other knots (4 of 6 against 0 of 6 on the same layers above), though a
finish with a knot off the crossings exists.

What this does not show: a strict second height grown by the law; anything at height 4 beyond six units; whether more
attempts, or retry inside part of a unit, would finish the big units; growth beneath an unthinned layer, or beneath
P6² by this law.

## Intuitions (not evidence)

- **Rejection against resampling** (the advisor; Moser and Tardos' resampling, 2010, recalled and not checked there).
  Restarting a whole unit is rejection sampling, costing about the inverse of the unit's chance; Moser and Tardos'
  repair redraws only what the failed event depends on. Its criterion (e·q·(d + 1) ≤ 1) is not met at q near 0.2, so
  it promises nothing here, which fits the single-crossing arm: a stuck crossing depends on its neighbours' knots, which
  that arm never redraws. Cheapest test: on a stored stuck stage, discard the knots beneath each crossing sharing two
  blocks with the dead crossing in turn, regrow, and count the crossings that must be grown again per repair.
- **Why height 3 is not strict** (the advisor, by hand, unverified). At height 2 a crossing knot is needed at the top
  exactly when its pair's other knots no longer bind. Two layers up the top is decided by whether a state breaking a
  parent alone, with the top equal, can be given contents the neighbours' knots accept; beneath P6² each pair has
  private distinctions that make this possible, and beneath a grown layer it need not be. So thinning reads crossings
  one layer up and the top is decided two layers up. The referee verified one such obstruction (deleting (17,42,70) in
  the 177-knot layer frees its parent but not the top, its neighbours accepting contents that cover only part of the
  parent's alike readings) but found private pairs not necessary in the advisor's sense: the strict substitution's layer
  above has none of the pairs of distinctions that always occur together in P6². `subst.py`: the plain cover is strict
  beneath P6², the 48-knot and 27-knot layers and the full-check grown layer, not beneath the three bound-arm layers. Cheapest test: this law beneath P6², predicted strict after thinning.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — growth one unit of crossings at a time | **Status:** Answered (refereed, R1 confirmed with fixes, no Block) | Every height-2 layer reaches the stop; 7 of 9 height-3 layers with the bound do, none strict (65–78% needed at the top); the height-4 run stopped at the retry cap on a unit of 14 |
| Local direction — the second height | Narrowed | Binding is reached, strictness is not; beneath these grown layers even the plain cover is not strict (3 of 4) |
| Broader exploration — a tower grown by a law, every height | Not reached | A third height did not grow; big units stop at the cap; the strict kind is not reached at height 3 |
| Long-term goal — G18 (something new at each height) | Capability gained, one height | A law with written units and retry reaches a second height that binds every crossing above and is new each run |

**Next step:** Research directions — recommended: #1, not started (one study per go-ahead; the coordinator asked to stop
at a third height for now).

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed
at the records; its odds as it gave them, the steps shortened), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | What carries strictness up (G18; 75% that most layers grown beneath P6² are strict) | 3/3 | 3/3 | This law beneath P6² (nine units of four crossings), 10 layers, thinned; and, for stored layers, whether a parent's top-equal state can be given contents its neighbours accept → a finished thinned layer beneath P6² keeps a knot needed for a crossing but spare at the top, or fewer than 3 of 10 finish | Recommended · awaiting go-ahead |
| 2 | Strict beneath a grown layer: a parent's knots laid again, kept when its pair's part has fewer spare knots (30% strict) | 3/3 | 2/3 | The substitution beneath the four layers (done: strict beneath one), then sweeps on one pair's part → three sweeps stall above zero spare knots | Alternative · deferred |
| 3 | Repair inside a unit, for the third height (55% that cost stays flat to units of 9; 35% that the height-4 layer finishes) | 2/3 | 3/3 | The dead-end certificate on a stored stuck stage, then repair that regrows only the crossings sharing two blocks with the dead one, on units of 8 and 9 → the cost per crossing doubles from units of 4 to 9 | Alternative · deferred |
| 4 | Births and deaths under one gate, in place of the stop, retry and thinning (30%) | 3/3 | 2/3 | One P6 pair at height 2 → two death rules strand implied knots or never settle | Alternative · deferred |
| 5 | No layer supplied: the gate on the stage with blocks merged (15%) | 3/3 | 2/3 | Height 2, 30 runs → the merged layer fills before any crossing binds in every run | Alternative · deferred |
| 6 | Leftovers, as one direction | 1/3 | 3/3 | Height 3 beneath an unthinned layer; six thinning orders at height 3; why the full check's single crossing fails; CHECK-ABOVE's census by pair sets | Alternative · deferred |
| 7 | Stop: a fourth height; more whole-unit attempts; more height-3 layers by this law hoping for a strict one; the enlarged pool at heights 3 and 4 | 0 | — | — | Alternative · deferred |

The thread's checks of the advisor's directions:
- **#1** rests on the advisor's hand argument (private pairs beneath P6²); `subst.py` fits it (the plain cover strict
  beneath P6², the 48-knot and 27-knot layers and the full-check layer, not beneath the three bound-arm layers); the
  law beneath P6² was not run.
- **#2**: its first step is done here (`out/subst.json`: strict beneath one of four).
- **#3**: the nearest arm on record is single crossings (1 of 2 at height 3; a crossing failed 20 attempts beside
  fixed neighbours), which is why the advisor's repair regrows the neighbours too.
- **#4**, **#5**: carried from CHECK-ABOVE's directions 4 and 2; untested.
- Where the advisor was wrong or loose: its 55% for a strict grown second height after CHECK-ABOVE missed (it says so);
  it was right that "the substitution beneath the same layers is strict" had no row, and the row, once run, is
  "strict beneath one of four".

**Corrections:** none at the close; after the referee (R1, confirmed with fixes) four narrowings and one clarification,
logged as one entry: the second height is under written units, pool, order, retry and stop beneath thinned layers; knots
off the crossings do not forbid a finish (a 365-knot one exists), so "they are what stop layers" is withdrawn; the
spare-knot split recounted (87 of 219); private pairs not necessary; the unit rates as counts and the size-14 failure as
the cap.
**Goals:** G18 checkpoint row added (a second height reaching the stop, not strict; the third height not reached).
**Assumptions:** A357 added (scaffold): units, pools, retry and order.
**Scaffolds:** units and retry (written; second choices run: single crossings, one attempt; layers reaching the stop is
about the retry, and at height 4 about its cap); the pool (the enlarged pool is what stops the control and full check at
height 3); the order (no change at height 2); thinning (strict at height 2 nearly forced; not at height 3); the layers
above (thinned, grown here). The model is not expected to keep any of them.
