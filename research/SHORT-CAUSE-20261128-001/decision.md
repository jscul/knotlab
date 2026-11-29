# What makes grown weaves read short: on 24 archived disc-rule bases, every three-step shortcut required a bond core using two knots on a cycle of fewer than six

> **Referee report R1, 28 November 2026: confirmed with fixes, three Blocks; frozen P1 and gates (i)–(iv) hold**
> ([the report](referee-R1/report.md)). The referee's independent readers reproduced every pair list, bond and core.
> On the disc rule it went further: every core for every excluded pattern of every witnessing bond, including cores
> the study did not list, uses two knots on one cycle of fewer than six. Read this record with these corrections
> (logged in `docs/CORRECTIONS.md`):
> - **Block: the implication runs one way.** "Where a core takes two knots of a cycle of fewer than six, the law's
>   ruler reads short, so a growth whose ruler reads its steps would have to avoid them" is withdrawn. On these bases
>   every three-step shortcut requires a core using a short cycle, but a short cycle can coexist with exact bond
>   distance. The seven knots 012, 023, 034, 045, 015, 126, 167 grow faithfully under the disc rule with no shortcut
>   at any prefix. The end has a cycle of five at distinction 0 and bond distance steps plus one at all 28 pairs.
> - **Block: the 142 free cores.** "Each take two knots on a cycle of four" is wrong. All 142 use a cycle of fewer than
>   six at a branching distinction: 91 a cycle of four, 79 of five and 3 of three, overlapping. On the free base at
>   bias 0.3, seed 3, pair {4, 45} uses three knots on a cycle of five and no cycle of four.
> - **Block: the systolic intuition claimed equality.** "The not-all-equal law's ruler reads steps plus one wherever the
>   knot pattern is systolic" is withdrawn. The referee's ten-knot pattern in that class has a pair four steps apart at
>   bond distance six, and the weave-heights record already reports excess at the selvage. The open question is the
>   lower bound: no shortcut. The three departures are three detectable obstructions related to the literature's
>   condition, not exactly its three failures: a GF(2) cycle class obstructs simple connection without being
>   equivalent to it. The convexity of balls holds (Januszkiewicz and Świątkowski, Corollary 7.5) but gives no bond
>   result.
> - **Narrowing: the short-cycle label at split distinctions.** A short path could borrow the label of a separate cycle
>   at the same distinction. Read in the core's own group, open is 175 / 38 (frozen output 177 / 39), and the two
>   orders agree at 843 (frozen 841). Disc P1 and the five-departure union are unchanged (`posthoc.py`).
> - **Narrowing: P2 is descriptive.** Different bond sizes, core sizes and base weightings separate the two samples, so
>   the null does not speak to cause. Reweighting the free null by each base's share of shortcut pairs reverses the
>   short-cycle comparison (1.03% against 1.29%). One null core is read per sampled pair whose five-member bond search
>   succeeded (2,007 of 2,010).
> - **Narrowing: units and scope.** Pair counts give one vote per unordered pair per base. P1 gives one reading per
>   pair, bond and order (551 occurrences of 461 distinct bonds; 1,102 readings of 340 distinct core sets). Hand
>   item 2 holds for a core of a bond witnessing the shortfall. Among the 24 disc bases read, closed distinctions take
>   4 to 11, 13 and 14 knots.
> - **Not a block.** The prior-work gate needs three more studies named; the patch helper should require every knot
>   reached (all archived cores are connected, so no reading changes).

