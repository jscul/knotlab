# Copying with repair — what stands

`COPY-REPAIR-20261202-001`. An exploratory study, not frozen, bounded to one question by the coordinator (`README.md`);
results in `out/`. **Refereed** ([referee-R1/report.md](referee-R1/report.md)): confirmed with fixes, no Block; the
narrowings are folded in below on 2 December 2026 (`docs/CORRECTIONS.md`).

**Answer: repair does lay covers the first cover lacked that bind with every law needed, but rarely (13 of 2,061, or
0.63%, of the round-2 covers that kept a repair law), none of the 13 in a strict class that grows, and one round later
every one of them is copied unchanged by some of its readers.** The coordinator's existence question is answered: the
13 witnesses refute "repair only returns parts of the first cover or unbound covers", though repair mostly does (579
bound with a spare law, 1,469 unbound). Whether the new covers settle for good is open: inheritance was observed for
one round.
- **The rule.** COPY-COVER's copying rule with refused births left out, plus a repair: after a round's copies, a parent
  knot offers the slot triples its cover lacked on its own three new blocks, in a uniformly random order, each kept if
  the registered gate admits it. Arm A: triggered by a refused copy, stops at the first law kept. Arm B: triggered when
  the knot's crossing is unbound in the stage, stops when it is bound. Children copy the repaired cover.
- **How often repair lays a new least binding cover** (760 of the 920 round-2 runs, from the 38 starts refused at
  round 2, 10 seeds per start and arm): of 7,020 covers laid, 3,200 differed from the cover read and 2,061 kept a repair
  law absent from the told start. Read alone, 13 of those were least binding (0.63%), 579 bound with a spare law and
  1,469 were unbound: 10 of 367 from the least starts (5 in each arm, in 5 and 4 runs), 3 from the spare-law starts.
  None of the 13 is one of the four strict classes that grow (their seven classes have spare laws in their complete
  second layers, the referee); none of those 760 stages is strict (the full panel has 41 strict stages, from P6, F5 and
  one repaired P6 less a law). Of 160 parents with missing copies at round 2, none could reach a catalogue class with
  arm A's one addition and only eight with any number of additions (the referee), so the catalogue miss is weak evidence
  against repair rules in general.
- **One round later, the new least covers are inherited.** At round 3 (the 15 runs with a hit), the 13 new least
  covers laid at round 2 were read by 81 knots, and 71 copied the same named slot triples: all 13 had unchanged
  descendants, and 9 were copied unchanged by all their readers; 4 also had changed descendants (3 of 6, 5 of 7, 5 of 7
  and 4 of 7 readers copied them unchanged), and every changed reader lost a copied law. Settling belongs to a cover in
  its stage, not to its class: one six-law class is copied by all its readers in two runs and by half in a third. Of
  495 covers in the 12 continuations from the 38 starts, 186 differed from the input and 4 of the 151 that kept a repair
  law became newly least; selection for an earlier hit prevents reading a round-to-round rate from this.
- **One strict class, once, by repair of a copy.** At round 3 of one run (first cover class 106, arm B, seed 7), the
  parent lost three copied laws and kept two repair offers, laying one cover of the class
  (0,3,6),(0,3,7),(1,4,6),(1,4,7),(2,5,6),(2,5,7), which leaves one slot unheld. Told to the copying rule it is strict
  through round 3 (216 of 216 laws needed, every crossing bound; `out/logs/u6_r3.log`), as the copying study's referee
  found; its occurrence by repair is new here. In its stage it is one of 40 covers, in a stage with 16 of 253 laws
  needed at the top; whether it settles was not run.
- **Arm B gives the weaker reading, not strictness.** Arm B leaves every crossing bound at round 2 in 61 of 80 runs from
  the least starts and 239 of 300 from the spare-law starts, with spare laws; before repairs the same copies bound every
  crossing for 1 of 8 and 15 of 30 starts (the referee). An intact locally binding copy suppresses both triggers.
