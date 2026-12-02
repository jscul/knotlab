# Births on one held distinction against births on a held pair — what stands

`ONE-HELD-20261202-001`. An exploratory study, not frozen (`README.md`); proofs in `proof.md`, results in `out/`.
> **Referee R1: confirmed with fixes, one Block.** The one-knot growth of the built strict tower stands at every height,
> rechecked with the referee's own code (the registered reader on every prefix through height 3, deletion witnesses
> through height 4, a stress check at height 5).
> - **Block:** the headline "on every whole tower of one pattern the obstacle is the proposal" was false. For patterns
>   connected by shared pairs, T7 among them, the gate blocks every proposal from height 3. Theorem 2 already said the
>   cause depends on the pattern; the headline now says so.
> - **Narrowings:** Theorem 2's first case is about a faithful start missing a member of the eight-law set (a supplied
>   247-law start grows T7^3 by held pairs); its second case uses only tower laws; Lemma 1 needs a faithful final stage;
>   "the order needs no supplying" holds once the tower is supplied; the census's scope (one slot per group, all nine
>   slots); the first-layer ranking depends on the bias; the weighting's footing; the controls' wording; the readers'
>   coverage; credit.
> - **Upgrades (the referee's proofs):** the second six-law class is strict at every height; every one of the 59,994
>   open patterns grows by one-distinction births at every height (no law is implied by the others). The fewest outside
>   knots for held pairs to hold every law are 8 at height 2 and 26 at height 3.
> [Referee report](referee-R1/report.md) · `docs/CORRECTIONS.md`, 2 December 2026.

**Answer: yes for the built strict tower. There, changing the proposal suffices: the gate refuses nothing, and held
pairs cannot join the tower's parts. On patterns connected by shared pairs, such as T7, it is the other way round: from
height 3 the gate blocks every proposal from one knot.** (A strict two-layer stage that chooses covers crossing by
crossing is another matter: see "How this fits with STRICT-FORM".)
- **One-distinction births grow it.** Under the registered gate, with births allowed to reuse one held distinction, the
  built strict tower grows from one knot. That is TWO-STACK's six-law stock-take pattern P6, substituted into itself.
  - **Computed:** at heights 1 to 4 (6, 36, 216 and 1,296 laws), every prefix passes the gate. The registered reader
    checked every prefix through height 3. At height 4 the fast gate checked every prefix; of 26 scheduled prefixes the
    registered reader checked 1 and 51, the exact reader the other 24, and the whole stage separately.
  - **Proved for every height and every such order** (proof.md, Theorem 1), and checked on 20 random orders each at
    heights 2 and 3.
  - **Strict:** each stage meets A339's strict reading. Every law is needed at the top, every crossing is bound, and the
    crossings alone bind each next layer (computed at heights 1 to 4; proved for every height by the TWO-STACK referee).
  - **One-knot strict stages under the registered gate:** whole stock-take towers with one-distinction births, and
    STRICT-FORM's separate 44-law two-layer stage with held pairs. (The 36-law carrier had grown before from nine
    supplied knots, the TWO-STACK referee.) The pattern is supplied; once it is, any order adding a law that meets an
    earlier one works.
- **Held-pair births cannot grow it whole.** The tower falls into 3^h parts of 2^h laws under shared pairs. From one knot
  held-pair births reach 2, 4, 8 and 16 laws.
  - **Outside knots.** With knots outside the tower they can carry a pair from part to part and hold every law. This
    construction uses 16 outside knots at height 2 and 52 at height 3 (52 and 268 knots in all), every prefix faithful;
    8 and 26 are the fewest (the referee).
  - **Not strict.** The outside knots are needed for nothing at the top, so those stages are not strict.
- **T7 is the other way round (the control).** One-distinction births do not help T7's tower. It is refused at its 44th
  law at height 3, because it holds sets of laws that imply one another. These block every order whatever the proposal
  (proof.md, Lemma 1).
- **In general, held pairs and the gate exclude each other on whole towers** (proof.md, Theorem 2). This is about
  growth from one knot using only tower laws, for patterns holding two slots of each group.
  - **Connected by shared pairs:** if a pattern's laws are connected by shared pairs, its tower holds such a set from
    height 3, and the gate blocks it under any proposal. Here the gate is the obstacle.
  - **Not connected:** otherwise held-pair births never grow its tower whole. Here the proposal is the obstacle.
