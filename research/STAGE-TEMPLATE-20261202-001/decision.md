# The stage as the template — what stands

`STAGE-TEMPLATE-20261202-001`. An exploratory study, not frozen, bounded to one question by the coordinator
(`README.md`); results in `out/`. **Refereed** ([referee-R1/report.md](referee-R1/report.md)): confirmed with
fixes, no Block; the narrowings are folded in below on 2 December 2026 (`docs/CORRECTIONS.md`).

**Answer: no. With no copying rule, the gate alone does not refill a strict stage's missing cover with the stage's
pattern; it stops at 12 to 18 laws, where no single eligible addition passes. The one exact refill found is forced by
the offer process, not copied, and it is in a pattern whose prescribed upper majorities are free.** A positive here
would have been the nearest thing yet to a copier made by growth (A244); what was found is a part the offer process
fixes from the rest of the stage.
- **The test.** A built strict two-layer stage R² has the cover under one knot removed (its own law kept). Every triple
  on that knot's three blocks is offered in a random order, and the registered gate alone decides what is kept (arm G,
  passes until nothing more is kept). Arm B instead stops once the knot's block majorities are bound, which reads the
  majorities (W_offer's schedule). The same code with every other law of the stage removed (`--empty`) is the
  no-template baseline.
- **The strict patterns never come back.** Under arm G no strict cover returned by name or by class for P6, S6, F5 or
  the seven-law class (500 seeds each; P6 and F5 also at height 3, 40 each), and the kept set was never least: 12 to 18
  laws; the stopping rule precludes a class return (of 1,464 compatible hole and class-member pairs for the strict
  patterns at height 2, 398 fail the gate and all 1,066 others admit another offer, the referee), and at every F5 hole
  all 27 laws together pass, so the stop is the schedule's, not a largest set. Under arm B, R's class came back only for
  F5, in seeds 136 and 500, both strict stages, neither by name; they are the same two seeds with no template (F5's arm B
  ends at the founder's final named set in all 500 pairs, despite 172 different first offers).
- **The template does bias the gate, through covers that share two blocks with the hole.** Under arm G the kept set
  holds the removed cover in 256 of 500 seeds for P6, 312 for S6, 86 for the seven-law class and 16 for F5, against 43,
  44, 11 and 21 with no template. By cover, the rise follows how many neighbouring covers share two of the hole's blocks
  (the advisor's prediction, counted from the rows): none for F5 (16 against 21), and for the seven-law class 1 of 72
  where no cover shares two blocks, 4 to 9 of about 71 where one does, 24 and 34 of 71 where two do. Under the tested
  conditions the referee confirms it: with offer eligibility matched to the template but only the founder's law
  constraining the gate, containment stays at the founder's level (42, 47, 16, 10), and for the seven-law class's holes
  with zero, one and two such neighbours the template gives 1/72, 27/286 and 58/142 against 2/72, 9/286 and 0/142;
  keeping only those neighbours reproduced every full-template named result in 2,400 paired runs, and removing them
  reproduced every local-only result. Beyond these patterns and this schedule it is not claimed.
- **One exact refill: N7's hub.** N7 is (0,3,6) with the six laws that differ from it in one place; its prescribed
  upper majorities are free (a control where no strict tower should arise), though its knots bind. When the hole is the
  hub's cover and the hub's own law is kept, both arms return N7's cover exactly by name in 28 of 28 seeds; no other N7
  cover returns (0 of 172 other holes in each arm), and with nothing kept 1 of 28 (seed 126). It is guaranteed in every
  order with the hub law kept (checked: every one of the 64 subsets of the six one-place laws is admitted, and every one
  of the 20 other triples is refused with each, 1,344 gate calls; `out/n7_hub.json`; the referee adds all 192 correct
  single additions pass and 0 of 1,280 wrong ones). The advisor's four-law lemma ((x′,y,z′), (x,y′,z′), (x,y,z),
  (x′,y′,z) force (x′,y′,z′) to be not all equal) explains the 12 wrong triples that change two places: with the kept
  hub law and two laws of a neighbouring cover sharing two blocks they force an unheld triple outside the hole. For the
  8 that change three places no four or five premises suffice (0 of 12,341 and 0 of 123,410 choices); six premises using
  two neighbouring covers do (the referee). "Fixed by the rest" describes the offer process: each missing law is still
  not implied (it allows 000 with the other 48 laws present).
- **Arm B: least refills a little rarer with the template, and some strict stages of mixed classes.** Least refills
  under arm B: 32 of 500 (P6), 26 (S6), 32 (F5), 24 (the seven-law class), against 42, 37, 32 and 33 with no template;
  paired by seed, P6, S6 and C7 together give 82 against 112, with 15 template-only and 45 founder-only (the referee);
  T7 1 of 200 against 12, N7 3 against 19. The whole stage is strict in 19 (P6), 19 (S6) and 16 (F5) seeds: with a
  refill of a foreign class in 19, 19 and 14 (F5's other 2 are its own class), and with a refill least on its own in 13,
  14 and 16. These are strict two-layer stages with one foreign cover, read at height 2 only.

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
| A copier made by growth (A244) | **Untested in A244's form, and not found here.** No separate input meets a copier and leaves two copies (the referee). The hub's return takes no input (what returns is fixed by the stage through the offer process), leaves nothing twice (seven covers before the removal, seven after), and the place is told |
| Repetition (A333) | Not this either: nothing regrows round by round; one filling at one layer |
| Tower | Strict two-layer stages arise under arm B, 54 in 2,000 strict-template runs, 52 with one foreign cover; height 2 only |
| What is supplied | A sample (A347): the built stage (43 of N7²'s 49 laws, or R² less a cover), the hole, the kept law and which cover is tested. Written into the law (scaffolds): the offer of every triple on the hole's three blocks, and arm B's stop, which reads the majorities |

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — the stage as the template | **Status:** Answered (refereed, confirmed with fixes) | The gate alone never refills a strict cover under these schedules; it is biased toward the missing laws through covers sharing two blocks; one exact refill guaranteed by the offer process, in a pattern whose upper majorities are free |
| Local direction — the gate as the only copier | Narrowed | What the gate can force is a part fixed by neighbours sharing two blocks; the strict patterns have too few such neighbours |
| Broader exploration — a copier made by growth (A244) | Narrowed | Forcing across covers is the one mechanism seen; under the refusing gate it can only refuse |
| Long-term goal — G18 Comparing growth laws | Obstruction learned | The copying rule carries a told strict pattern through height 3 (COPY-COVER), but the gate alone does not carry a stage's strict pattern into a hole |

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
  rule already lays implied knots without changing the allowed states (its Lemma 2), so the record should be searched
  before running; on intact N7 each two-place change implies its slots in two other covers, but each three-place change
  implies nine triples and repeats its slots in no other cover (the referee); and the copy would again be of a pattern
  (N7) whose upper majorities are free unless a binding pattern has such neighbours. One refill supplies no
  round-by-round repetition or feedback (A333).
- **#3.** Checked against the rows: the containment rise by cover for the seven-law class matches the two-block count
  (1 of 72 with none, 24 and 34 of 71 with two).
- **Where the thread differs.** Nowhere on the ratings. The advisor's checks are folded in: R's class does return for F5
  under arm B (2 seeds, as with no template); F5's arm B is the founder's run; N7's `zero` repeats `own`; the strict
  reading is not taken with no template; the runner now lists every run.

**STOP** on this line's question, as the coordinator set it. Settled: with no copying rule, the registered gate alone
does not carry a strict stage's pattern into a missing cover; it is biased toward the missing laws through neighbouring
covers that share two blocks (under the tested conditions), and the offer process fixes an exact refill only where
every wrong triple is caught through such neighbours (N7's hub, given its own law), in a pattern whose prescribed upper
majorities are free. Open for the stock-take: taking up as the copying step (#1), or heritable
variation inside a strict tower (#2).

**Corrections:** none at the close. After the referee: five narrowings (N7's forcing, the stop, containment, strict
stages and rates, copying and prior work), no Block, `docs/CORRECTIONS.md`.
**Goals:** G18 checkpoint row added.
**Assumptions:** A346 added (the template test's built stage, hole, pool and kept law, a scaffold).
**Scaffolds:**
- The template's pattern and height: P6, S6, F5 and the seven-law class at height 2; P6 and F5 at height 3; the result
  (no strict cover returns under arm G) holds under each.
- Which cover is removed: every cover in turn by seed; the result depends on it (N7's hub only; the containment rise by
  cover follows the two-block count).
- The kept law: own, (w,(0,3,6)) and nothing: containment for P6 is similar (256/500, 109/200, 92/200); N7's exact
  refill is guaranteed with the hub law kept (28 of 28 against 1 of 28 without).
- The schedule and stop: arm G (gate only, retrying offers in passes: a refusal was later kept in 255 runs) and arm B
  (stop at binding, each offer tried once; it exhausted the pool in 645 of 5,200 runs): no strict cover by name under
  either; R's class twice under arm B, for F5, as with no template.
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

**Corrected after the referee (2 December 2026).** The report above is kept as sent. "It keeps a set of 12 to 18 laws" is
where no single eligible addition passes, not a largest set; "the tower binds nothing" is "its prescribed upper
majorities are free"; the four-law argument covers the 12 two-place wrong triples, six premises the other 8; "the gate
alone" carrying nothing holds for the hole under these schedules, while the copying rule carries a told strict pattern;
the two-block bias is confirmed under the tested conditions only. All in `docs/CORRECTIONS.md`.

## Addendum: the first step of direction 1 (taking up as the copying step)

Run on the coordinator's go-ahead of 3 December 2026, the first step only; not the full study, and not refereed.
`takeup_step.py`: on each whole built stage R², every triple on one cover's three blocks that the stage lacks is offered
once, alone, to the laying rule's gate (TAKE-UP's `takeup.gate('take', ...)`, which keeps a birth and lays every triple
it implies). A taken-up triple is a **copy** when it lies on another cover's blocks in the same slots as the offered
one.

| Stage | Offers | Kept | Offers that lay something | Triples laid | Copies | Offers whose every laid triple is a copy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| N7² (upper majorities free) | 140 | 140 | 92 | 384 | 72 | 36 |
| T7² (connected by shared pairs; no tower past height 2) | 140 | 140 | 31 | 57 | 24 | 24 |
| P6², S6² (strict) | 126 each | all | 0 | 0 | 0 | 0 |
| F5² (strict) | 110 | 110 | 10 | 40 | 0 | 0 |
| C7² (the seven-law strict class) | 140 | 140 | 14 | 74 | 0 | 0 |
| P6-3² (top free), P6+² (a spare law) | 110, 140 | all | 0, 7 | 0, 37 | 0 | 0 |

- **What it shows.** Under the laying rule, laying one law on a cover's blocks does lay the same-slot law in two
  neighbouring covers, with no copying rule, but only in the patterns connected by shared pairs (N7, T7), whose towers
  are not strict. At N7's hub, the 12 offers that change two places each lay exactly two copies, and the 8 that change
  three places lay nine triples each, none a copy, as the referee found. In every strict pattern tested nothing laid is
  a copy: P6 and S6 imply nothing at all, F5 and the seven-law class imply triples that are not copies. Each copy is one
  law; no class of two or more laws is laid whole in another cover.
- **By the direction's own stop** ("what is taken up is not the offered slots"), the strict patterns end it. The
  copying found is the kind the coordinator warned of: it appears where the laying rule was already "too easy", in the
  no-tower controls.
- **An intuition, not evidence.** Copying by implication needs covers that force one another (shared pairs, the
  four-law lemma); the same structure gives T7 and N7 their self-forcing sets from height 3 (ONE-HELD's Theorem 2). In
  the strict patterns no law is implied by the rest, and here nothing they imply is a copy. So far a pattern either
  copies by forcing and is not strict, or is strict and copies nothing.
- **Told:** the built stages, the offered triples (one cover's blocks), one offer at a time. Not run: offers in
  sequence, heights above 2, the refusing gate on the same offers.

```sh
for p in N7 T7 P6 S6 F5 C7 P6-3 P6+; do ../../.venv/bin/python -B takeup_step.py $p; done
```

**Regraded on 3 December 2026 (A347).** Where this record and the report as sent list what is "told", the built stage,
the hole, the kept law and the cover tested are a sample (tested by being possible under the law, not by rarity; P6² and the others are grown legally by
one-distinction births, ONE-HELD); the offer pool
restricted to the hole's blocks and arm B's stop are written into the law and remain scaffolds. The verdicts stand: the
gate alone does not carry a stage's strict pattern into a hole. Logged in `docs/CORRECTIONS.md`.