- **Starts where no tower should arise.** Under arm A, T7, N7 and P6-3 never trigger through round 2; K27 triggers
  with nothing to offer (its cover holds all 27 laws); Q4 keeps one round-1 offer; no new least cover, no strict
  stage. Under arm B, round-1 repair changed three starts into least covers: P6-3 seed 3 gained one law, completing
  S6's class, whose tower is then strict through round 3 with no refusals (COPY-COVER's Theorem 1 on S6, not a repair
  of a copy); P6-3 seed 6 and Q4 seed 1 became least covers that are not strict classes. The founder alone under arm B
  gave no least cover in 10 seeds; its first covers differ from W_offer's on seeds 4, 7, 9 and 10, and W_offer's are
  least on seeds 4 and 7. Founder-only arm A cannot trigger. The strict starts P6 and F5 never repaired.

## Round 2

| Starts | Arm | Runs | Repaired | Covers with a new law | New least binding | Strict class that grows | Top bound | Every crossing bound | Strict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Eight least first covers refused at round 2 | A | 80 | 80 | 210 | 5 | 0 | 15 | 15 | 0 |
| | B | 80 | 70 | 157 | 5 | 0 | 65 | 61 | 0 |
| 30 spare-law first covers refused at round 2 | A | 300 | 300 | 1,365 | 1 | 0 | 255 | 184 | 0 |
| | B | 300 | 150 | 329 | 2 | 0 | 275 | 239 | 0 |
| T7, N7, P6-3, K27, Q4 | A | 50 | 20 | 40 | 0 | 0 | 10 | 10 | 0 |
| | B | 50 | 40 | 303 | 19 (3 runs, from round-1 repair) | 6 (1 run) | 32 | 27 | 1 |
| P6, F5 | A, B | 40 | 0 | 0 | 0 | — | 40 | 40 | 40 |
| The founder alone | A | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| | B | 10 | 10 | 104 | 0 | 0 | 7 | 6 | 0 |

"New" counts a cover that still holds a law absent from the told start (in the P6-3 seed 6 control, 47 of 49 at round
3). "Least binding" is read on the cover alone; the crossing columns read the whole stage.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Repetition | A repaired cover that is copied unchanged repeats: its line of descent is the copying rule on that cover |
| Tower | Only where the repaired cover's class is strict: once (S6, by a round-1 repair of P6-3), and one cover of the unheld-slot class at the last round run |
| Recursion | **Not reached.** The repair is the one place where the stage changes what is laid, and that change is inherited for at least one round while the rule goes on reading its output. But the offer and the binding test are written into the rule (A244: a law, not a pattern growth made), and A333's upper relations serving as fresh input are not shown. Where a repaired cover is copied unchanged it repeats (the advisor) |

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — copying with repair | **Status:** Answered (refereed, confirmed with fixes) | New least covers appear in 0.63% of covers that kept a repair law at round 2, none of a growing strict class; all 13 are inherited a round later |
| Local direction — repair rules of this kind | Practically exhausted | Refusal-triggered repair mostly ends in unbound or spare covers; arm B buys bound crossings with spare laws |
| Broader exploration — recursion by growth | Narrowed | Heredity plus a source of single laws gives rare least covers and then repetition |
| Long-term goal — G18 Comparing growth laws (the recursion rung) | Obstruction learned | A least cover can arise under a knot at a later round and be inherited for a round; it does not make the tower recursive |