- **The census.** Take the five-, six- and seven-law patterns with one slot from each group per law that hold all nine
  slots, are faithful and bind their top:
  153,738 in all (324, 11,124 and 142,290; eight-law patterns are reported below).
  - **Connected by shared pairs:** 1,728, all seven-law, in two classes up to relabelling (T7's, 1,296, and one of 432).
    Both are strict at height 1, and neither at height 2 (12 and 4 laws needed at the top). So held pairs grow no whole
    strict tower of these sizes at any height from 2 up.
  - **The rest are not connected by shared pairs.** Of them, 59,994 are open to one-distinction births: connected by
    shared distinctions, with no self-forcing set at heights 2 and 3. They fall into 63 classes. The referee proves they
    grow at every height: some group has no two laws differing only there, so the other two slots identify a law and a
    deletion state frees it alone. Strictness is a separate matter.
- **Four classes give strict towers through height 3, and one-distinction births grow each from one knot.**

  | Class | Patterns | Laws at heights 1, 2, 3 | Every height |
  | --- | ---: | --- | --- |
  | Five laws: (0,3,6), (0,4,7), (0,5,8), (1,3,7), (2,4,6) | 324 | 5, 25, 125 | not shown |
  | P6, the built tower | 108 | 6, 36, 216 | proved (TWO-STACK referee) |
  | Six laws: (A_i, B_i, C_j), j in {6,7}, {6,7}, {6,8} | 324 | 6, 36, 216 | proved (the referee; deletion states checked through height 4) |
  | Seven laws (`strict_open.json`) | 324 | 7, 49, 343 | not shown |

  - **The five-law tower is the smallest.** No two of its laws share a pair, so held-pair births cannot make even one
    birth from it.
  - **The other open classes are not strict:** 12 of the 63 are strict at height 1, these 4 at height 2. (The referee's
    recount of all 38 classes strict at height 1, open or not, agrees.)
  - **Scope.** Admitting patterns whose majority inputs are not all held adds 92,745 more faithful top-binding five- to
    eight-law patterns, among them an eight-slot six-law class that passes the deletion reading through height 3 (the
    referee); they are outside this census.
- **Eight-law patterns:** 673,326 hold all nine slots, are faithful and bind their top, and none is strict even at
  height 1 (`patterns8.json`). So no eight-law pattern of this kind gives a strict tower. Least covers of eight laws
  that are not faithful, or hold fewer slots, are outside this count.

## How this fits with STRICT-FORM

The study `STRICT-FORM-20261202-001`, running the same day, reports a strict two-layer stage of 44 laws grown from one
knot under the registered pair rule. The coordinator relayed it as computed and checked, not yet refereed. Its laws are
drawn from the 189 laws under T7's seven crossings: under each upper law, any law with one member of each of its three
blocks. Every birth shares a pair with an earlier knot, and every prefix is faithful. Each crossing is bound by its own
laws, those crossings alone bind the top, and all 44 laws are needed at the top.

The two results fit together, because they are about different kinds of stage:
- **Whole towers of one pattern.** Theorem 2 concerns P^h, the same cover under every upper law at every height. There
  held-pair births and the gate exclude each other from height 3. For P6's kind, held-pair births fail even at
  heights 1 and 2, since the tower splits into parts under shared pairs.
- **Stages that choose covers crossing by crossing.** STRICT-FORM's stage chooses each crossing's cover from a larger
  pool, so different crossings use different covers. Theorem 2 says nothing about such stages, and held-pair births do
  reach a strict one at two layers.

So for whole towers of one pattern the obstacle is the proposal or the gate according to the pattern's kind, and
neither result covers strict two-layer stages that choose covers crossing by crossing. Whether
held-pair births can reach a strict stage at three layers by choosing covers is open. TAKE-UP's statement that no subset
of the 49-law stage is strict on T7's blocks concerns that pool only; STRICT-FORM's wider pool is not covered by it.

## Controls

| Start | Height | Laws | One held distinction | Held pair | Readings |
| --- | ---: | ---: | --- | --- | --- |
| P6 (the built tower) | 1, 2, 3, 4 | 6, 36, 216, 1,296 | all, every prefix faithful | 2, 4, 8, 16 | strict |
| P6, held pairs with outside knots | 2, 3 | 36 + 16, 216 + 52 | — | all tower laws, every prefix faithful | outside knots needed for nothing: not strict |
| Two relabelled deletions of P6, with different chosen founders | 1, 2, 3 | 5, 25, 125 | all | 1 to 8 | top and designated crossings take all eight words |
| T7 | 2 | 49 | all | all | 12 of 49 needed at the top: not strict |
| T7 | 3 | 343 | refused at the 44th law | refused at the 46th | blocked under any proposal (a set of 247 laws that imply one another) |
| TWO-STACK's 24- and 27-knot strict carriers | 2 | 24, 27 | not faithful (24 implied relations each) | not faithful | no proposal grows them |

- **P6 less one law** grows just as easily, while its top and designated crossings take all eight words. (Its outcome is
  predetermined: every part of P6^h is faithful, as the referee notes.) So "grown at every height" says nothing by
  itself, and the
  result rests on P6's strictness (the TAKE-UP analogue of K27).
- **TWO-STACK's three built strict carriers.** The 36-knot one is P6^2. The other two imply relations no knot holds, so
  the gate refuses them under any proposal.

## How often (first layers only)

The chance that the first proposals make a strict first layer, all kept by the gate (`onelayer.py`, 200,000 samples per
cell, seed 20261202):

| Weighting | b | Six knots (first 5 proposals) | Seven knots (first 6 proposals) |
| --- | ---: | ---: | ---: |
| One held distinction, W_one(b) | 0.3 | 3.1 × 10⁻⁴ | 2.5 × 10⁻⁵ |
| One held distinction, W_one(b) | 0.6 | 2.2 × 10⁻⁴ | 2.5 × 10⁻⁵ |
| Held pair, W_pair(b) | 0.3 | 0 (at most 8 distinctions) | 1.1 × 10⁻³ |
| Held pair, W_pair(b) | 0.6 | 0 | 5.5 × 10⁻⁵ |

- **What the table shows.** One-distinction births make six-knot strict first layers, which held-pair births cannot
  (they hold too few distinctions). For seven knots the one-distinction weighting gives the lower chance at bias 0.3
  and the higher at 0.6 (the referee's exact chances: 2.26 × 10⁻⁵ against 1.23 × 10⁻³, and 5.05 × 10⁻⁵ against
  4.29 × 10⁻⁵; five knots under one-distinction births, not run here: 1.04 × 10⁻³ and 1.45 × 10⁻⁴).
- **The full tower.** The breadth-first order's own proposals for P6^2 have a chance of about 10⁻¹¹⁴ to 10⁻¹⁰⁶ under
  W_one(b). That is the scale of T7^2's order under W_pair(b), 10⁻¹²¹ to 10⁻¹¹¹, and it is a bound for one order only.
- **Two layers by sampling: not run.** The chance of one specified order is a lower bound on reaching the target; the
  total over orders was not measured.
- **A different footing from the TWO-STACK referee's 0.0018.** Given six fresh proposals the ratio is 1,416/135,135.
  PAIR-TOWER's implemented weighting forces the first proposal fresh, multiplying it by (1 − b)⁵; this study biases the
  first proposal too and multiplies by (1 − b)⁶, so its W_pair(b) is a variant of PAIR-TOWER's. Its exact value here is
  0.00123 at b = 0.3, against 0.0011 ± 0.0001 measured.

## What was not read or run

- **Strictness at every height** for the five-law and seven-law classes: computed through height 3, no proof.
- **Patterns** of nine or more laws, or holding fewer than nine slots.
- **Sampled growth to two or three layers** under either weighting.
- **The meeting rule's own runs on P6^2.** The record and the advisor's count exclude it: 54 third-or-later holdings
  against the 34 one take per birth allows.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Tower, strict form | **Reached by growth at every height** under one rule (one-distinction births, the registered gate): proved, computed through height 4. The pattern and the order are supplied |
| Tower under the registered held-pair rule | From one knot, using only tower laws, no whole repeated pattern holding two slots of each group from height 3 (Theorem 2); a strict two-layer stage that chooses covers crossing by crossing grows (STRICT-FORM) |
| Recursion | Not shown: the substitution is supplied |

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — one-distinction births against held-pair births on the strict tower | **Status:** Successful (refereed: confirmed with fixes, one Block on the headline) | The built strict tower, and three more strict classes, grow from one knot under the registered gate with one-distinction births (both six-law classes proved at every height; the others computed through height 3); held pairs grow none whole |
| Local direction — changing the proposal | Continue (bounded) | Which proposal a law can supply itself is open; once the tower is supplied, any connected order works (Lemma 1) |
| Broader exploration — strict towers by growth | Known alternatives | STRICT-FORM's 44-law stage under held pairs, choosing covers crossing by crossing (not yet refereed) |
| Long-term goal — G18 Comparing growth laws | Capability gained | For whole towers of one pattern the obstacle is the proposal (P6's kind) or the gate (pair-connected kinds such as T7), never the two together (Theorem 2) |

The attempt leaves open whether the five-law and seven-law classes are strict at every height. It also leaves open
whether a law can make the cover of each knot itself, without the pattern supplied.

**Next step:** Research directions — selected: #1

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed at
the records; its table and ratings as it gave them), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The cover as a law each knot applies to itself (recursion, B338; B339's count of old distinctions per birth) | 2/3 expected; 3/3 if positive | 3/3 | Place P6's cover separately under each of the six upper laws at height 2 and read the 216 combinations of how the two covers on one pair of blocks match the members (predicted: 27 strict and faithful, 189 forcing four triples); then write the law, run rounds 1–4 from one knot under the registered gate, and remove the rounds, the roles of places and the recipe one at a time → a law whose every round is strict and never refused, with what is still handed in; or a failure among the predicted 27, which says a labelling of the whole stage is supplied | Selected · awaiting go-ahead |
| 2 | Leftovers of this study | 2/3 expected; 2/3 if positive | 3/3 | The TWO-STACK referee's witness on the six-law class at heights 1–4; the five- and seven-law classes at height 4; the rates' event repaired and counted by class → each cell proved, computed or open | Alternative · deferred |
| 3 | A strict two-layer stage under the registered pair rule from another first layer | 1/3 expected; 3/3 if positive | 3/3 | Read strict at height 1 and laws needed at height 2 for the pair-connected patterns outside T7's class, and any pair-connected eight-law cover → a pair-connected pattern strict at height 2, or none through eight laws | Alternative · deferred |
| 4 | The one-distinction rule with nothing named (G18) | 1/3 expected; 2/3 if positive | 2/3 | W_one from one knot: first layers by class at K = 4, 5, 6 on accepted births; then from a strict first layer, the weight of the births that cover one of its knots → a number for one cover, or a record that these weightings make first layers and no second | Alternative · deferred |
| 5 | Stop: weights of single orders; more orders or heights of P6; bridges past height 3; sampled runs from one knot for a second layer; more tallies of six- and seven-law patterns | 0/3 | — | — | Alternative · deferred |

- **#1.** It aims at recursion and at the supplied pattern, the last thing this study hands in. Once the tower is
  supplied, every connected order is legal (Lemma 1). The prediction of 27 good combinations of 216 is the advisor's
  by hand, not checked. It is a finite computation at height 2, under an hour.
- **#2.** Partly done here, after the advisor's review: sizes five and eight were added, pruning rounds stored, and
  Theorem 2's scope stated.
- **#3.** Already answered for seven laws here (`paired_strict.json`): the two pair-connected classes are strict at
  height 1 but not at height 2. Eight laws: none of the faithful nine-slot patterns is strict even at height 1. STRICT-FORM's stage shows the held-pair rule can reach strict
  two layers by choosing covers crossing by crossing, so this direction asks only about whole towers.
- **#4.** Agreed. The first-layer table above is its start.
- **#5.** Agreed.
- **Where the thread differs.** The advisor's view that the census was short at both ends held: the five-law class is
  strict, which made "three strict classes" false before it was published. Its claim that the six-law class of 324 is
  strict at every height was proved by the study's referee.

**STOP** on this line's question. Settled: on whole towers of one pattern, the obstacle to a strict tower is the
proposal for P6's kind and the gate for pair-connected kinds (Theorem 2). A one-distinction proposal under the same gate
grows strict towers of four classes from one knot, both six-law classes at every height. Open: whether a law can lay each knot's cover itself (#1). New evidence that would
reopen it: a held-pair whole tower strict at height 2.

**Corrections:** this study's referee fold-in (one Block: the headline's universal attribution to the proposal;
narrowings on scope, weighting, readers and credit; `docs/CORRECTIONS.md`, 2 December 2026), and one to
`TAKE-UP-20261202-001`. Its "for T7 the obstacle is the pattern and the reading" holds for the
49-law pool only, now that STRICT-FORM grows a strict stage from a wider pool on T7's blocks (Narrowing;
`docs/CORRECTIONS.md`, 2 December 2026).
**Goals:** G18 checkpoint row added. The strict tower is reached by growth under a rival proposal; from one knot, using
only tower laws, held pairs reach no whole single-pattern tower (two slots per group) from height 3.
**Assumptions:** A342 added: births on one held distinction as the rival proposal (scaffold); its pair weighting is a
variant of PAIR-TOWER's that biases the first draw too. A339 history line: one-knot strict stages under the registered
gate.
**Scaffolds:**
- The proposal (one held distinction) is the thing tested, against held pairs.
- The pattern (P6, supplied) was swapped for T7, P6 less one law, TWO-STACK's other carriers and every five-, six- and
  seven-law pattern that binds its top. Growth survived wherever the tower had no self-forcing set and was connected by
  shared distinctions; strictness came from the pattern. So the reach is about the proposal and the gate, and the
  layers about the pattern.
