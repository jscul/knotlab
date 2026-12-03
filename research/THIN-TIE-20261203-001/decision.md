# Thin the tied tower back to strictness, and measure the over-tied one — what stands

`THIN-TIE-20261203-001`. An exploratory study of a written thinning rule and one measure (`README.md`); outputs in
`out/`. **Referee pending.** All results are computed (exact SAT readings).

**Answer: the lighter rule was not thinned back to strictness in any run: every knot left spare frees a crossing when
removed, so it cannot go, for every rotation class of the special knot and for whole classes at once. Under the
over-tied rule the least set of knots whose removal frees the top has two knots: some state with the top's readings
equal breaks only two of its 2,304 knots.**

- **Thinning rule A** (the first cover beneath every knot of the tied layer, the seven-knot cover beneath one special
  knot; then drop knots spare at the top one at a time, keeping every crossing bound and never dropping a knot the
  rest forces). For one representative of each of the 16 rotation classes of the special knot, in two orders (by name
  and seeded), thinning stops with 2 to 22 knots still spare after dropping 0 to 8 knots of first covers and none of
  the seven-knot cover; the ends differ between the orders in 4 of the 16 classes, and none is strict. In three classes
  ((0,9,19), (1,10,21), (2,11,18)) no knot can be dropped at all, so no order ends strict there; for the others only
  these orders were run. With the three knots of a rotation class special at once (by name), it stops with 9 to 99
  spare. Every end passes the gate and stays in one shared-pair piece (two in two class runs).