**Next step:** Research directions — the coordinator pauses here for a stock-take with the owner.

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed at
the records; its table and ratings as it gave them), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | An inherited one-law exchange inside P6's family (G18 tower, toward recursion's form; B341, B340; A333). P6, S6 and the unheld-slot class are the covers (i, 3+i, c) with c in a pair; one exchange moves between them, and each is strict through height 3 alone. Merges the earlier odd-place direction | 2/3 expected; 3/3 if positive | 3/3 | From P6, one round-1 knot lays its cover with one law exchanged; its children copy, the rest copy P6; round 3, every prefix read; at most 30 stages → a strict three-layer stage holding two cover classes (then which exchanges the gate admits beside which neighbours), or all refused or not strict | For the stock-take |
| 2 | The stage as the template through the gate, no copying law (A244; A333) | 1/3 expected; 3/3 if positive | 3/3 | P6² and F5² less one cover; the 26 laws offered on that knot's blocks until bound, with W_offer's own schedule, 2,000 seeds → the class returns at ten times its founder-alone rate, or closed | For the stock-take |
| 3 | The exchange map of the 50 classes of least covers (G17, G18) | 1/3 expected; 2/3 if positive | 3/3 | Per class: refused or strict at rounds 2 and 3; for each cover less one law, which single laws make it least again and which the gate admits → the table; positive if the strict classes join by exchanges beyond #1's three | Alternative · deferred |
| 4 | Leftovers: the offer schedule fixed and the founder rerun against W_offer's seeds; a no-repair arm; arm B stopping on the cover alone; copy and repair refusals split; round 4 of class 106 arm B seed 7; batches rerun under the present program; round 3 on a sample of runs without a hit | 1/3 expected; 2/3 if positive | 3/3 | Each cell computed | Alternative · deferred |
| 5 | Stop: more seeds or rounds of the two arms as coded; larger samples of the 1%; calling a settled cover recursion | 0/3 | — | — | Alternative · deferred |

