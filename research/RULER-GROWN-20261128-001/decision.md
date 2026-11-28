# The ruler on grown rosters: the law's bond distance reads the history between members, never their steps

Epic `RULER-GROWN-20261128-001`, under G1 Space from a law, at the owner's go-ahead ("Yeah, let's do 1") on the G1
reread's direction 1. Design, frozen predictions, review and results: [README.md](README.md); code
[ruler_grown.py](ruler_grown.py); outputs [gates.json](gates.json), [summary.json](summary.json) and
[rounds.json.gz](rounds.json.gz). Every pair of members of each round read, m = 3 through round 6 and m = 4 through
round 4, each pair counted once. Independent referee pending (brief in `referee-R1/`).

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — whether the law's bond distance between members of a grown round equals their witnessed steps | **Status:** Successful | No. B ≥ 2s at all 953 pairs, and s + 1 only at the 27 offshoot pairs (P2). B is the cheapest path through the history at 867 (P1 failed at m = 3) |
| Local direction — the parity ruler on the widening rosters | Retire as a computation | The answer is clear on both families; what is left is a proof for every round (direction 2) |
| Broader exploration — the law's own distance on grown structures | Known alternatives | Theorem 5's orthant bound, the built weaves' not-all-equal ruler and the cycle-ruler studies; not-all-equal on grown rosters not assessed |
| Long-term goal — G1 Space from a law | Obstruction learned | Under parity the law's ruler does not read a grown round as a space: it reads the history beneath the round |

The members of one round of this growth are the literature's simplex lattice in witnessed steps. The parity law's own
measure between two of them, the least bond holding a distinction of each, is never that lattice's distance:
- it is at least twice the steps at every pair read;
- it equals steps plus one, the built weaves' ruler, only for an offshoot and the pure sum beside it;
- it is not a function of the steps at any round, and its mean falls again at the largest steps.

