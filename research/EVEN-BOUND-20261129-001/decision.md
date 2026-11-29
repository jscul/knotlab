# The even-count bound: on every patch whose counts off the selvage are even and at least six, the law has no shortcut

Epic `EVEN-BOUND-20261129-001`, under G1 Space from a law, at the owner's go-ahead ("Yes let's do 1") on the kept-ruler
study's direction 1. Proof: [proof.md](proof.md). Design, frozen predictions, review and results: [README.md](README.md);
code [evenbound.py](evenbound.py); outputs [gates.json](gates.json), [summary.json](summary.json), `patches.json.gz`,
`wheels.json.gz` and `grown.json.gz`. Referee pending (R1, unit `ref-evenbound-1`).

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — does the law never read short on even patches? | **Status:** Successful | Proved, by extending the refereed weave-heights proof. Checked: no shortcut on 38,862 listed and 1,720 seeded even patches, nor on 40 grown ones, with every lemma holding on each and all seven gates |
| Local direction — the bound on even patches | Retire as a computation | Proved and checked. What remains is a converse, and the odd counts above seven |
| Broader exploration — what the law's own reading can select | Known alternatives | The literature's three-colouring of triangulations, bridged graphs and Thurston's heights carry the proof |
| Long-term goal — G1 Space from a law | Obstruction learned | A ruler test at any depth refuses no knot that keeps the pattern even, so the law's own reading cannot single out six among even counts of six or more |

On a patch whose distinctions off the selvage all hold an even count of six or more knots, every bond holding two
distinctions has at least steps + 2 members (proof.md). The two halves of the condition do separate jobs on a disc.
Evenness gives the three classes, and with them the height reading of the law's states. At least six gives the disc,
flagness and the bridged pair graph, and with them D + D = 3 steps. Neither can be dropped: a cycle of four reads
short at three steps, and a cycle of seven at four.

**Two corollaries, added at close** (short proofs, not frozen):
- **Every even patch is read faithfully.**
  - Singletons and pairs are free (Corollary 4).
  - A constrained triple with free pairs is a bond of three. If its members are pairwise co-knotted, it is a knot
    (Lemma B). Otherwise it holds two distinctions at least two steps apart, and the bound would need four members.
  - The run found all 40,582 even patches read faithful.
- **No ruler test selects six.** Take a growth rule that refuses a knot when the law then has a shortcut within d steps,
  for any d. It never refuses a knot after which the pattern is an even patch, by the bound and the first corollary.
  - Every even patch can be built through even patches (the literature's shellability), so such a growth can reach
    each of them without a refusal.
  - So the law's own reading, at any depth, admits closings at 8, 10, 12 and every even count as freely as at six.
  - Whatever makes six typical must be a weighting of the growth, not the law's reading. Under the even-only growth
    rule here, 61 of the 71 closings were at six: six is the first count the rule allows.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | What could make six typical: the weighting of closing counts under a growth whose only refusals are the law's own (faithfulness and the ruler at three and four steps) | 3/3 — Barrier | 2/3 — Testable | Time the free-growth disc rule with the ruler at three and four steps on 10 seeds, and tabulate closing counts against the even-only rule's 61 of 71 at six → the weighting at six, or a stop on cost | Selected · awaiting go-ahead |
| 2 | The reach of odd counts above seven: do cycles of nine or eleven ever read short, with more knots around them? | 2/3 — Theorem | 3/3 — Ready | Wheels of nine and eleven with a second ring of knots, read by truth table to six steps → the first shortcut, or none | Alternative · deferred |
| 3 | The upper side on even patches: where is bond distance exactly steps plus one, and where above? | 2/3 — Theorem | 3/3 — Ready | Exact bond distance at every pair of the listed even patches to 11 knots → the pairs with excess, by where they sit | Alternative · deferred |
| 4 | A self-contained proof of the bridged step for even patches (convex balls and the triangle condition), replacing the cited theorems | 1/3 — Incremental | 2/3 — Testable | Prove the triangle condition on even patches from Lemma B and Gauss–Bonnet → a proof, or the step it needs | Alternative · deferred |

1. **Payoff 3/3:** G1 asks whether a law grows space. The second corollary shows the law's reading cannot single out
   six among even counts, so the question becomes whether growth weights six above the rest. Under the even-only rule
   it does, by first admission (61 of 71). Direction 1 asks whether a growth whose only refusals are the law's own does
   the same. **Concreteness 2/3:** the kept-ruler study's reader reads four steps at 10 to 25 s a pattern, so a growth
   check at four steps must be timed before it is run.
2. **Payoff 2/3:** it decides whether the class a full ruler admits is the even one or larger. Nine and eleven read
   exactly in the wheel family, within four steps. **Concreteness 3/3:** the patterns are small.
3. **Payoff 2/3:** the exact ruler, the law's distance equal to the steps plus one, in the even class. **Concreteness
   3/3.**
4. **Payoff 1/3:** rigour where the proof now cites. **Concreteness 2/3.**

**STOP** on the even-count bound: it is proved, and every frozen check held. **GO** on direction 1, put to the owner,
who has chosen each step of this line in this session.

**Corrections:** none from this study. Since the last report, the kept-ruler referee's report was folded in (two
Blocks, below in the report to the owner).

