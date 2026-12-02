# The stage as the template — what stands

`STAGE-TEMPLATE-20261202-001`. An exploratory study, not frozen, bounded to one question by the coordinator
(`README.md`); results in `out/`. **Referee pending.**

**Answer: no. With no copying rule, the gate alone does not refill a strict stage's missing cover with the stage's
pattern; it keeps a maximal set of 12 to 18 laws instead. The one exact refill found is forced, not copied, and it is in
a pattern whose tower binds nothing.** A positive here would have been the nearest thing yet to a copier made by
growth (A244); what was found is a part fixed by the rest of the stage.
- **The test.** A built strict two-layer stage R² has the cover under one knot removed (its own law kept). Every triple
  on that knot's three blocks is offered in a random order, and the registered gate alone decides what is kept (arm G,
  passes until nothing more is kept). Arm B instead stops once the knot's block majorities are bound, which reads the
  majorities (W_offer's schedule). The same code with every other law of the stage removed (`--empty`) is the
  no-template baseline.
- **The strict patterns never come back.** Under arm G no strict cover returned by name or by class for P6, S6, F5 or
  the seven-law class (500 seeds each; P6 and F5 also at height 3, 40 each), and the kept set was never least: 12 to 18
  laws. Under arm B, R's class came back only for F5, in 2 of 500 seeds, which are the same two seeds with no template
  (F5's arm B runs equal its no-template runs row by row).
- **The template does bias the gate, through covers that share two blocks with the hole.** Under arm G the kept set
  holds the removed cover in 256 of 500 seeds for P6, 312 for S6, 86 for the seven-law class and 16 for F5, against 43,
  44, 11 and 21 with no template. By cover, the rise follows how many neighbouring covers share two of the hole's blocks
  (the advisor's prediction, counted from the rows): none for F5 (16 against 21), and for the seven-law class 1 of 72
  where no cover shares two blocks, 4 to 9 of about 71 where one does, 24 and 34 of 71 where two do. That the effect runs
  only through such covers is a conjecture.
- **One exact refill: N7's hub.** N7 is (0,3,6) with the six laws that differ from it in one place, and its tower binds
  nothing (a control where no tower should arise). When the hole is the hub's cover and the hub's own law is kept, both
  arms return N7's cover exactly by name in 28 of 28 seeds; no other N7 cover ever returns, and with nothing kept 1 of 28.
  It is forced in every order (checked: every one of the 64 subsets of the six one-place laws is admitted, and every
  one of the 20 other triples is refused with each, 1,344 gate calls; `out/n7_hub.json`). The advisor's argument: four
  laws (x′,y,z′), (x,y′,z′), (x,y,z), (x′,y′,z) force (x′,y′,z′) to be not all equal; each wrong triple, with the kept
  hub law and two laws of a neighbouring cover sharing two blocks, forces a triple outside the hole that no knot holds,
  so the gate refuses it.
- **Arm B gives founder-alone refills, and some strict stages of mixed classes.** Least refills under arm B: 32 of 500
  (P6), 26 (S6), 32 (F5), 24 (the seven-law class), against 42, 37, 32 and 33 with no template (about two standard
  deviations lower for P6, S6 and C7 pooled; plainly lower only for T7, 1 of 200 against 12, and N7, 3 against 19). The
  whole stage is strict in 19 (P6), 19 (S6) and 16 (F5) seeds, with a refill of another class: strict two-layer stages
  with one foreign cover, read at height 2 only. For F5 these are founder-alone least covers placed under one knot.

## Runs

| Template | Seeds | Arm G: holds the removed cover (no template) | Arm G: by name or class | Arm B: least refill (no template) | Arm B: R's class | Arm B: strict stage |
| --- | ---: | --- | --- | --- | --- | --- |
| P6² | 500 | 256 (43) | 0 | 32 (42) | 0 | 19 |
| S6² | 500 | 312 (44) | 0 | 26 (37) | 0 | 19 |
| F5² | 500 | 16 (21) | 0 | 32 (32, the same runs) | 2 (2) | 16 |
| Seven-law class² | 500 | 86 (11) | 0 | 24 (33) | 0 | 0 |
| P6³, F5³ | 40 each | 18, 3 | 0 | not run | — | — |
| P6-3² (top free) | 200 | 82 | 0 | 8 | 0 | 0 |
| P6+² (a spare law) | 200 | 61 | 0 | 7 | 0 | 0 |
| T7² | 200 | 16 (5) | 0 | 1 (12) | 0 | 0 |
| N7² | 200 | 33 (0) | 28 by name, all at the hub's cover (0) | 3 (19) | 28 by name (0) | 0 |
| P6², kept law (w,(0,3,6)) / nothing kept | 200 each | 109 / 92 | 0 / 0 | — | — | — |
| F5², kept law (w,(0,3,6)) / nothing kept | 200 each | 10 / 4 | 0 / 0 | — | — | — |
| N7², kept law (w,(0,3,6)) / nothing kept | 200 each | 35 / 2 | 28 / 1 by name, all at cover 0 | — | — | — |

"Strict stage" is not read with no template. For N7's hub cover the kept laws `own` and `zero` are the same law, so its
`zero` row repeats `own`. The rows keep the class of the kept laws, not their names.

## On the owner's rungs and A244

| Question | Verdict |
| --- | --- |
| A copier made by growth (A244) | **Not found.** The hub's return takes no input (what returns is fixed by the stage), leaves nothing twice (seven covers before the removal, seven after), and the place is told. It is a part fixed by the rest (the advisor) |
| Repetition (A333) | Not this either: nothing regrows round by round; one filling at one layer |
| Tower | Strict two-layer stages with one foreign cover arise under arm B, from founder-alone least refills; height 2 only |
| What is told | The built stage (43 of N7²'s 49 laws, or R² less a cover), the hole and its three blocks, the offer of every triple on them, the kept law, and which cover is tested; arm B also its stop |

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — the stage as the template | **Status:** Answered (referee pending) | The gate alone never refills a strict cover; it is biased toward the missing laws through covers sharing two blocks; one exact forced refill, in a pattern that binds nothing |
| Local direction — the gate as the only copier | Narrowed | What the gate can force is a part fixed by neighbours sharing two blocks; the strict patterns have too few such neighbours |
| Broader exploration — a copier made by growth (A244) | Narrowed | Forcing across covers is the one mechanism seen; under the refusing gate it can only refuse |
| Long-term goal — G18 Comparing growth laws | Obstruction learned | Neither copying rules (COPY-COVER, COPY-REPAIR) nor the gate alone carries a strict pattern from one cover to another |

**Next step:** Research directions — the coordinator pauses here.

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed at
the records; its table and ratings as it gave them, the last column shortened), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Taking up as the copying step (A244). Under TAKE-UP's taking-up rule the triple forced in N7's argument is a knot laid, not a refusal: one law laid in a cover would be laid again, in the same slots, in the covers sharing two of its blocks, with no copying rule | 1/3 expected; 3/3 if a class of two or more laws, stated before the run, is laid whole in another cover | 3/3 | On N7² whole, the taking-up gate for the 20 triples on the hub's blocks: kept or refused, and the knots taken up, against the by-hand list; search TAKE-UP's record first → stop if all are refused for a bond of another shape, or what is taken up is not the offered slots | For the stock-take |
| 2 | The inherited one-law exchange inside P6's family (the recursion rung), unchanged from COPY-REPAIR's table | 2/3 expected; 3/3 if positive | 3/3 | As written there | For the stock-take |
| 3 | Which stages fix which covers (G18): per pattern and cover, covers sharing two blocks, laws forced by the rest, other triples the whole stage admits; does any pattern that binds its top have a cover with none admitted? | 1/3 expected; 2/3 if positive | 3/3 | The six patterns here, then the binding nine-slot patterns by class and the 50 least classes → that census; if none, close the template line with the two-block criterion as the reason | Alternative · deferred |
| 4 | Leftovers: N7 at height 3 (the advisor predicts the covers under words ending in the hub return exactly); a star less one law; containment by cover against a baseline by cover; the kept laws saved by name; the exchange map | 0–1/3 | 3/3 | Each cell computed | Alternative · deferred |
| 5 | Stop: more seeds, heights or kept-law variants of arms G and B on the strict patterns; arm B variants (its stop is told); calling the hub's return a copier | — | — | — | Alternative · deferred |

- **#1.** It turns the one mechanism found (four laws forcing a fifth across covers sharing two blocks) from a refusal
  into a birth, so that growth itself would copy. Its first step is 20 gate calls. The thread adds: TAKE-UP's laying
  rule already lays implied knots, so the record should be searched before running; and the copy would again be of a
  pattern (N7) whose tower binds nothing unless a binding pattern has such neighbours.
- **#3.** Checked against the rows: the containment rise by cover for the seven-law class matches the two-block count
  (1 of 72 with none, 24 and 34 of 71 with two).
- **Where the thread differs.** Nowhere on the ratings. The advisor's checks are folded in: R's class does return for F5
  under arm B (2 seeds, as with no template); F5's arm B is the founder's run; N7's `zero` repeats `own`; the strict
  reading is not taken with no template; the runner now lists every run.

**STOP** on this line's question, as the coordinator set it. Settled: with no copying rule, the registered gate alone
does not carry a strict stage's pattern into a missing cover; it is biased toward the missing laws through neighbouring
covers that share two blocks, and it forces an exact refill only where every wrong triple is caught that way (N7's hub),
in a pattern whose tower binds nothing. Open for the stock-take: taking up as the copying step (#1), or heritable
variation inside a strict tower (#2).

**Corrections:** none.
**Goals:** G18 checkpoint row added.
**Assumptions:** A346 added (the template test's built stage, hole, pool and kept law, a scaffold).
**Scaffolds:**
- The template's pattern and height: P6, S6, F5 and the seven-law class at height 2; P6 and F5 at height 3; the result
  (no strict refill) holds under each.
- Which cover is removed: every cover in turn by seed; the result depends on it (N7's hub only; the containment rise by
  cover follows the two-block count).
- The kept law: own, (w,(0,3,6)) and nothing: containment for P6 is similar (256/500, 109/200, 92/200); N7's exact
  refill needs the hub law kept (28 of 28 against 1 of 28).
- The schedule and stop: arm G (gate only) and arm B (stop at binding): no strict refill under either.
- The offer pool (triples with one member in each of the hole's blocks) and the uniform order: not varied.
**Basket:** `WIDENING-ROSTERS-20261125-001#1`, `LINKED-UNDER-CAP-20261126-001#1`, `TWO-RECEPTIONS-20261126-001#1`
(none about copying); taken: `COPY-REPAIR-20261202-001#2` (this study).
**Advisor:** consulted at the close for checks, N7's argument and the directions above (extra-high effort); logged in
`docs/ADVISOR_HIVEMIND.md`. No separate consultation before the runs: the design is the advisor's direction 2 as given.

## Final report as sent

Sent to the thread on 2 December 2026 at about 23:45 UTC.

**Result: no. With no copying rule, the gate alone does not refill a strict stage's missing cover with the stage's pattern.** It keeps a set of 12 to 18 laws instead. The one exact refill found is forced, not copied, and it's in a pattern whose tower binds nothing. So this is not a copier made by growth, and not repetition either. Referee running; I'll stop once it's folded in.

- **The test.** A built strict two-layer stage has one knot's cover removed. Every law on that knot's three blocks is offered in random order, and the registered gate alone keeps what it admits. A second arm stops once the knot's majorities bind. The same code with the rest of the stage removed is the no-template baseline.
- **The strict patterns never come back.** P6, S6, F5 and the seven-law class, 500 seeds each, never return by name or class. P6 and F5 at height 3 don't either.
- **The stage does bias the gate.** The kept set holds the missing cover in 256 of 500 seeds for P6 and 312 for S6, against 43 and 44 with no template. The rise follows how many neighbouring covers share two blocks with the hole; F5 has none and shows no rise.
- **One exact refill: N7's hub.** N7 is a law plus the six laws that differ from it in one place (a no-tower control). With the hub law kept, its cover returns exactly in 28 of 28 seeds. It is forced in every order (checked over all 64 subsets): four laws force a fifth across neighbouring covers, so every wrong law is refused.
- **Told:** the built stage, the hole and its blocks, the kept law, and which cover is tested.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt | Answered (referee pending) | No strict refill; a bias; one forced refill |
| Local: the gate as only copier | Narrowed | It can only force where neighbours share two blocks |
| Broader: a copier made by growth (A244) | Narrowed | Forcing across covers is the one mechanism seen |
| G18 | Obstruction learned | Neither copying rules nor the gate alone carry a strict pattern |

**Next step:** pause, as you asked. The directions are the advisor's:

| # | Direction | Payoff | Concreteness |
| --- | --- | --- | --- |
| 1 | Taking up as the copying step: under the laying rule the forced triple becomes a birth, so growth itself would copy | 1/3 (3 if positive) | 3/3 |
| 2 | Inherited one-law exchange inside P6's family | 2/3 (3) | 3/3 |
| 3 | Which stages fix which covers (census) | 1/3 (2) | 3/3 |
| 4 | Leftovers | 0–1/3 | 3/3 |
| 5 | Stop: more seeds or arms here | — | — |

I agree with the ratings. #1's first step is about 20 gate calls.

**Corrections:** none. **Goals:** G18 row added. **Assumptions:** A346 added (built stage, hole, pool, kept law). **Scaffolds:** varied, and the result held: template pattern and height, kept law, schedule and stop; N7's refill needs the hub law kept. Varied, and the result changed: which cover is removed (only N7's hub returns). Not varied: the offer pool and order.

[Decision record](https://github.com/jscul/knotlab/blob/main/research/STAGE-TEMPLATE-20261202-001/decision.md)