Epic `SHORT-CAUSE-20261128-001`, under G1 Space from a law, at the owner's go-ahead ("Yes, let's do 1") on the direction
proposed after direction 1's first step. Design, frozen predictions, review and results: [README.md](README.md); code
[shortcause.py](shortcause.py) and, for the readings chosen after the run, [posthoc.py](posthoc.py); outputs
[gates.json](gates.json), [summary.json](summary.json), [posthoc.json](posthoc.json), [bases.json](bases.json),
`rows.jsonl.gz` and `null.jsonl.gz`. The free-growth study's 67 bases of more than four knots (each of 80 knots), every
pair two and three steps apart, one vote per unordered pair per base. Refereed (R1, confirmed with fixes, three Blocks;
[report](referee-R1/report.md)).

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — what in a grown base makes a three-step pair a shortcut | **Status:** Successful | P1 held: on the disc rule every core of every bond of four through the 194 three-step shortcuts uses a cycle of fewer than six (1,102 of 1,102; 812 of 812 off the base seen before the freeze), and all four gates hold. It is necessary, not sufficient: 119 of 718 null cores use one too |
| Local direction — the three-step shortfall on grown bases | Retire as a computation | After the run, every shortcut core reading on all three rules uses a departure of the base: two knots on a cycle of fewer than six around a distinction, a triple with no knot, or an unfilled cycle (5,856 of 5,856 readings, against 731 of 2,007 null cores) |
| Broader exploration — the law's ruler on grown structures | Known alternatives | Three detectable obstructions related to the literature's systolic condition (its simplicial nonpositive curvature); the weave-heights theorem is the flat case of the lower bound |
| Long-term goal — G1 Space from a law | Obstruction learned | Among the 24 disc bases read, closed distinctions take 4 to 11, 13 and 14 knots. On them every three-step shortcut requires a core using a cycle of fewer than six; a short cycle can also coexist with exact bond distance (R1) |

On the disc rule, the law's bond distance at three steps falls short only where the bond's core takes two knots at a
distinction at a cycle of fewer than six, the literature's positive curvature. It holds at every core of every bond
read, in both deletion orders. Null cores of non-shortcut pairs use such a cycle too (119 of 718), so the cycle is
necessary on this archive and not sufficient. At the level of bases, the five disc bases without a shortcut are the
five without such a cycle. Four of them have no distinction off the selvage, so this match rests on one base.

Under the free and open rules, none of the five frozen departures separates shortcut cores from null cores. After the
run, with cycles read around a distinction whether or not the base branches there, every shortcut core on every rule
uses one of three departures of the base:
- two of its knots on a cycle of fewer than six knots around one distinction;
- a triple with no knot;
- an unfilled cycle.

Every core read also used one of the three, so none rested on split distinctions or pairs in three knots alone. This
reading was chosen after the results and is not frozen.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | A growth that keeps its ruler: grow by the free-growth study's rules, keeping each knot only while the not-all-equal law also has no shortcut within three steps. Does the growth refuse cycles of fewer than six, and what does it keep? | 3/3 — Barrier | 2/3 — Testable | Time a three-step check after each knot on the disc rule at closing bias 0.6, ten seeds → grown bases with their cycle counts and a four-step reading, or a stop on its cost | Selected · awaiting go-ahead |
| 2 | The weave-heights theorem beyond six: on a patch whose every distinction off the selvage is at a cycle of six or more, does every bond holding two distinctions have at least steps + 2 members? | 2/3 — Theorem | 2/3 — Testable | Read every pair of hand-built patches with cycles of seven and eight to a stated size → a proof by the weave-heights method, or a patch that breaks it | Answered no (28 November 2026, below) |
| 3 | Systolic patterns that branch: does a ball of the literature's Ã2 building of order two, where every pair is in three knots and every distinction's link is the literature's Heawood graph, have no shortcut (R1: test the lower bound, and report excess and unbonded pairs apart)? | 2/3 — Theorem | 2/3 — Testable | Build a ball of the building, check that the law reads it faithfully, read every pair two and three steps apart → no shortcut, or the first one found | Alternative · deferred |
| 4 | Freeze the reading chosen after the run: on fresh growth, does every shortcut core use one of the three departures of the base? | 1/3 — Incremental | 3/3 — Ready | Grow seeds 10–19 at the three rules and closing biases, freeze the reading, read every three-step pair → every core covered, or the first that is not | Alternative · deferred |

1. **Payoff 3/3:** G1's question 9 asks whether a uniform local law grows what it reads as space. The free-growth law
   reads its steps exactly at two steps and leaves cycles of every count. Growth that keeps the law's own ruler exact
   at three steps would test whether the law's reading alone selects cycles of six. If it does, flatness is made by
   the law. **Concreteness 2/3:** the growth code and this study's reader exist. A knot can create a shortcut far from
   itself, so a local check needs a full reading at the end as a gate, and its cost must be timed first.
