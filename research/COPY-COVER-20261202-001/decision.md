# Each knot copies the cover it lies in — what stands

`COPY-COVER-20261202-001`. An exploratory study, not frozen (`README.md`); proofs in `proof.md`, results in `out/`.
**Referee pending.**

**Answer: the cover pattern can be read from the stage, and the result is still repetition of the first cover.** No
pattern is written into the copying rule: each knot reads the laws on its own three blocks and lays them on its own new
blocks. From a told first cover R this grows exactly R's tower, R^r, under the registered gate. That is growth reading
its own output (through a written block record), but with nothing refused the output is the same tower the written rule
makes, and with refused births left out it is a part of that tower (proved), so the content is fixed by the first
cover. Two ingredients must still be told: **the first cover**, and **the block record** (which
distinction each was made from, and its slot).
- **The rule.** Round 1 lays a first cover on the founder's three blocks. In each later round, every knot reads the
  cover it lies in (laid in the round before, by its parent or by itself) and lays the same slots on its distinctions'
  new blocks, each distinction keeping its slot. Births are one-distinction proposals under the registered gate.
- **What it grows** (proof.md, Theorem 1, for R connected by shared distinctions): R^r at every round, every knot
  reading R. Computed through round 3 for ten first covers, every prefix read (table below). With refused births left
  out, every cover read is a part of R and the stage a part of R^r (Proposition 2), so the rule never lays a law the
  first cover lacks.
- **Starts where no tower should arise stay without one.** The gate refuses T7 and N7 at round 3 and K27 and the four
  laws meeting once at round 1. P6-3 grows its whole tower with the top and every designated crossing free. P6 with a
  spare law grows with the top bound but only 141 of 343 laws needed.
- **Recursion or repetition, plainly.** The rule reads its own output: what round r lays is computed from what round
  r − 1 laid, through the written block record, and no pattern is in the rule. The effect is repetition: every cover
  read is a copy of the first, or a part of it. The template has moved from the rule into the stage, and a positive is
  that, not growth that adds anything. The rule also makes copying a law, which A244 keeps apart from a copier (a
  pattern the growth makes).
- **Feeding back changes something only through refusals, and then only by not re-proposing.** When a refused birth is
  left out and the rule goes on, the next round copies the edited cover. With the same order the copying rule's stage
  is a part of the written rule's (by construction when no birth waits; checked for three first covers), and the
  written rule regains 2, 0 and 3 of the 27 to 40 laws it proposes again. In the runs tried pruning gave nothing new: of
  296 covers laid at round 2 from 30 bound spare-law first covers refused there (one order each, each cover judged on
  its own), none binds with every law needed and none is a strict class that grows. A crossing can still be bound
  through other covers' laws in the stage (T7 at round 3: 26 of 49 covers bind alone, 33 crossings are bound), so
  whether a skipped run can be strict is open; none on record is.
- **Where the first cover comes from (the scaffold, tested under two other choices).**
  - **Offered until bound** (W_offer: the 26 other laws on the founder's blocks in a uniform random order, each kept if
    the gate admits it, stopping at the first binding): 18 of 2,000 seeds give a strict class that grows (1.0% of the
    1,781 bound, 11% of the 165 with every law needed; 17 F5, strict through round 3 computed; 1 S6, strict at every
    round). The stop, which reads the very majorities the tower is judged by, does most of the picking: in 156 of the
    165 the gate refused nothing. The gate adds 9 such covers by refusing one law each, removes 8 four-law covers no
    gate can keep (strict with the gate off), and leaves 219 seeds that never bind.
  - **Grown by one-distinction births, blocks read from the stage, the number of knots told** (W_one(b), ONE-HELD's
    sampler): with five knots every strict first layer is F5, which is forced (every least five-law cover is in F5's
    class, the advisor's count from ONE-HELD's census); only the rate is evidence: 0.107% of samples at b = 0.3, 0.021%
    at b = 0.6. With six knots, 1 of 200,000 samples at b = 0.3 is P6 and none at b = 0.6; with seven, none in 400,000.
  - So the result is about the told first cover: under the sampled choices "the tower follows" becomes "it follows
    from 18 of 2,000 seeds under W_offer, and from at most about 0.1% of samples under W_one".