What it counts is a route through the members' common past. It is the cheapest path of knots between them, each knot
counted by its places minus two: exactly so at 867 of the 953 pairs, and within two at the rest. Every departure the run
read has a least set of one of two kinds:
- the start knots and P_0, which meet each other and so act as one knot of 2m places (the reviewer's sets, item 6);
- at m = 3 only, a pure sum that the route passes by its three offshoots, three of whose five places then lie on the
  route (a chain cycle).

The frozen P1 said that with the start barred the least bond is always a cheapest path. It holds at every pair of m = 4
and fails at 42 of 917 pairs (loose reading 51 of 365), all at m = 3, through the chain cycle. The frozen "Why P1" named
that mechanism and judged it absent.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Not-all-equal on the same histories: does the built weave's law read the grown round's steps? | 3/3 — Barrier | 1/3 — Stated | Time an exact not-all-equal bond reader (projections by satisfiability) at m = 3 round 2 → a reader that finishes round 3, or a stop on its cost | Selected · awaiting go-ahead |
| 2 | Prove P2 at every round: B ≥ 2s, and s + 1 only beside an offshoot | 2/3 — Theorem | 2/3 — Testable | Bound the cut of a joined set holding both members' parents by their meetings, with the start and chain cycles as cases → a proof, or a pair that breaks it at a larger round | Alternative · deferred |
| 3 | The exact rule: the cheapest route with the start as one knot and the m = 3 pure-sum saving | 1/3 — Incremental | 2/3 — Testable | State the rule, score it on the 953 pairs, then predict m = 3 round 7 before reading it → every departure predicted, or the first missed | Alternative · deferred |
| 4 | Credit check for the readers line: Kleitman; Conway–Gordon and Sachs; Chartrand–Harary; Burger–Harborth; the quadrangulation catalogues | 1/3 — Incremental | 3/3 — Ready | Read the works → credit lines | Alternative · deferred |

1. **Payoff 3/3:** on the built weave the not-all-equal law's ruler is exact (steps plus one). Whether it reads the grown
   round's steps decides whether either of the program's two laws makes the grown round a space in its own measure. That
   is G1's question 9, and the law is this study's untested scaffold. **Concreteness 1/3:** a not-all-equal bond is not
   a cut. Reading one needs the projected allowed states, and no reader exists at these sizes. The histories are the same
   under both laws (the roster proof's law holds for each).
2. **Payoff 2/3:** it would turn the computed answer into one for every round. **Concreteness 2/3:** item 3's formula and
   item 4's meeting count give the route, and the pre-freeze reviewer sketched a count by runs. The start and the chain
   cycles need their own cases.
3. **Payoff 1/3:** an exact formula, of local use. **Concreteness 2/3:** both mechanisms are named.
4. **Payoff 1/3.** **Concreteness 3/3.**

**STOP** on the parity ruler for these rosters: the computed answer is settled on both families. What remains open is
a proof for every round (direction 2) and the other law (direction 1). **GO** on the law, this study's untested
scaffold. Its first step is a bounded cost probe, put to the owner, who has chosen each step of this line in this
session.

**Corrections:** none. The draft P1 (the least bond always a cheapest path) was false by hand at the start knots. The
pre-freeze reviewer found it, and it was restated before the freeze; the frozen P1's failure is a result, not a
correction.

**Goals:** G1 gets an "obstruction learned" checkpoint row and a line under "Stands on". No goal changed.

**Assumptions:** A321 entered (a member's bond distance is read over the distinctions it holds, scaffold). It was tested
against the loose-only reading: B_loose − B is the two members' places minus two each, wherever both least sets are
paths.

**Scaffolds:**
- The start family and its rounds are a chosen part of the starts, as the roster study chose them.
- The member reading is A321, tested against the loose reading.
- The start-barred reading attributes departures to the start; no claim rests on it alone.
- The law is parity only; not-all-equal was not run (direction 1).

**Basket:** `BOTH-LONG-20261126-001#1` (3/3, 3/3) and `VALUE-CHANGE-20261126-001#1` (3/3, 3/3) lead this line's group,
then B196 (3/3, 2/3). None was taken:
- the first two belong to the entanglement line, whose readers' questions this G1 study does not touch;
- B196 asks for a decision procedure on bounded reach, a different object from bond distance.

**Advisor:** unavailable. claude-fable-5-2 was not recognized as a model, and claude-fable-5-1 returned its usage
limit; both were logged in the hivemind. An independent reviewer checked the design before the freeze, reasoning by hand
on the population and computing only outside it. Its findings, all adopted, are in the README's review section:
- the draft P1 false at the start knots;
- gate (i) failing on patterns whose wired graph was not joined;
- five scoring bugs.

## What was found

- **Gates.** All ten hold:
  - 218 random joined patterns and 267 knot pairs, no disagreement;
  - the history is the roster proof's at every round;
  - members are 2s meetings apart, two newest offshoots 2s − 1;
  - every cheapest path's set is a bond of its stated size;
  - the symmetry and the exact devices hold on every pair read in full;
  - all 400 least cuts tested are knots.
- **P1** fails at m = 3 and holds at m = 4. With the start barred:
  - held reading: 42 of 917 pairs depart, all at m = 3 rounds 5–6, each by one;
  - loose reading: 51 of 365 depart, at m = 3 rounds 4–5, by one, three by two.

  36 pairs are separated by the start at round 2 and stand outside P1.
- **P2** holds. B ≥ 2s at all 953 pairs, and B = s + 1 at exactly the 27 offshoot pairs.
- **P3.**
  - At every one-step pair, B is the cheapest common parent's places minus one (2, 4, 5 or 7).
  - Mean B by steps at m = 3 round 6 is 4.1, 10.2, 15.1, 17.9, 17.6, 17.0 and 15.0 for s = 1 to 7.
  - The reviewer's count with the start as one knot is exact at every pair of m = 4 and of m = 3 rounds 2–3. It is one
    too high at 30 pairs of m = 3 rounds 4–6, where a chain cycle lies alone or beside the start.

## Intuitions (exact links, not evidence)

- **A bond is a wall around a route through the past.**
  - Under parity, with each distinction held by one or two knots, the program's bond is the literature's bond of a
    graph: a minimal edge cut, the loose distinctions wired to one outside vertex.
  - A joined set's cut counts each knot's places less twice its inside meetings: Σ (places − 2) + 2 − 2c. So the least
    bond between two members is a cheapest route through their history, each knot charged its unused places, less two
    for each cycle inside. That is the literature's vertex-weighted shortest path, corrected by cycles.
  - Cheapest test: the formula alone gives B at 867 of the 953 pairs, and the cycles explain every departure read.
- **More than half inside.**
  - A knot added to a set lowers its cut exactly when more than half of its places lie inside. That is the gain rule of
    the literature's local search for small cuts, the Kernighan–Lin move.
  - At m = 3 a pure sum has five places, and three of them can lie on a cheapest route that passes it by its three
    offshoots. At m = 4 it has six, and three inside is only half.
  - Cheapest test: predict the departures of m = 3 round 7 from this rule before reading them (direction 3).
- **The start as one knot.**
  - The start knots and P_0 meet as the literature's complete graph on m + 1 vertices. Its cut is 2m distinctions for
    m + 1 knots, so it acts as one knot of 2m places, the literature's contraction of a dense block.
  - Cheapest test: the reviewer's count with the start contracted is exact at every pair of m = 4 read here. Check it at
    m = 5 round 5.