2. **Payoff 2/3:** it would extend the weave-heights theorem from cycles of six to the literature's nonpositive
   curvature, explaining why cycles of more than six never sufficed here. **Concreteness 2/3:** the weave-heights proof
   uses the flat weave's height functions, and cycles of seven break its three-class labelling. Exhaustive checks on
   small patches come first.
3. **Payoff 2/3:** it tests whether branching is harmless when no link has a cycle under six, the half of the systolic
   reading that this archive does not isolate. **Concreteness 2/3:** the building is explicit, but its balls grow fast
   and their faithfulness under the law is unchecked.
4. **Payoff 1/3:** it turns the reading chosen after the run into a frozen one. **Concreteness 3/3.**

**STOP** on classifying the three-step shortfall on this archive. P1 settles necessity on the disc rule, and the reading
chosen after the run covers every shortcut core on all three rules. What remains:
- a growth that avoids the departures (direction 1);
- a proof (direction 2);
- the branching half (direction 3);
- a frozen replication (direction 4).

**GO** on direction 1, put to the owner, who has chosen each step of this line in this session.

**Corrections:** at close, none. After referee R1: three Blocks and three Narrowings, logged in `docs/CORRECTIONS.md`
(the notice above).

**Goals:** G1 gets an "Obstruction learned" checkpoint row and a line under "Stands on". No goal changed.

**Assumptions:** A322 entered (the core reading, scaffold). It was tested two ways:
- against the second deletion order: the two orders' cores use the same departures at 194 of 194 disc shortcuts, 843
  of 919 open (with the corrected label; the frozen output reads 841) and 1,301 of 1,458 free;
- against every bond of four at the disc rule (551 bonds), where P1 held at every core.

**Scaffolds:**
- The population is the free-growth study's archive: its rules, closing biases, seeds and 80-knot cap. Fresh bases
  (seeds 50 and 51 here, 60–79 by the reviewer) agree with P1.
- The core reading is A322: the first excluded pattern, the first bond at the free and open rules, two deletion orders.
- The null: up to 30 pairs per base, seed 1000 + the base's seed, bonds sought within two steps.
- Gate (iii)'s cap: 274 of the 5,856 cores were tested only at the largest set between.
- The three-departure reading was chosen after the run; direction 4 freezes it.

**Basket:** `BOTH-LONG-20261126-001#1` (3/3, 3/3) leads this line's group, then B196 and `REDUCE-BLOCKS-20261119-001#1`
(3/3, 2/3). None was taken:
- the first belongs to the entanglement line;
- B196 asks for a decision procedure on bounded reach;
- the third reads past a wall where the largest blocks share two knots, a different object from grown bases'
  shortcuts.

**Advisor:** unavailable (the Fable usage limit; logged in the hivemind). An independent reviewer checked the design
before the freeze. It reasoned by hand on the population and computed only outside it, on 63 fresh bases and
hand-built patterns. Its two Blocks and its fixes were adopted (README, "Review before the freeze"):
- the draft P1 could not fail;
- the draft P2 was near-vacuous under the free and open rules.

## What was found

- **Gates: all four hold.**
  - (i) Plain enumeration agrees with the pooled reader on the smallest base of each rule at two and three steps.
  - (ii) All 5,856 cores are minimal.
  - (iii) No set between a shortcut's core and its distinctions' knots is a patch of the endless six-regular weave.
    274 cores were tested at the cap, and 300 of the 2,007 null cores pass as the positive control.
  - (iv) No shortcut at two steps among 31,732 pairs.
- **P1 holds** at 1,102 of 1,102 cores (194 shortcuts, 551 bonds), and at 812 of 812 without the base seen before the
  freeze.
- **P2, measured.** Shortcut cores / null cores (first bond, first order):
  - Shortcuts among three-step pairs: free 1,458 of 16,662, open 919 of 11,096, disc 194 of 14,147.
  - Disc: every shortcut core uses a cycle of fewer than six, against 119 of 718 null cores. No other departure occurs.
  - Open: the five frozen departures are used by 919 of 919 shortcut cores against 383 of 510 null cores.
  - Free: 1,316 of 1,458 against 440 of 779. The split distinction, the triple with no knot and the unfilled cycle are
    each used by 80 to 90% of shortcut cores and by 35 to 53% of null cores, a descriptive comparison only (R1).
  - Median core: 5 knots (disc), 7 (free), 9 (open).
