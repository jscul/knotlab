# The cover as a rule each knot applies to itself — what stands

`SELF-COVER-20261202-001`. An exploratory study, not frozen (`README.md`); proofs in `proof.md`, results in `out/`.
**Referee pending.**

**Answer: yes, as a written rule, and that is not yet recursion by growth.** A rule written to carry out the
substitution grows the built strict tower from one knot under the registered gate. The cover pattern, shared block
members matched alike, and a round count are written into it. Apart from one piece (the odd place, which it can read
from the stage), no knot's act depends on what the stage holds.
- **The rule.** In each round every distinction gets two new members of its block, and every knot lays the cover
  pattern's other five laws on them. Births are one-distinction proposals under the registered gate.
- **What it grows.** After r rounds it holds exactly P6^r (6, 36, 216 and 1,296 laws at rounds 1 to 4).
  - **Legal and faithful.** Every birth is legal, and every prefix passes the registered gate. All prefixes were read
    through round 3, and 22 sampled ones at round 4.
  - **Strict:** read through round 3. Round 4 equals P6^4 by name, which is strict by the TWO-STACK referee's proof.
  - **Proved for every round** (proof.md, Theorem 1).
- **Why this is not the owner's recursion.**
  - **Output read up is input, but not because of the rule.** Read one layer up by its blocks, the output takes exactly
    the states of the previous round's stage. That holds for every tower of one pattern (TAKE-UP's Theorem 5), and the
    earlier studies did not call it recursion.
  - **The rule copies.** Each knot lays a fixed pattern every round, which is A333's and A244's copier, not growth
    feeding on its own output.
  - **What would change that.** The one act read from the stage is the odd place, a knot's place outside the one pair it
    shares. The advisor's first direction below asks for the pattern itself to be read from the stage.
- **The gate stops some cover patterns but does not select for binding.** It refuses T7's and N7's at round 3, the four
  laws meeting once each in round 1, and P6 with the odd group rotated each round at round 3. It passes P6-3, which binds
  nothing, P6 with a spare law, and the rule with the same members every round.
- **The births.** Births that do not share a held pair number 2, 6, 18 and 54 at rounds 1 to 4 (2·3^(r−1)); the rest
  share one. So neither kind is closed under covers (B338's first step, from the logs; the advisor's count).

## Which pieces can be removed

| Piece removed or changed | Runs (seeds) | Every read prefix faithful | Equal to P6^r (by name; up to renaming) | Strict |
| --- | --- | --- | --- | --- |
| None (base), round 3 | 1 | yes (all 215 prefixes) | yes | yes |
| None (base), round 4 | 1 | 22 of 22 read at round 4 | yes | not read (equals P6^4) |
| Order within a round (random, laws wait) | 100 at round 2; 20 at round 3 | all | all | all |
| Synchronous rounds (a count of covers laid instead) | 5 at depth 2; 5 at depth 3 | all | all | not read |
| Group labels: odd place read from the shared pair | 1 at round 2; 1 at round 3 | yes; yes (all 215) | yes; yes by name | yes; yes |
| Group labels and order together (random order, laws wait) | 3 at round 3 | yes (all 215 each) | yes by name | yes |
| Group labels, order and rounds together (a random knot at a time, a count of covers laid) | 5 at depth 3 | 22 of 22 read each | yes by name | not read |
| Group labels: random role order per knot | 100 at round 2; 10 at round 3 | 100; 7 (3 refused) | 0; 0 | 100; 0 (153–204 of 216 needed) |
| Group labels: odd group rotated each round | 1 at round 3 | refused at the 31st birth of round 3 | — | — |
| Member order, per knot (each knot matches shared members its own way) | 100 at round 2; 10 at round 3 | 13; 0 | 0; 0 | 13; — |
| Member order in the odd place only | 100 at round 2; 10 at round 3 (every 10th prefix read) | 100; 10 | 0 by name, 49 up to renaming; 0 by name (renaming not run) | 100; 10 |
| New members every round (the same members each round) | 1 at round 3 | yes | no (28 and 119 laws at rounds 2, 3) | no layered blocks |

Every prefix was read in the round-2 runs and the round-3 runs of the last five rows except where a sample is named.
The round-3 runs of `variants.py` (order) read every 60th prefix; their stages equal P6^3, so Theorem 1 covers every
prefix.