The advisor's odds: about one in three for #1, well under one in ten for #2. Its framing for the stock-take: accept
copying as a law and ask for heritable variation inside a strict tower (#1), or hold A244 and test the gate as the only
copier (#2).

- **#1.** Checked: P6's class (0,3,6),(0,3,7),(1,4,6),(1,4,8),(2,5,7),(2,5,8), S6's (…,(1,4,7),(2,5,6),(2,5,8)) and the
  unheld-slot class (…,(1,4,7),(2,5,6),(2,5,7)) differ by one or two laws in their canonical forms, and all three are
  strict through round 3 (the last by `out/u6.py`). Whether a single exchange moves between them in a named stage was
  not checked.
- **#2.** Agreed; it is the only lead with no copying law.
- **Where the thread differs.** Nowhere on the ratings. The advisor's checks are folded in: round-1 repair under arm B is
  not W_offer (verified on the founder's seeds: first covers of 9 and 17 laws where W_offer has 7 and 9, both least);
  the 81 and 71 count knots, not covers (13 covers, 9 copied by all their knots); "settles" is one round and belongs to
  a cover in its stage; P6-3 seed 3 is a round-1 repair, not a repair of a copy.

**STOP** on this line's question, as the coordinator set it. Settled: a refused copy repaired by single laws lays a
least binding cover the first cover lacked in 0.63% of the round-2 covers that keep a repair law (none of the 13 in a
strict class that grows; one cover of a strict unheld-slot class at round 3), and the 13 are inherited one round later;
eventual settling is open. Open for the stock-take: heritable variation inside a strict tower (#1) or the gate
as the only copier (#2).

**Corrections:** none at the close. After this study's referee: narrowings (the round-2 scope and denominators, "never
in a strict class", the later rate, the stop and inheritance) and labels, no Block, `docs/CORRECTIONS.md`. Folded in
during the study: the copying study's referee (no Block, narrowings).
**Goals:** G18 checkpoint row added.
**Assumptions:** A345 added (the repair rule's offer, triggers and stops, a scaffold).
**Scaffolds:**
- The offer: uniform order, one pass, the triples the read cover lacked. Not varied (the advisor's #4 asks for W_offer's
  schedule); the founder's first covers differ from W_offer's on 4 of 10 seeds (least outcomes on 2 under W_offer,
  none under one pass).
- The triggers and stops (arm A: refusal, first law kept; arm B: unbound crossing in the stage, until bound): two
  choices run; the counts above differ by arm (least covers 5 and 5; bound crossings 15 and 61 of 80).
- Repair order: after all copies, parents in birth order; not varied.
- The first cover and block record (A344): as in COPY-COVER; the starts span least, spare-law, no-tower and founder-only.
  Since 3 December the starts count as samples, not scaffolds (A347); the repair's offer, triggers and stops are written
  into the law and remain scaffolds (A345).
**Basket:** `WIDENING-ROSTERS-20261125-001#1`, `LINKED-UNDER-CAP-20261126-001#1`, `TWO-RECEPTIONS-20261126-001#1`
(none about recursion); taken: `COPY-COVER-20261202-001#1` (this study).
**Advisor:** consulted at the close for checks and the directions above (extra-high effort); logged in
`docs/ADVISOR_HIVEMIND.md`. No separate consultation before the runs: the design is the advisor's direction 1 as given.

## Final report as sent

Sent to the thread on 2 December 2026 at about 20:10 UTC.

**Result: repair does add covers the first cover lacked that bind with every law needed, but rarely (about 1% of the covers it changes). None comes from a strict class that grows, and once laid they mostly repeat.** Recursion is not reached. Referee running. Per your note, I'll stop after this one is refereed.

- **The rule.** Copying with refused births left out, plus a repair. A parent knot offers the laws its cover lacked on its own new blocks, and children copy the result. Arm A: triggered by a refused copy, stops at the first law kept. Arm B: triggered when the knot's crossing is unbound, offers until it is bound.
- **Round 2 (920 runs).** Of 2,061 covers holding a new law, 13 bind on their own with every law needed. None is one of the four classes that grow a strict tower, and no stage is strict. Arm B binds every crossing in most runs, but with spare laws.
- **Settle or keep changing?** At round 3, 9 of those 13 covers are copied unchanged by every knot that reads them. 4 change again where refusals recur.
- **Notable once each.** A round-1 repair turned P6 less a law into S6's class, which then grew strict through round 3. At round 3 repair laid one cover of a class that leaves a slot unheld and is strict through height 3 when told; whether it settles was not run.
- **No-tower starts and the founder alone:** no strict stage. P6 and F5 never repaired.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt | Answered (referee pending) | ~1% least covers, none growing strict; they mostly repeat |
| Local: repair rules of this kind | Practically exhausted | Repair mostly returns unbound or spare covers |
| Broader: recursion by growth | Narrowed | Heredity plus single new laws gives rare least covers, then repetition |
| G18 recursion rung | Obstruction learned | A least cover can be picked later, at W_offer's rate or below |

**Next step:** pause for your stock-take with John. The directions are the advisor's:

| # | Direction | Payoff | Concreteness |
| --- | --- | --- | --- |
| 1 | An inherited one-law exchange inside P6's family (P6, S6 and the unheld-slot class differ by one or two laws) | 2/3 (3 if positive) | 3/3 |
| 2 | The stage as template through the gate, with no copying law (A244) | 1/3 (3) | 3/3 |
| 3 | The exchange map of the 50 classes of least covers | 1/3 (2) | 3/3 |
| 4 | Leftovers | 1/3 (2) | 3/3 |
| 5 | Stop: more seeds or rounds of these arms | 0 | — |

I agree with the ratings. The advisor frames the fork for John: accept copying as a law and look for heritable variation inside a strict tower (#1), or hold A244 and test the gate as the only copier (#2).

**Corrections:** none from this study (the copying study's referee fold-in was reported earlier). The advisor's checks were folded in before commit: arm B's round 1 is not W_offer, and the settling count is in knots, not covers. **Goals:** G18 row added. **Assumptions:** A345 added (the repair's offer, triggers and stops). **Scaffolds:** the offer schedule and repair order were not varied. The two arms differ (bound crossings 15 vs 61 of 80), so those counts are about the arm.

[Decision record](https://github.com/jscul/knotlab/blob/main/research/COPY-REPAIR-20261202-001/decision.md)

**Corrected after the referee (2 December 2026).** The report above is kept as sent. "About 1% of the covers it
changes" is 13 of 2,061 (0.63%) round-2 covers that kept a repair law, in 760 of the 920 runs; "none comes from a
strict class that grows" holds for the 13 at round 2, while repair of a copy laid one cover of a strict unheld-slot
class at round 3; "once laid they mostly repeat" is "all 13 had unchanged descendants one round later, 4 also changed
ones"; eventual settling is open. All in `docs/CORRECTIONS.md`.