**Goals:** G1 gets an "Obstruction learned" checkpoint row and a line under "Stands on". No goal changed.

**Assumptions:** A324 entered (the growth rule for P3, scaffold), tested: all 40 grown patterns are even and read
exactly.

**Scaffolds:**
- The bounds of the exhaustive list (13 knots), the general patches (11) and the criterion (9 knots with sets of up to
  six, and 100 seeded patches with sets of up to five).
- The seeded generator and its seeds.
- The growth rule A324.
- The wheel family's span of four steps.
- The cited bridged-graph theorems, whose two conclusions used were checked on every patch read (direction 4 would
  remove them).

**Basket:** `BOTH-LONG-20261126-001#1` (3/3, 3/3) leads this line's group, then B196 and `REDUCE-BLOCKS-20261119-001#1`
(3/3, 2/3). None was taken: they belong to the entanglement line, bounded reach, and blocks that share two knots.

**Advisor:** unavailable (claude-fable-5-2 not recognized, claude-fable-5-1 at its usage limit; logged). An independent
reviewer checked the proof and the checks before the freeze and found no Block. Its coverage, faithfulness,
bridged-fact, gate and wording fixes were adopted (README, "Review before the freeze").

## What was found

- **The proof** (proof.md): Lemmas A, B and C and an adapted Lemma 5, with the weave-heights chain reused. Two
  examples show that each half of the condition is needed.
- **Gates: all seven hold,** including the literature's counts of patches with no distinction off the selvage at every
  size to 13 knots.
- **P1 holds:**
  - no shortcut on the 38,862 listed even patches (2 to 13 knots);
  - none on the 1,720 seeded ones (16 to 23 knots; 862 with two or more distinctions off the selvage, one above six;
    closed distinctions 1,049 at 6, 844 at 8, 591 at 10 and 383 at 12).
- **P2 holds:**
  - every lemma check and faithfulness on all 40,582 patches;
  - Proposition 3 on 2,095,906 sets.
- **P3 holds:** no shortcut on the 40 grown even patterns, over 54,303 pairs three and four steps apart.
- **P4, measured:**
  - Among general patches to 11 knots, all 3,599 even ones read exactly.
  - 8,818 of the 10,243 with a count under six read short, and 6 of the 78 with an odd count above six and none under.
  - In the wheel family, only seven reads short; nine and eleven do not.

## Intuitions (exact links, not evidence)

- **The law reads the literature's three-colouring and its nonpositive curvature, and nothing finer.**
  - The proved class is where two conditions of the literature meet. Even counts give the three-colouring, and so
    Thurston's height functions for the law's states. Counts of six or more give the bridged pair graph, whose balls
    are convex.
  - Within that class the law's ruler never reads short, so it cannot tell six from eight. The endless six-regular
    weave is one case among many in the class.
  - Cheapest test: direction 3. If excess also ignores the count, the law reads the whole class alike.
- **First admission, the literature's first-success (geometric) distribution.**
  - In growth one knot at a time, a distinction is closed by the first admissible closing that is proposed. If each
    admissible chance closes with probability p, the least admissible count is taken with probability p, the next with
    (1 − p)p, and so on.
  - With closings below six and at odd counts refused, six comes first and took 61 of 71 closings, eight 7 and ten 3.
    That is close to p = 0.86.
  - Six would then be typical under the growth's weighting because it is the least count the rules admit, not because
    the law prefers it.
  - Cheapest test: direction 1.