- **Group labels are not needed, for P6.** A knot's odd place can be read from the stage: it is the place outside the
  one pair the knot shares. With that, the rule grows P6^r with no groups written, at round 3, with random order, and
  without rounds (a random knot at a time, keyed by a count of covers laid); the founder's first choice is a renaming.
  The combined run's summary is in `out/log2_ingredients.py_shared_order_3_1_3_1_P6.log` (its JSON was not written:
  a path bug, fixed). This needs P6's form: F5's laws share no pair, so there is nothing to
  read, and the program stops rather than fall back.
- **F5 needs less.** Its laws share no pair, so no law is implied whatever the matching: per-knot matching and random
  role orders stay faithful in 100 of 100 runs at round 2. They do lose strictness: 69 and 60 of 100 are strict, and only
  1 is F5^2 up to renaming. At round 3 all 10 runs of each stay faithful (every prefix read) and none is
  strict (99 to 118 of 125 laws needed at the top).
- **Random role orders, redrawn every round, are not enough.** 100 of 100 sampled choices of odd place per upper law are
  strict at round 2, in 36-law stages that are not P6^2. These are other strict two-layer stages, with the odd block in
  different groups under different upper laws, the same freedom as STRICT-FORM's 44-law stage (the advisor). Only one of
  the 243 choices is P6^2, so the zero is the weighting's; all 243 were not read. At round 3 none of 10 is strict, but
  this variant redraws each knot's order every round (`rotate` shows a change between rounds alone is refused). An odd
  place that differs between knots but is kept was not run.