- **Why it sticks.** Every knot left spare at every end (1,241 in all, `why.py`) frees a crossing of layer 1 or 2 when
  removed, and none is forced by the rest. So the top is bound with room to spare while every crossing still needs its
  knots. The excess does not show in the readings of the full stage: they take exactly the tied layer's states (the
  48 bound triples and the six words on the special crossing that `extra.py` reads could not have come out otherwise:
  every block constant satisfies every cover, TAKE-UP's argument). It lies in which contents of the blocks the covers
  accept: by hand (the advisor, unchecked), for the cheapest placement the two spare knots are those with slots 111
  and 220 beneath (1,10,23), and with either removed, eleven knots on six blocks enforce a four-reading relation ("1,
  10, 23 all equal implies 11 equal to them") that keeps the top bound.
- **The over-tied rule's margin** (rule B at height 4, every knot lays the tied layer). No single knot is needed at the
  top (TIE-EVERY), but some state with the top's three readings equal breaks exactly two knots: (13, 94, 193), the
  copy of (4, 13, 22) beneath (1, 10, 21), and (68, 149, 239), the copy of (5, 14, 23) beneath (7, 16, 26); their
  parents share no distinction. Removing that pair frees the top: the least set of knots whose joint removal frees it
  has two knots. This says nothing of how many knots could go together; 1,152 are forced by the others (TIE-EVERY's
  referee). Why two, and which pairs, was not read. Controls: the tied layer itself and the plain substitution P6^4 have states breaking exactly one knot,
  as strict stages must. The referee of TIE-EVERY found 1,152 of the 2,304 knots forced by the others.

## Counts

| Run | Runs | Strict | Spare at the end | Dropped (first covers / seven-knot cover) | Gate | Pieces |
| --- | ---: | ---: | --- | --- | --- | --- |
| Thinning, one special knot, by name | 16 | 0 | 2 to 22 | 0 to 8 / 0 | 16 | 1 |
| Thinning, one special knot, seed 1 | 16 | 0 | 2 to 22 | 0 to 8 / 0 | 16 | 1 |
| Thinning, a rotation class special at once, by name | 16 | 0 | 9 to 99 | 0 to 24 / 0 | 16 | 1 (14), 2 (2) |

| Stage | Knots | Fewest knots a top-equal state breaks |
| --- | ---: | ---: |
| The tied layer S2, height 2 | 48 | 1 |
| P6^4, height 4 (control) | 1,296 | 1 |
| Rule B, S2 (x) S2, height 4 | 2,304 | 2 |

## On the coordinator's question, plainly

Can the lighter rule be pared back to a strict tower? Not by dropping knots: in every run the seven-knot cover leaves
the top bound with room to spare, but each spare knot is still holding up a crossing, so none can go. The over-tied rule
is over-tied by the smallest step: you can take away any single knot and the top stays bound, but there is a pair
whose removal frees it.

What this does not show: that no order of thinning ends strict in the 13 classes where some knot can be dropped (an
exact test was not run); thinning that drops whole crossings (by hand it frees the top) or leaves a crossing free (by
hand all 287 knots then needed: a different kind of tower); anything past heights 3 and 4.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — thin rule A; measure rule B | **Status:** Answered (referee pending) | No thinning run ends strict (48 runs; every spare knot left frees a crossing); rule B's top is freed by two knots at least |
| Local direction — knot thinning of rule A | Practically exhausted | Three classes admit no drop at all; the rest stick with spare knots holding crossings |
| Broader exploration — a strict tied tower past height 2 | Narrowed | The excess lies in block contents the covers accept; refitting the cover where the fit fails is untried |
| Long-term goal — G18 | Obstruction learned | A tie laid on the tied layer leaves the top over-bound in a way thinning cannot undo |

**Next step:** Research directions — recommended: #1, not started (the coordinator asked to keep to this one study).

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed
at the records; its table and odds as it gave them, the steps shortened), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Refit the one cover that holds the two spare knots (the referee's lead, varying the cover with the parent, at the one parent where the fit fails) | 2/3 (3/3 if it repeats at height 4) | 3/3 | Confirm the two spare knots beneath (1,10,23); try the six-knot covers that pass the advisor's hand test, then the record's strict covers in every labelling; read strict, gate, pieces, Q parts and single-knot covers → the spare knots are others, or no cover gives a strict stage | Recommended · awaiting go-ahead |
| 2 | Joining knots at height 3 by sampling and exchange (TIED-COPIES' `near3.py` on the tied layer's substitution) | 2/3 | 3/3 | Pool: knots whose first two members differ in the last digit; 10 and 20 offered, about 1,000 samples each → no strict gate-passing sample in one piece | Alternative · deferred |
| 3 | Rule B thinned in one pass (thinning ends the sameness the Block rests on) | 2/3 | 2/3 | Time 50 knots first; one query a knot, three orders; strict, gate, pieces, reach on the 48 copies → every end keeps spare knots and every copy still stands apart | Alternative · deferred |
| 4 | A middle layer held by a relation no knot states | 1/3 | 3/3 | Special (1,10,21) less both spare knots: 287 of 287 needed with one crossing free; the gate; then first covers beneath it → the top comes free one height up | Alternative · deferred |
| 5 | Leftovers, as one direction | 1/3 | 3/3 | The exact "cannot" test for the 13 classes; freed crossings by name; spare lists for all classes; every least pair of rule B; the least break count at height 6; more seeds | Alternative · deferred |
| 6 | Stop: more orders of this thinning; dropping crossings with their covers; reading tests like `extra.py`'s; more labellings of the one seven-knot cover; uniform rules for "no part apart" | 0/3 | — | — | Alternative · deferred |

The advisor's odds: #1, the two knots as named 85%, some refit strict 35%, strict, gate-passing and one piece 30%,
the same at height 4 10%; #2, a strict gate-passing sample keeping a new joining knot 55%, in one piece 25%; #3, a
strict end 20%, some copy restricted in a thinned end 55%; #4, 287 needed with the crossing free 85%, the top still
bound one height up 60%.

- **#1.** It is the referee's lead (covers that vary with the parent) applied where the fit fails; the thread agrees it
  ranks first. Unchecked: the two named spare knots and the hand test.
- **#2.** TIED-COPIES' `near3.py` already found strict, gate-passing height-3 stages with new joining knots, but none in
  one piece; this widens that pool.
- **Where the thread differs.** Nowhere on the ratings.

**Corrections:** none.
**Goals:** G18 checkpoint row added.
**Assumptions:** A352 added (the thinning rule: what may be dropped and in what order; a scaffold); A351 used.
**Scaffolds:** the thinning rule and its orders (by name, seeded: the ends differ in 4 of 16 classes, none strict), one
special knot against a whole rotation class (no strict end either way).