## Told first covers

| First cover | Laws | Rounds | Outcome | Strict at the last round |
| --- | ---: | ---: | --- | --- |
| P6 (the built tower) | 6 | 3 | P6^r by name, all 215 prefixes faithful | yes (216 of 216 laws needed, all crossings bound) |
| S6 (the second six-law class) | 6 | 3 | S6^r by name, all 215 prefixes faithful | yes |
| F5 (the five-law class) | 5 | 3 | F5^r by name, all 124 prefixes faithful | yes |
| C7 (the seven-law strict class) | 7 | 3 | C7^r by name, all 342 prefixes faithful | yes |
| P6-3 (P6 less one law; top free) | 5 | 3 | P6-3^r by name, all prefixes faithful | no: top free, no designated crossing bound |
| P6+ (P6 with a spare law) | 7 | 3 | P6+^r by name, all prefixes faithful | no: top bound, 141 of 343 needed |
| T7 (connected by shared pairs) | 7 | 3 | refused at the 53rd birth of round 3 (86th under the written rule) | — |
| N7 (top free) | 7 | 3 | refused at the 92nd birth of round 3 (45th under the written rule) | — |
| K27 (all 27 laws) | 27 | 1 | refused at the 12th birth | — |
| Q4 (four laws meeting once each, with (2,5,8)) | 5 | 1 | refused at the 3rd birth | — |

Every cover laid was read (`copycover.py`'s census): at every round each knot read one cover, of R's class. T7 with
refused births left out keeps 279 laws at round 3 (64 refused), top bound by 28 laws, not strict; the copying and
written rules agree through round 3 there, since the first refusal is in round 3.

## First covers from a weighting

| First cover | Samples | Bound | Every law needed (strict at height 1) | A strict class that grows | Strict tower after copying |
| --- | ---: | ---: | ---: | ---: | --- |
| W_offer, stop at the first binding | 2,000 seeds | 1,781 | 165 (38 classes) | 18 (17 F5, 1 S6) | 2 of the 38 classes strict at round 2 (F5, S6: the 18 seeds); 30 complete round 2 |
| W_offer, gate off (control) | 2,000 | 2,000 | 164 | 17 | — |
| W_offer, every law offered | 2,000 | 1,764 | 0 (14 to 18 laws) | 0 | — |
| W_one(0.3), five knots | 200,000 | — | 214 | 214 (F5) | F5^r |
| W_one(0.6), five knots | 200,000 | — | 41 | 41 (F5) | F5^r |
| W_one(0.3), six knots | 200,000 | — | 62 | 1 (P6) | P6^r |
| W_one(0.6), six knots | 200,000 | — | 43 | 0 | — |
| W_one, seven knots (b = 0.3, 0.6) | 400,000 | — | 10 | 0 | — |

- **The discriminating evidence is in the strict row.** Of 38 classes with every law needed at height 1, 36 (147 of
  165 seeds) are not strict at round 2 once copied, and the two that are are exactly grown classes. A control sample of
  56 bound classes with a spare law cannot be strict (a spare law stays spare under substitution, the advisor), and
  none is: 26 complete round 2.
- **The every-law-offered stop is never strict by construction** (a cover of 14 to 18 laws is never least).
- **The gate's most frequent first cover under the bound stop never binds:** 215 of 2,000 seeds (230 under the
  every-law stop) end at one 18-law class, not-all-equal on one marked member per block with the other two members
  alike (the advisor's reading of its form), and none of the 215 binds the founder.
- **W_one with seven knots** is the onelayer sampler's K = 6; the five-knot rows are new here (F5's size).

## Feeding back, with refused births left out