- **Shared block members, matched alike, cannot be removed from P6.** If two knots holding a pair match its two blocks' members
  by an exchange, four laws meet once each and imply four triples no knot holds. Per-knot matching survives round 2 in
  13 of 100 runs, near the 1 in 8 the advisor's count predicts, and round 3 in none of 10. The 87 refusals fall at the
  9th, 19th and 29th births of round 2, the second cover on each pair of blocks. None of the 13 survivors is P6^2 up to
  renaming (the advisor's worked count gives that outcome a chance of about 0.09).
- **Swaps in the odd place are free.** They stay faithful and strict, giving strict towers that are P6^2 up to renaming
  in 49 of 100 runs and other strict stages in the rest.
- **New members every round cannot be removed.** With the same members each round, the rule still passes the gate but
  makes neither the tower nor any layered blocks.
- **The count cannot be read off.** A finished stage has a renaming carrying any law to any law, so it keeps no trace of
  a knot's round (PARENTS-FROM-HOLDERS-20261124-001 in this setting).

## Cover patterns

| Cover pattern | Rounds | Outcome | Strict |
| --- | ---: | --- | --- |
| P6 (the built tower) | 4 | P6^r at every round | yes (rounds 1–3 read; every round proved) |
| F5 (the five-law strict class) | 3 | F5^r | yes |
| P6-3 (P6 less one law; binds nothing) | 3 | grows, 125 laws | no: top free, no crossing bound |
| P6 with a spare law (0,4,6) | 3 | grows, 343 laws | no: 141 of 343 needed at the top |
| T7 (connected by shared pairs) | 3 | refused at the 86th birth of round 3; with refused births dropped, 276 laws (67 dropped), every prefix faithful | no |
| N7 (all nine slots, binds nothing) | 3 | refused at the 45th birth of round 3 | — |
| Four laws meeting once each, with (2,5,8) | 1 | refused at the 3rd birth | — |

P6-3 is a weak control: it is a part of P6, so its growth could not have failed (the advisor). It shows only that the
binding comes from the cover pattern.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Repetition | Every knot lays the same pattern every round: repetition, written into the rule |
| Tower | Strict at every height, grown from one knot by one written rule (proved; strict read through round 3, P6^4 grown) |
| Recursion | **Not shown.** The rule carries out a substitution with the pattern, the block members' matching and a round count written in. Its output read one layer up is its input, as for every tower of one pattern. Only the odd place is read from the stage |

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — the cover as a rule each knot applies to itself | **Status:** Successful as a written rule (referee pending) | The rule grows the strict tower from one knot at every round (proved; computed through round 4); each piece tested |
| Local direction — the written rule | Practically exhausted | What can be removed is removed; the cover pattern, matched block members (for P6) and a round count remain |
| Broader exploration — recursion by growth | Unmapped | No rule yet reads the cover pattern from the stage |
| Long-term goal — G18 Comparing growth laws (the recursion rung) | Obstruction learned | The registered gate allows a recursive rule, but the rule must be told the pattern; growth is not shown to supply it |

**Next step:** Research directions — selected: #1

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed at
the records; its table and ratings as it gave them), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The cover pattern read from the stage (recursion; A333's challenge, A244; G17 for the weighting of first covers) | 2/3 expected; 3/3 if positive | 2/3 | A variant with no pattern written: each knot lays on its new blocks the pattern of the cover it lies in, itself in its own place; check it reproduces this table on P6, F5, P6-3, P6 with a spare law, T7 and N7; then seed first covers by a named weighting and pass one-law changes to children → a table of first covers by outcome (stopped at round k, unbound, strict) with weights and what the copy needs written; or the copy needs a record as large as the pattern, and it closes | Selected · awaiting go-ahead |
| 2 | What P6 needs that F5 does not; matching by held pairs (G18) | 2/3 expected; 2/3 if positive | 3/3 | `ingredients.py match` and `roles` on F5 at rounds 2 and 3; on P6, per-knot orders where a member that already has a partner in the other block keeps it → F5's row of the ingredient table; on a refusal, the gate's named fault | Alternative · started |
| 3 | The odd place kept per knot, at three layers (the tower rung; B341, B340) | 1/3 expected; 3/3 if positive | 3/3 | `roles` with the order drawn once per knot and kept, in two forms (a new knot draws its own; it takes the odd block of the cover it was born in), round 3, 20 seeds; all 243 choices at round 2 with renaming classes → one strict three-layer stage that is not one pattern's tower, or none in both forms | Alternative · deferred |
| 4 | The pattern from a weighting (G17 with G18; A249) | 1/3 expected; 2/3 if positive | 3/3 | One knot, the 26 other laws on its three blocks, added in uniform order with refusals dropped, until its crossing is bound; exact at round 1: weight of stop-sets with every law needed, by class → round 2 only if the strict classes have weight of 1% or more | Alternative · deferred |
| 5 | Leftovers of this study | 1/3 expected; 2/3 if positive | 3/3 | All 243 role choices and all 4,096 matchings at round 2 by renaming class; legality of the skip mode; the class key replaced by pair-holder counts → each cell computed | Alternative · deferred |
| 6 | Stop: more rounds, seeds or census patterns through the base rule; sampled one-distinction runs for a second layer; wording the base rule as recursion | 0/3 | — | — | Alternative · deferred |

- **#1.** It is the one direction aimed at the owner's bar: what round r lays would be read off what round r − 1 laid,
  so the rule would name no pattern. The advisor's hand note: the copy appears to need a parent for each knot and one
  of three roles for each distinction, A247's size, independent of the pattern (not checked). Its own caveat is fair:
  a rule written to copy still copies (A244). It moves the hand from the pattern to a pattern-free instruction.
- **#2.** Its first step is done here: on F5, at round 2, per-knot matching and random roles stay faithful in 100 of 100
  and strict in 69 and 60 (at round 3 faithful in 10 of 10 each, strict in none). The held-pair matching on P6 is not run.
- **#3.** Low expected payoff: every round-3 run with mixed odd places lost strictness, though the variant redrew them
  every round.
- **#4, #5, #6.** Agreed. #4 is the cheapest test of whether a weighting can supply the cover pattern. The round count
  needs no test: complete rounds supply it, and a finished stage does not hold it.
- **Where the thread differs.** Nowhere on the ratings. The advisor's checks are folded in: the recursion bullet and
  rungs row no longer say the rule recurses; the gate passes P6-3, P6 with a spare law and the same-members rule; the
  matching claim is for P6; the hash class key counts nothing and is not used; round 4's strictness is by name.

**STOP** on this line's question. Settled: the registered gate allows a written rule, applied by every knot to itself,
that grows the strict tower from one knot at every height. Group labels, order and synchronous rounds can be removed.
The cover pattern, matched block members (for P6) and a round count cannot. The rule copies a written pattern, so the
recursion rung is not reached. Open: a rule that reads its pattern from the stage (#1).

**Corrections:** none.
**Goals:** G18 checkpoint row added; B338's first step answered from the logs (neither kind of birth is closed under
covers).
**Assumptions:** A343 added: the self-cover rule's written record (cover pattern, block members, round count) as a
scaffold.
**Scaffolds:**
- The cover pattern: swapped for F5, P6-3, P6 with a spare law, T7, N7 and the four laws meeting once. It survived where
  the pattern's tower has no self-forcing set, and binding came from the pattern.
- The block members' matching: swapped for per-knot matching. It did not survive on P6, and survives for faithfulness
  only on F5.
- Group labels: swapped for the odd place read from the stage. It survived, so it is not needed.
- The order within a round, and synchronous rounds: swapped for random order with waiting, and a count of covers laid.
  Both survived.
- New members every round: swapped for fixed members. It did not survive.
**Basket:** `WIDENING-ROSTERS-20261125-001#1`, `LINKED-UNDER-CAP-20261126-001#1`, `TWO-RECEPTIONS-20261126-001#1`;
taken: `ONE-HELD-20261202-001#1` and B338 (this study). None of the three is about recursion.
**Advisor:** consulted before the claims were fixed (Theorem 1's hypotheses, the recursion reading, roles, matchings,
what cannot be removed, words) and at the close for the directions above and checks (the recursion claim, the scope of
the removals, the F5 runs); logged in `docs/ADVISOR_HIVEMIND.md`.

## Final report as sent

Sent to the thread on 2 December 2026 at 18:20 UTC.

**Result: a written rule each knot applies to itself grows the built strict tower from one knot at every height. It is a copier with the pattern written in, so the recursion rung is not reached.** Referee running.

- **What grows:** each round every distinction gets two new block members, and every knot lays the cover's other five laws on them. Under the registered gate with one-distinction births this makes exactly the strict tower at every round. It is proved, and computed through round 4 (1,296 laws).
- **Can be removed:**
  - group labels: a knot's odd place can be read from the pair it shares;
  - the order within a round;
  - synchronous rounds: a count of covers laid does instead.
- **Cannot be removed:**
  - the cover pattern;
  - block members matched alike by every knot holding them: per-knot matching survives 13 of 100 runs at round 2 and none at round 3;
  - new members each round.
- **Recursion, plainly:** the rule's output read one layer up is its input, but that is true of any tower of one pattern. Each knot copies a written pattern, so this is repetition carried out by a written rule, not growth feeding itself.
- **The gate stops** T7, N7, roles rotated by round, and four laws meeting once. It passes patterns that bind nothing.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt | **Successful as a written rule** (referee pending) | Strict tower at every round; each piece tested |
| Local: the written rule | Practically exhausted | The removable pieces are removed |
| Broader: recursion by growth | Unmapped | No rule yet reads its pattern from the stage |
| G18 / recursion rung | Obstruction learned | The gate allows a recursive rule; the pattern must be told |

**Next step:** Research directions, selected #1. The directions are the advisor's.

| # | Direction | Payoff | Concreteness |
| --- | --- | --- | --- |
| 1 | The cover pattern read from the stage: each knot copies the cover it lies in | 2/3 (3 if positive) | 2/3 |
| 2 | What P6 needs that F5 does not; matching by held pairs | 2/3 | 3/3 |
| 3 | The odd place kept per knot, at three layers | 1/3 (3) | 3/3 |
| 4 | The pattern from a weighting (exact at round 1) | 1/3 (2) | 3/3 |
| 5 | Leftovers | 1/3 (2) | 3/3 |
| 6 | Stop: more rounds or seeds of the base rule | 0 | — |

I agree with the ratings.

**Corrections:** none. **Goals:** G18 row added; B338's first step answered. **Assumptions:** A343 added (the written record as a scaffold). **Scaffolds:** the cover pattern, block matching and round count were swapped and did not survive; group labels, order and rounds were swapped and survived.

[Decision record](https://github.com/jscul/knotlab/blob/main/research/SELF-COVER-20261202-001/decision.md)