- The order (breadth-first) was swapped for 20 random orders at heights 2 and 3, and for every order by proof. It
  survived, so it is about the model.
- The weightings W_one(b) and W_pair(b) cover first layers only.
**Basket:** `WIDENING-ROSTERS-20261125-001#1`, `LINKED-UNDER-CAP-20261126-001#1`, `TWO-RECEPTIONS-20261126-001#1`;
taken: `TAKE-UP-20261202-001#1` (this study). None of the three is about proposals for a tower.
**Advisor:** consulted before the claims were fixed (Lemma 1, the dichotomy of Theorem 2, the controls, the meeting rule's
counts, the novelty) and at the close for the directions above and checks (the census's sizes, the five-law class, Lemma
1's wording, the rates' footing); logged in `docs/ADVISOR_HIVEMIND.md`.

## Final report as sent

Sent to the thread on 2 December 2026 at 08:56 UTC.

**Result: yes. For whole towers of one pattern, the obstacle to a strict tower is the proposal, not the gate.** Referee running.

- **The tower grows.** Under the registered gate, with births reusing one held distinction instead of a pair, the built strict tower grows from one knot along any order in which each knot meets an earlier one. This is proved for every height and computed through height 4 (1,296 laws). Every law is needed at the top.
- **Held pairs can't grow it whole.** They stay inside parts of 2^h laws. They can reach every law only by adding outside knots, and those are needed for nothing, so that stage is not strict.
- **Proved in general:**
  - The gate's only obstruction is a set of laws each forced by the others.
  - From height 3 on, held-pair births grow no whole tower of one pattern: either the tower holds such a set (T7's case), or its laws share pairs only within small parts.
- **Census:** of 827,064 five- to eight-law patterns that bind their top, four classes give strict towers through height 3. All four are grown by one-distinction births, and none whole by held pairs. The smallest has five laws per first layer.
- **How it fits the other study:** its 44-law strict stage under held pairs chooses a cover crossing by crossing, which my theorem does not cover.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt | **Successful** (referee pending) | Strict tower grown at every height under one rule |
| Local: the proposal | Continue (bounded) | The order needs no supplying now; the pattern still does |
| Broader | Known alternatives | The other study's 44-law stage under held pairs |
| G18 | Capability gained | For whole towers the registered rule's obstacle is its proposal |

**Next step:** Research directions, selected #1. The directions are the advisor's.

| # | Direction | Payoff | Concreteness |
| --- | --- | --- | --- |
| 1 | The cover as a law each knot applies to itself (recursion, B338) | 2/3 (3 if positive) | 3/3 |
| 2 | Leftovers (every height for the five- and seven-law classes) | 2/3 | 3/3 |
| 3 | A whole strict two-layer tower under held pairs | 1/3 (3) | 3/3 |
| 4 | The one-distinction rule with nothing named | 1/3 (2) | 2/3 |
| 5 | Stop: single-order weights, more heights of P6 | 0 | — |

I largely agree. Direction 3 is already mostly answered here: no five- to eight-law pattern gives one.

**Corrections:** one Narrowing, to the earlier study. Its "for T7 the obstacle is the pattern" holds only for the 49-law pool, given the other study's result. **Goals:** G18 row added. **Assumptions:** A342 added; A339 history line added. **Scaffolds:** the pattern is still supplied; the order was swapped (random orders, and every order by proof) and survived.

[Decision record](https://github.com/jscul/knotlab/blob/main/research/ONE-HELD-20261202-001/decision.md)

*Note after the referee (2 December 2026).* As sent, the report's headline ("for whole towers of one pattern, the
obstacle to a strict tower is the proposal, not the gate"), its G18 row and "the gate's only obstruction is a set of
laws each forced by the others" say more than holds. For pair-connected patterns such as T7 the gate is the obstacle
from height 3; Lemma 1 is about a faithful final stage with proposals set aside; the census counts patterns with one
slot per group holding all nine slots. The fold-in above states each.