| First cover (gate-picked class) | Copying rule: laws, refused at rounds 2, 3 | Written rule: laws, refused | Written rule, re-proposed laws last: laws (regained) |
| --- | --- | --- | --- |
| 106 (six laws) | 123; 7, 24 | 123; 7, 51 | 125 (2) |
| 1217 (seven) | 223; 8, 24 | 223; 8, 64 | 223 (0) |
| 64 (seven) | 207; 8, 48 | 210; 8, 77 | 210 (3) |
| 1101 (seven) | 269; 4, 26 | 269; 4, 46 | not run |
| 142 (seven) | 269; 4, 26 | 269; 4, 46 | not run |
| 11 (seven) | 266; 4, 29 | 267; 4, 48 | not run |
| 48 (seven) | 266; 4, 29 | 267; 4, 48 | not run |
| 89 (seven) | 248; 4, 47 | 249; 4, 66 | not run |

All eight first covers have every law needed at height 1 and are refused at round 2. None of the 16 runs binds its top.
The copying rule's stage is a part of the written rule's when both take the same order; the earlier 26-law difference
for class 106 was the order. The advisor predicted the two written runs that were unfinished when it was asked (48 and
142) exactly.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Repetition | Every cover is a copy of the first: repetition, with the template in the stage rather than in the rule |
| Tower | Strict at every height from a strict class that grows (P6, S6 proved; F5, C7 through round 3), from one knot with the first cover told |
| Recursion | **Not reached.** Each round's births are read off the previous round's laws through the written block record, which is the form of "feeding its own output back in". But with nothing refused the result is the same function of the first cover as the written rule's, and with refusals left out it is a part of the first cover's tower (Proposition 2): the rule never lays a law the first cover lacks, so nothing is added |

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — each knot copies the cover it lies in | **Status:** Answered (referee pending) | The rule grows R^r from any connected first cover the gate passes (proved); a positive is repetition of the first cover; the first cover and the block record must be told |
| Local direction — copying rules | Practically exhausted | Copying with deletion by the gate only loses laws (proved); in the runs tried no least binding cover arose |
| Broader exploration — recursion by growth | Narrowed | What is missing is a source of new laws between rounds; copying supplies heredity, the gate supplies only deletion |
| Long-term goal — G18 Comparing growth laws (the recursion rung) | Obstruction learned | The pattern need not be written in the rule, but then it must be in the first cover; sampled first covers give a strict tower rarely |

