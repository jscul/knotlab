# Can growth check one layer up? — what stands

`CHECK-ABOVE-20261203-001`. An exploratory study, one main design with a second choice of each scaffold (`README.md`);
outputs in `out/`. **Refereed** ([referee-R1/report.md](referee-R1/report.md)): confirmed with fixes, no Block; the
narrowings are folded in below (3 December 2026, `docs/CORRECTIONS.md`). The advisor was consulted mid-study and at the close (`docs/ADVISOR_HIVEMIND.md`,
3 December 2026): mid-study it checked the dead-end certificate against the code, predicted that states run down to
their last realisation before a run dies, and proposed the bounded reading of the check; at the close it found a defect
in the bounded check (fixed, and every affected run redone), showed that strictness after thinning is nearly forced for
layers of crossing knots, and wrote the directions.

**Answer: as proposed (refuse a birth when some state the layer above allows would lose its last realisation below),
the check lets growth finish a height-2 layer in 1 run of 112, and most other runs provably can no longer finish. Read
with a bound (every state above must keep a realisation in which at most k blocks are not constant), it lets growth
reach the stop with no layout written in (the blocks, the majority reading and the stop are supplied): with births on any knot, 4 runs of 15 at k = 0, and 1 to 5 of 15 or 30 at k = 1 to 3. At k = 0 the bounded
check is a fixed list (the 162 knots on the crossings' blocks), so what finishes there is that list with the gate and
the stop, as a control without the check shows (it binds as often, though only 2 of its 14 binders realise every
state when growth stops); at k ≥ 1 the check admits some knots off the crossings
and does work of its own (held-pair births need k ≥ 1 to leave the founder's pair). No finished layer is strict when growth
stops; thinning makes 76 of 89 strict, and the control's thinning 12 more: 88 strict layers of 30 to 40 knots, every
one different up to relabelling and none of them P6². In them 143 of 528 crossings bind by their own knots and 370 more
only together with the crossing that shares two blocks (15 need other knots too); nine keep knots off the crossings,
and in five of these the rest restricts a pair of copies. The least strict layer of crossing knots has 27 knots. A second
height beneath four finished layers did not finish in any of 50 runs; a strict second height exists under the law, but
forward growth did not reach it.**

- **What the check can refuse** (proved; computed). A stage whose knots each lie on the blocks of one crossing
  realises every state the layer above allows: the realisation with every block constant at its reading breaks none of
  them (the lift TAKE-UP's `proof.md` 165–171 uses). So the check refuses only in a stage that holds, or is born, a
  knot off the crossings' blocks, and there it refuses births on a crossing too. "It can refuse only knots that join
  two crossings", reported at the stock-take, is wrong as worded (Corrections): HELD-TIE's 210 stored forward runs all
  lose states of P6 (first at 19 to 75 knots, the founder counted), and 117 of the 210 first losses are births on a
  crossing's blocks (read again by a second encoding, `out/verify.json`); in 61 of the 105 runs with two births a
  reading the first loss came inside a pair of births, 43 of them a pair of crossing knots (the referee). Few knots are harmless: every one of the 729 knots, alone or
  beside P6², loses no state, and P6² with any one knot added passes the gate (`out/single.json`); no sampled triple of
  knots off the crossings loses one (0 of 3,150 on a common block triple, 0 of 2,000 others); the advisor's four knots
  (0,12,18), (0,13,19), (1,12,19), (1,13,18) lose exactly the 24 states in which blocks 0, 4 and 6 read alike, and no
  three of them lose any (`out/fewknots.json`).
- **Counting every realisation, growth almost never finishes** (computed). Held-pair births drawn evenly over the
  legal ones, the gate and the check read after every birth, from the founder (0, 9, 18): 1 finished run of 112 (139
  knots; thinned in six orders to 40 to 47 knots, never strict). Every second choice fails as well: births on one held
  distinction or on any knot, HELD-TIE's pool, no gate, two births per reading, a founder drawn per run (0 of 15 each);
  a look-ahead (0 of 1); knots off the crossings offered with chance 0.5 or 0.1 (1 and 3 of 15). The gate alone does no
  better under even drawing (1 of 15, losing 34 states). A stuck stage is **dead from above** when even all the knots
  that singly keep every state, added at once, leave a crossing unbound: then no set of further births can finish it
  (`dead.py`; sound because fewer knots realise more and more knots bind more). Of the 111 stuck main runs, 101 are
  certified dead; the first dead prefix comes at 37 to 131 knots (median 58), with no crossing bound in 66 of them and
  one in 28 (213 of 334 over every unbounded arm, the crossing-first stalls included; the referee). Along two dead runs the fewest realisations
  of any state of P6 fall from 1,308 and 600 at 20 knots to 1 or 2 by 40, and at the first dead prefix 42 and 24 of
  the 126 states keep four or fewer (`margin.py`, the advisor's prediction). The check refuses only when some state would have no
  realisation left, and one birth can remove many at once (the four knots above remove 32,768 from each of 24 states;
  the referee); the last realisations are far from constant (7 or 8 of 9 blocks not constant), so they forbid many of the
  knots that would bind the crossings.
- **With a bound, growth reaches the stop** (computed; the table below). At k = 0 the check refuses exactly the 567
  knots off the crossings' blocks (`out/checkbounded.json`: beside the founder it admits 161 knots, all on a crossing's
  blocks), since such a knot reads alike in some state of P6 and so breaks that state's constant realisation; its
  verdicts never depend on the stage, so k = 0 is a fixed list. With births on any knot it finishes 4 of 15 runs from the
  founder and 4 of 15 from a founder drawn among the crossing knots. Offering crossing knots first under the unbounded
  check (q = 0) gives the same runs up to the point where crossing knots run out (any knot 17 of 45, one held
  distinction 10 of 45, held pair 32 of 75), and the control with the gate alone and crossing knots first binds 14 of
  30, of which only 2 realise every state of P6 when growth stops and all 14 after thinning (the referee): at k = 0 the
  finishing is the list's, the gate's and the stop's, and the check's part is to keep every state at the stop. The
  counts against k are not monotone. At k ≥ 1 the
  check admits some knots off the crossings, depending on the stage, and does work. With births on any knot: k = 1,
  1 of 15; k = 2, 4; k = 3, 3. With held-pair births, which at k = 0 cannot leave the founder's pair of copies (0 of
  15): k = 1, 1 of 30; k = 2, 1 of 30; k = 3, 5 of 30; k = 4, 0 of 20. Layers finished at k ≥ 1 keep 2 to 19 knots off
  the crossings after thinning and are strict less often (6 of 15). The bounded check at k = 9 is the check itself (393
  of 393 births read the same as by SAT along nine stored runs). Two first batches of the bounded check were wrong and
  are set aside in `out/superseded_*`: one did not read the founder's knot, and one struck the realisations of a birth
  the gate then refused (the advisor found it); every k ≥ 1 row here is the rerun.
- **The finished layers are new** (computed, exact readings; the 178 finished stages of 89 runs, grown and thinned,
  read again by the second encoding). None of the 89 finished runs is strict when growth stops (the referee). Of 104 finished runs over every arm (the control's 15 bound runs included), 88 thin to a strict layer
  (every knot needed at the top, every crossing bound, the gate passing), of 30 to 40 knots. All 88 thinned layers are different up to
  relabelling (members inside blocks, blocks preserving groups and P6's crossings, groups; `iso.py`: 88 classes; if
  growth weighted the classes evenly, the number of classes would be in the hundreds at least, the advisor's
  estimate), and none is P6² (at most four of a layer's six crossings bind by their own knots; in P6² all six do).
  Across them 143 of 528 crossings bind by their own knots and 370 more only together with the crossing that shares
  two blocks, the tie that TIED-COPIES had to write as a rule (two copies resampled together) and growth here lays
  itself; 15 crossings in nine layers need other knots as well (the referee). Nine layers keep knots off the crossings
  after thinning, and in five of them one or two of the three pairs of copies are restricted by the rest, which TIED-COPIES' Corollary 4 says needs exactly such knots; no layer has all three pairs
  restricted, and copies the rest never restricts remain in 78 of the 88. Strictness after thinning is close to forced for layers of crossing knots (the advisor, by hand): a knot there is needed at the
  top exactly when its pair's other knots no longer bind, and thinning drops every knot whose loss keeps binding and
  the gate, so it ends strict unless it keeps a knot the rest implies. The one non-strict thinning of a crossing-first
  layer holds exactly such a knot ((7,15,26), implied by the other 32). Re-thinned in six orders, 11 of 12 crossing-first
  layers are strict in all six and one in five; the two finished layers with many knots off the crossings, in 0 and 1;
  the 15 finished at k ≥ 1, which keep knots off the crossings, in all six for 2 and in none for 4 (`out/rethin_*.json`).
- **The least strict layer of crossing knots has 27 knots** (computed, exact; the step from pairs to the layer by hand).
  The knots on the crossings' blocks fall into three pairs of crossings sharing two blocks (a_i, b_i with c_i and with
  c_(i+1)); the rest never restricts a pair (any values of group C extend over another pair with a_j constant and b_j
  constant and opposite), so a layer of such knots binds every crossing exactly when each pair's own knots bind its two
  crossings. No set of 7 knots binds a pair (SAT, none of any kind); 8 do (integer program), and none of all 51,678
  binding sets of 8 passes the gate; knots of other pairs cannot repair that (none lies wholly on the pair's
  distinctions), though implied knots added to the same pair can (the referee), so each pair needs 9 knots with the
  gate and every finished, gate-passing layer of crossing knots has at least 27 knots; without the gate the least is 24
  (three rotations of a binding set of 8, strict; the referee). 7,642 of the first 300,000 binding sets of
  9 pass; three rotations i → i + 1 of one make a 27-knot layer that is strict and passes the gate (`out/supplied.json`):
  in each pair five knots bind (i,i,i) alone and four bind (i,i,i+1) only with them. Smaller strict layers than 36 were recorded
  before: a 29-knot one in TIED-COPIES' whole-layer cover samples (`layer_P6_cover_2.json`, row 79; the referee). The
  advisor's search of thirteen studies, which reported none under 36, missed it. Over all 729 knots no lower bound is shown.
- **A second height did not grow** (computed). Beneath four layers (P6² and the 27-knot layer, supplied samples,
  A347; two grown strict layers; HELD-TIE's 48-knot stage was read by its substitution only), births on any knot under the gate and the check at k = 0:
  50 runs (18, 16 and 16 beneath the 27-knot layer, P6² and the grown layers), none finished; every run stuck at 400
  to 534 knots, the gate refusing every remaining knot (all 19,917 such candidates, the referee), with 0.86, 0.76 and 0.81 of the layer-2 crossings bound. At
  height 2 the same law binds 0.86 of its crossings and finishes 4 of 15; with crossings bound independently, 0.86 over
  27 crossings gives about 2 finishes in 100 runs (the advisor's estimate), so these zeros do not show that growth
  cannot reach a second height. The written substitution (P6's cover beneath every knot) is strict and passes the
  gate beneath all three supplied layers (`out/supplied.json`), and a strict, gate-passing stage of crossing knots has
  every order legal under this law (no knot implied by the others, so every part passes the gate), so a strict second
  height is possible under the law; forward growth did not reach one. At height 2, where crossing-first runs stalled,
  the gate refused every single crossing knot left while 3 to 10 pairs of them passed together, none binding a further
  crossing (`cadence.py`, 4 runs).

## Counts

| Arm (births; check; weighting; founder) | Runs | Finished | Strict after thinning | Thinned knots | Knots off the crossings, thinned | Stuck at (knots) |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Held pair; every realisation; even (the main design) | 112 | 1 | 0 | 46 | 24 | 102–162 |
| One held distinction / any knot; every realisation; even | 15 / 15 | 0 / 0 | — | — | — | 100–142 |
| Held pair; every realisation; HELD-TIE's pool / no gate / two births a reading / founder drawn | 15 each | 0 each | — | — | — | 65–359 |
| Held pair; every realisation; knots off the crossings with chance 0.5 / 0.1 | 15 / 15 | 1 / 3 | 0 / 2 | 44 / 31–40 | 13 / 0–8 | 112–149 |
| Held pair; every realisation; look-ahead | 1 | 0 | — | — | — | 127 |
| Held pair; gate only (control); even | 15 | 1 (34 states lost) | 0 | 48 | 29 | 154–174 |
| Any knot / one held / held pair; every realisation; crossing knots first (q = 0) | 45 / 45 / 75 | 17 / 10 / 32 | 17 / 10 / 31 | 30–38 | 0–2 | 114–153 |
| Held pair; gate only (control); crossing knots first | 30 | 14 (none lost a state) | 12 | 31–41 | 0–9 | 149–167 |
| Any knot; k = 0; founder (0,9,18) / drawn on a crossing / drawn from all 729 | 15 / 15 / 15 | 4 / 4 / 1 | 4 / 4 / 1 | 30–34 | 0 | 1–93 |
| Any knot; k = 0; two births a reading | 15 | 1 | 1 | 32 | 0 | 41–63 |
| Any knot; k = 1 / 2 / 3 | 15 each | 1 / 4 / 3 | 0 / 2 / 0 | 36–45 | 3–19 | 95–140 |
| Held pair; k = 0 / 1 / 2 / 3 / 4 | 15 / 30 / 30 / 30 / 20 | 0 / 1 / 1 / 5 / 0 | 0 / 1 / 1 / 2 / 0 | 35–42 | 2–12 | 27–132 |
| Second height (any knot, k = 0) beneath the 27-knot layer / P6² / two grown layers | 18 / 16 / 16 | 0 / 0 / 0 | — | — | — | 400–534 |

Other exact readings: dead from above, 101 of the 111 stuck main runs (202 of 228 over the unbounded arms), first dead
prefix at 37 to 131 knots; the least pair set 8 knots (none of 7; 51,678 of 8, none through the gate); 88 strict layers
in 88 classes; P6², HELD-TIE's 48-knot stage and the 27-knot layer finished, strict and through the gate, with their
substitutions strict and through the gate at height 3 (216, 288, 162 knots).

## Scaffolds (A355)

Every piece the study wrote is named in A355; each was read under a second choice where one ran.
- **The check** (written by us; the law under test). Counting every realisation, it lets almost no run finish under
  every second choice of the other pieces. Under even drawing the gate alone fails too, so the zeros are not the check's
  alone; the certificate shows the check suffices to end a run, not that it causes the end. The bound is a written
  choice; at k = 0 it is a fixed list of knots, at k ≥ 1 it reads the stage. The model is not expected to keep it;
  whether a law can set its own bound is open.
- **Births** (held-pair, one held distinction, any knot): layers finish under all three once the bound or the order of
  offering allows; held-pair births need k ≥ 1, or crossing knots first, to leave the founder's pair of copies
  (TIED-COPIES' Corollary 4). About the model.
- **Weighting** (even over the legal births; knots off the crossings with chance q): offering crossing knots first is
  the k = 0 list by another route. About the list, not the weighting.
- **Gate and cadence** (registered gate after every birth; after every two; none): two births per reading at k = 0
  finished 1 of 15 (its "stuck" is 200 refused pairs in a row, a cap); no gate leaves the unbounded check killing every
  run.
- **Founder** ((0, 9, 18); drawn per run): drawn over all 729 knots, 13 of 15 lie off the crossings and fail the k = 0
  check at once (1 of 15 finished); drawn among crossing knots, 4 of 15, as from the fixed founder.
- **Thinning** (drop a knot while the rest binds every crossing and passes the gate; six orders): close to forced for
  crossing knots (above); for layers with many knots off the crossings it rarely ends strict. The model is not expected
  to keep a thinning rule.
- **The layer above** (P6, a sample, A347) and, at height 3, two supplied samples and two grown layers grown beneath, and three substitutions read.

## On the coordinator's question, plainly

Can a growth law check the layer above and finish layers by itself? As first proposed, almost never: refusing only a
birth that would take away some state's last realisation lets the stage run states down to their last few
realisations, which are far from simple, and by then the knots that would bind the crossings are refused; nearly every
run reaches a point from which no further births can finish the layer. Asking instead that each state above keep a
simple realisation works: growth reaches the stop (the readings take exactly the states above) with no layout
written in, and after thinning every knot is needed and each run's layer is a different one. At the strictest bound that is the same as
allowing only knots on the crossings' blocks, and the check adds nothing beyond that list; with a looser bound it
lets in a few knots that tie pairs of crossings together, and those layers are the newest. A second height did not grow in 50
runs, though one exists under the law.

What this does not show: that a law can set its own bound; anything with a layer above other than P6 at height 2; a
second height by forward growth; that no part stands apart (copies the rest never restricts remain in most layers, and
all three pairs of copies stand apart in every layer of crossing knots); a least layer over all 729 knots.

## Intuitions (not evidence)

- **The repetition code** (the literature's: the binary repetition code of length three is perfect, 2³ = 2 · (1 + 3)).
  Exactly: the realisations of a word of readings are that word with each member repeated three times and at most one
  member changed in each block, 4⁹ per word, and every state below belongs to exactly one word. A knot whose blocks read
  alike in a state needs a changed member among its own; a knot on a crossing forbids some placements. The bound k is a
  decoding radius: the check at k keeps, for every state above, a realisation within k changed blocks. Its test was this
  study's finishing count against k, which is not monotone.
- **A gadget** (the literature's sense: Trevisan, Sorkin, Sudan and Williamson, "Gadgets, approximation, and linear
  programming", 1996): a finished layer implements P6 under majority reading, complete (every state above realised)
  and sound (no state below reads outside it). The advisor's caveat holds: the changed members are shared by every knot
  through a block, so the layer's knots do not compose as gadgets with private helper distinctions do; that sharing is
  what makes the dead ends and the joint binding.
- **Planted against unplanted** (the advisor; recalled from the random-constraint literature, not checked there). At
  k = 0 a birth is kept when it breaks none of 126 fixed realisations, which share their knots and leave exactly the
  162; unbounded, each state's realisations run down to an unrelated last one. Tested: the last realisations at the
  first dead prefix have 7 or 8 blocks not constant, as predicted (5 to 8), but they leave 518 and 567 of the 729 knots
  unbroken against the predicted 231 and 410, so the count's estimate fails while its picture holds
  (`out/last_lifts.json`).
- **No margin.** Counting every realisation, the check refuses only when a state would have none left, like a packing that stops
  only when no piece fits: it jams before it covers. The bound keeps a margin by refusing early.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — growth checked one layer up | **Status:** Answered (refereed, R1 confirmed with fixes, no Block) | As proposed, 1 of 112 runs finish and 101 of the 111 stuck runs are provably dead; bounded, growth reaches the stop (4 of 15 at k = 0, 1 to 5 at k = 1 to 3), none strict at the stop; thinned, 88 strict layers of 30 to 40 knots, all different, none P6² |
| Local direction — the check at height 2 | Narrowed | At k = 0 the check is a fixed list and adds nothing the list does not; at k ≥ 1 it does work but finished layers keep knots off the crossings and are strict less often |
| Broader exploration — a law that checks the layer above at every height | Not reached | 0 of 50 second-height runs finished (the gate stops them first); a strict second height exists under the law |
| Long-term goal — G18 (something new at each height) | Capability gained, one height | Growth makes new strict layers by itself at height 2, including the pair tie and ties across pairs that earlier studies wrote by hand |

**Next step:** Research directions — recommended: #1, not started (one study per go-ahead).

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed
at the records; its odds as it gave them, the steps shortened), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Growth pair by pair: a second and third height with retry confined to the crossings that share two blocks (G18; the owner's tower; 55% for a strict grown second height) | 3/3 | 3/3 | 1,000 runs of one pair alone; check that the layer's rate is the product of its pairs' (0.6³ against 8 of 30); then the second height beneath the 27-knot layer and a grown one with retry inside a pair, thin, read → the product misses the layer's rate beyond sampling, or the gate refuses the union of finished pairs | Recommended · awaiting go-ahead |
| 2 | The layer above as the stage with each block merged: no layer supplied (G18; 15%) | 3/3 | 2/3 | At height 2, births on any knot, the gate at both layers, no P6, 30 runs → the merged layer fills before any crossing binds in every run | Alternative · deferred |
| 3 | A census of strict layers as triples of pair sets (85%) | 2/3 | 3/3 | Sets of 9 that bind a pair with no proper part binding, up to the pair's relabellings; then mix pair sets from different stored layers and read the gate → counts past 10^7 before relabelling | Alternative · deferred |
| 4 | Deaths under the same gate, in place of the stop, the thinning and retry (G18; 35%) | 3/3 | 2/3 | The birth-and-death chain on one pair → two rule variants still strand implied knots | Alternative · deferred |
| 5 | A layer whose three pairs are all restricted (the owner's question of parts apart; 40%) | 2/3 | 3/3 | Knots joining two pairs born after a k = 0 layer finishes, then thinned crossing knots first → 30 layers with none fully restricted | Alternative · deferred |
| 6 | Leftovers, as one direction | 1/3 | 3/3 | The least over all 729 knots (integer program with cuts from SAT); why each 8-knot pair set fails the gate, by kind; 100 more second-height runs | Alternative · deferred |
| 7 | Stop: more unbounded arms under even drawing, larger k, more thinning orders, whole-layer second-height runs with no retry, more layers through `iso.py` | 0 | — | — | Alternative · deferred |

The thread's checks of the advisor's directions:
- **#1** builds on a count the thread checked: held-pair runs at k = 0, which stay inside the founder's pair, bind both
  of its crossings in 9 of 15 (`out/grow_pair_all_k0_c1_qu_f_r_400.json`). "Retry" is a written rule and would be a
  scaffold; the 55% is the advisor's.
- **#2** has no prior run in this study; the advisor's reading that k = 0 holds no knot the merged stage lacks is
  unverified.
- **#3** stands on `least.py` (8 least, 9 the least through the gate) and the hand step from pairs to the layer, which
  the referee is asked to check.
- **#4** stands on the advisor's argument, checked on one case, that thinning ends strict unless it keeps an implied
  knot ((7,15,26) in the one non-strict crossing-first thinning).
- **#5**: every layer of crossing knots has all three pairs of copies standing apart (TIED-COPIES' Corollary 4); here 5
  of 88 strict layers restrict one or two, none three (`out/layers.json`).
- Where the advisor was wrong or loose: at its close reading some rows were still running and two of its tallies used
  the set-aside batch (the k ≥ 1 rows above are the rerun); its count "strict in six of six in 11 of 14" is right; its planted-states estimate of the knots left fails by count (518 and 567
  against 231 and 410) while its prediction of far-from-constant last realisations holds.

**Corrections:** one, logged in `docs/CORRECTIONS.md`: "the check can refuse only knots that join two crossings"
(reported at the stock-take) is wrong as worded; it refuses only where a knot off the crossings is held or born, and
then births on a crossing too (117 of 210 first losses). Not a block. After the referee (R1, confirmed with fixes):
seven narrowings, none a block, logged as one entry: no finished layer is strict at the stop (thinning makes them);
the stop and blocks are supplied; the control's binders mostly lose states before thinning; first losses at 19 to 75
knots; 213 of 334 stalls certified; 370 crossings bound with their partner and 15 needing more; the least layer's
step and an earlier 29-knot strict layer; four layers, not five, beneath the second height.
**Goals:** G18 checkpoint row added (capability gained at height 2; no second height).
**Assumptions:** A355 added (scaffold): the check's reading and bound, births, weightings, cadence, founder, thinning
and the second height's pieces.
**Scaffolds:** the check and its bound k (written; the unbounded check fails under every other choice; at k = 0 it is a
fixed list, so that result is about the list); births (three, about the model); weighting (crossing knots first is the
k = 0 list by another route); gate and cadence; founder (must itself pass the check); thinning (close to forced for
crossing knots; the model is not expected to keep it); the layer above (P6, a sample). Results claimed about the model:
growth with a check read one layer up can finish layers by itself and they are new each run; about the scaffolds: the
rates, and strictness after thinning.