- **After the run (not frozen).**
  - The 142 free cores outside the five each take two knots on a cycle of fewer than six around a distinction where
    the base also has a pair in three knots: 91 a cycle of four, 79 of five, 3 of three, overlapping (corrected, R1).
  - With such cycles counted, every shortcut core reading uses a departure of the base: 5,856 of 5,856 readings,
    against null cores at 376 of 779, 236 of 510 and 119 of 718.
  - Disc bases: the 19 with a distinction at a cycle of fewer than six all have shortcuts, and the 5 without have none.
    Four of those five have no distinction off the selvage.

## Intuitions (exact links, not evidence)

- **A cycle of fewer than six is positive curvature.**
  - A distinction at a cycle of k knots carries 6 − k sixths of a turn, the literature's combinatorial curvature. On
    a patch the counts in sixths of a turn sum to six times the Euler count, a selvage distinction with k knots
    counting 3 − k (the literature's combinatorial Gauss–Bonnet theorem).
  - On the literature's cone, a patch with k knots at one distinction and six at every other, r steps out lie k·r
    distinctions instead of 6r. Routes on the two sides of that distinction meet sooner than in the flat weave.
  - P1 says that every disc-rule shortcut takes two knots at positive curvature. Cycles of more than six (negative
    curvature) were present among the distinctions of 111 of the 194 shortcut cores, but no core did without a cycle
    of fewer than six.
  - Cheapest test: hand-built patches with one cycle of four or five knots in the middle and six elsewhere, every pair
    read, with direction 2's patches (cycles of seven and eight) as the control.
- **The literature's nonpositive curvature: systolic complexes.**
  - The three departures that cover every shortcut core after the run are three detectable obstructions related to
    the literature's systolic condition (Januszkiewicz and Świątkowski, "Simplicial nonpositive curvature", Publ.
    Math. IHÉS 104, 2006; corrected, R1):
    - a cycle of fewer than six around a vertex witnesses a failure of its local six-largeness;
    - three pairwise adjacent vertices with no triangle witness a failure of its flagness;
    - a nonzero GF(2) cycle class obstructs its simple connection, without being equivalent to it.
  - Branching (in the literature's terms, an edge in three or more triangles) is allowed in a systolic complex. Every
    shortcut core read here also used one of the three.
  - In a systolic complex the literature proves that balls are geodesically convex (ibid., Corollary 7.5). This gives
    no bond result. The open question is whether the no-shortcut lower bound extends to this class. Equality does not:
    the referee's ten-knot pattern in it has a pair four steps apart at bond distance six (R1).
  - What this adds: the literature's condition governs routes; here it would govern the law's own bonds.
  - Cheapest test: directions 2 and 3.

**Note, 28 November 2026 (the kept-ruler study's design, `KEPT-RULER-20261128-001`).** Direction 2 and the open question
above are answered no. A patch of ten knots, 345, 458, 4812, 5810, 81013, 81218, 81314, 81418, 121825 and 131415, has
Euler count 1 and one selvage. Its one distinction off the selvage is at a cycle of seven, and no selvage distinction
holds more than three knots. Distinctions 3 and 15 are four steps apart, and {3, 15, 8, 10, 25} is a bond of five: 30
of 32 patterns, checked over all 212 states and by the canonical checker. So their bond distance is four, below steps
plus one. The patch is in the literature's systolic class, so the no-shortcut lower bound fails there at four steps. It
first appeared in a kept-ruler pilot growth. The pre-freeze reviewer found the same patch on this study's archive, on
the disc base at closing bias 0.3, seed 3, where it gives two four-step shortcuts. Only three steps were read here, so
no claim of this record changes. Cycles of eight made no four-step shortcut in that reviewer's 25 growths and
hand-built patterns; the kept-ruler study tests this (its P2).