**Next step:** Research directions — selected: #1

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed at
the records; its table and ratings as it gave them, the last two columns shortened), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Copying with repair (G18 recursion; A333; A344's challenge): where a copied law is refused, the knot offers the laws on its own three blocks its cover did not hold, in uniform order under the gate; arm A stops at the first one kept, arm B when the knot's crossing is bound; children copy the result. Adds new laws between rounds | 2/3 expected; 3/3 if positive | 3/3 | Both arms at round 2 from the 8 least classes refused at round 2 and the 30 control classes, 20 seeds each, each crossing's binding read in the stage; round 3 where every crossing is bound; then arm B from the founder alone, 200 seeds → a strict round-3 stage that is not the first cover's tower, or the share of covers in a grown class rising by round; or 500 repaired covers with the least share at or under W_offer's 9% and none strict | Selected · awaiting go-ahead |
| 2 | One inherited change of the odd place, three layers (G18 tower; B341, B340): SELF-COVER's rule with the role order kept per knot; a new knot takes the odd place of the cover it was born in. Adds a relabelled copy; every cover stays in P6's class | 2/3 expected; 3/3 if positive | 3/3 | One round-1 knot given another odd place (12 stages), round 3, every prefix read; then one change at round 2 (72) → a faithful strict three-layer stage that is not P6^3 up to renaming, or all 84 refused or not strict | Alternative · deferred |
| 3 | The stage as the template through the gate, no copying law (A244; A333): every law is offered, none copied | 1/3 expected; 3/3 if positive | 3/3 | P6^2 and F5^2 each less the cover under one knot; the 26 other laws offered on that knot's blocks until its crossing is bound, 2,000 seeds each; count the missing cover by name, a cover in its class, a cover leaving the stage strict → positive if the class returns at ten times its founder-alone rate, then A244's test on a second pattern; otherwise closed with what the gate does template | Alternative · deferred |
| 4 | First covers under a weighting that reads need (G17; tower rung). A source of first covers, no new laws between rounds | 2/3 expected; 2/3 if positive | 3/3 | (a) the least binding parts of the 1,781 bound gate-picked covers by class, and the weight of ending in a grown class when spare laws are dropped in uniform order; (b) for the 28 least classes bound but not strict at round 2, which laws are spare and which cover refuses their deletion states; (c) F5's births by kind and its rate under a proposal of those kinds against W_one's 0.107% → the three numbers; positive if a weighting reading one cover alone gives the grown classes 10% or more | Alternative · deferred |
| 5 | Leftovers: the re-proposed-last arm on the five other classes and at round 4; each crossing's binding in the stage for every skip run; W_one with the bound stop instead of a told number of knots; round 3 for the 26 control and 28 least classes that complete round 2; the slot read from held pairs for P6; more orders for the pruning census; births that waited in the `classcopy` rows | 1/3 expected; 2/3 if positive | 3/3 | Each cell computed | Alternative · deferred |
| 6 | Stop: more rounds, seeds or first covers under deletion alone; larger W_offer or W_one samples for the same columns; skip runs at round 4; wording the copying rule as recursion | 0/3 | — | — | Alternative · deferred |

The advisor's odds: a strict positive for #1 at about one in ten, because the gate's refusals are close to blind to
binding; the probable return is A339's weaker reading (every crossing bound, spare laws) with no pattern told, and arm B
puts the block-majority reading inside the rule. #2 at about one in three. #3 well under 1% for the exact cover.

- **#1.** It is the least addition the study shows is missing (proof.md, Proposition 2): a law the cover did not hold,
  offered at an event the rule already has (a refusal) and then copied. Two cautions the thread adds: arm B's trigger
  reads the crossing, which is a scaffold to register before it runs; and a positive is still copying as a law (A244),
  so it would answer the recursion rung's form, not A244's copier.
- **#2.** Checked: SELF-COVER's referee read all 243 odd-place choices as strict at round 2, and every round-3 run on
  record redrew the odd place each round, so kept and inherited was never run. It serves the tower rung, not recursion
  (every cover stays in P6's class).
- **#3.** The only direction with no copying law at all, so the only one aimed at A244's copier.
- **#4.** Checked: 28 of the 38 least classes complete round 2 bound and not strict (`out/classcopy_strict_r2.json`).
  It would give a better first cover, which Proposition 2 says copying then repeats.
- **Where the thread differs.** Nowhere on the ratings. The advisor's checks are folded in: the skip argument is
  withdrawn and Proposition 2 stated; "the stop, not the gate" is replaced by the seed-by-seed count (verified: 156 with
  nothing refused, 9 gate-only after one refusal, 8 four-law covers without the gate); the denominators, the
  recursion wording (SELF-COVER's referee struck "recursive"), the scope of "pruning" and the scaffold line are
  narrowed.

**STOP** on this line's question. Settled: the cover pattern need not be written into the rule; a rule in which each
knot copies the cover it lies in grows the first cover's tower, and with deletion by the gate as the only change it
never lays a law the first cover lacks. The ingredients that must be told are the first cover and the block record.
The recursion rung is not reached by copying. Open: a source of new laws between rounds (#1), and the stage as the
template with no copying law (#3).

**Corrections:** none from this study. Folded in before its close: the written-rule study's referee (one Block,
narrowings), `docs/CORRECTIONS.md`.
**Goals:** G18 checkpoint row added.
**Assumptions:** A344 added (the copying rule's first cover and block record, a scaffold); A333 history line (the
copying rule meets its challenge's wording but not its statement: what is laid is fixed by the first round).
**Scaffolds:**
- The first cover: told (ten patterns), then picked by the gate from offered laws until bound (W_offer), then grown by
  one-distinction births with blocks read from the stage (W_one). The tower follows from the told strict classes; under
  the sampled choices from 18 of 2,000 seeds (W_offer) and at most about 0.1% of samples (W_one). So "a strict tower
  follows" is about the told first cover. Copying with deletion cannot replace it (Proposition 2). A source favouring
  covers with every law needed is not enough (36 of 38 such classes are not strict once copied); it would have to
  favour the four grown classes, by the advisor's count 2% to 5% of the least covers of five to eight laws under the
  uniform weighting (C7's class not worked).
- The number of knots in W_one's first layer: told (five, six, seven); not tested under a stop.
- The block record (made from whom, slot): kept; matching read from held pairs was not run.
- The order within a round (the order read, with waiting): changed by offering the written rule's extra laws last. The
  final stage then contains the copying rule's; with nothing refused, Theorem 1 makes the order irrelevant to the final
  stage.
- The stop at the first binding (W_offer): it reads the readings the tower is judged by; with the gate off it gives the
  same rate, so the stop, not the gate, picks the strict covers.
**Basket:** `WIDENING-ROSTERS-20261125-001#1`, `LINKED-UNDER-CAP-20261126-001#1`, `TWO-RECEPTIONS-20261126-001#1`
(3/3, 3/3, none about recursion); taken: `SELF-COVER-20261202-001#1` (this study).
**Advisor:** consulted before the claims were fixed (Theorem 1's connectedness, the births, the skip reading, the rates
and controls, the words) and at the close for the directions above; logged in `docs/ADVISOR_HIVEMIND.md`.

## Final report as sent

Sent to the thread on 2 December 2026 at about 19:30 UTC.

**Result: the cover pattern can be read from the stage, but what grows is still a repetition of the first cover.** Recursion by growth is not reached. Referee running.

- **The rule.** No pattern is written into it. Each knot reads the laws on its own three blocks (the cover it lies in) and lays them again on its own new blocks.
- **What grows.** From a told first cover, it grows exactly that cover's tower (proved, if the cover is connected). Computed through round 3: P6, S6, F5 and the seven-law class are strict.
- **Starts where no tower should arise stay without one:** P6 less a law grows with its top free; P6 with a spare law grows but is not strict; T7 and N7 are refused at round 3, K27 and Q4 in round 1.
- **Recursion or repetition, plainly.** The rule reads its own output, but every cover it reads is a copy of the first. When the gate refuses a copy, the next round copies the pruned cover. So every cover stays a part of the first, and the rule never lays a law the first cover lacks (proved). Pruning produced no cover that binds with every law needed (0 of 296 tried).
- **The first cover is a scaffold, and the result depends on it.** Picked by the gate from offered laws until bound: a strict tower follows in 18 of 2,000 seeds; mostly the stop picks it, not the gate. Grown by one-distinction births: at most about 0.1% of samples.
- **Must be told:** the first cover and the block record (each distinction's parent and slot). What's missing for recursion is a source of new laws between rounds.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt | Answered (referee pending) | Proved and computed; a positive is repetition |
| Local: copying rules | Practically exhausted | Deletion alone only loses laws (proved) |
| Broader: recursion by growth | Narrowed | Needs new laws between rounds |
| G18 recursion rung | Obstruction learned | The pattern leaves the rule but must sit in the first cover |

**Next step:** Research directions, selected #1. The directions are the advisor's.

| # | Direction | Payoff | Concreteness |
| --- | --- | --- | --- |
| 1 | Copying with repair: a refused copy offers new laws on the knot's own blocks, and children copy the result | 2/3 (3 if positive) | 3/3 |
| 2 | One inherited change of the odd place, three layers | 2/3 (3) | 3/3 |
| 3 | The stage as template through the gate, with no copying law (A244) | 1/3 (3) | 3/3 |
| 4 | First covers under a weighting that reads need | 2/3 (2) | 3/3 |
| 5 | Leftovers | 1/3 (2) | 3/3 |
| 6 | Stop: more deletion-only runs | 0 | — |

I agree with the ratings. The advisor puts a strict positive for #1 at about one in ten. #3 is the only lead aimed at the owner's copier as a made pattern.

**Corrections:** none from this study. Earlier today: SELF-COVER's referee, one Block plus narrowings, already reported. The advisor's close check withdrew one draft proof step before commit, replaced by a proved proposition. **Goals:** G18 row added. **Assumptions:** A344 added (first cover and block record, scaffold); A333 history line. **Scaffolds:** the first cover was told, then gate-picked, then grown, and the result changed, so it is about the scaffold. The block record and W_one's knot count are still told.

[Decision record](https://github.com/jscul/knotlab/blob/main/research/COPY-COVER-20261202-001/decision.md)
