# A growth that keeps its ruler at three steps does not select six: the three-step ruler kept 88 short cycles in 25 grown bases, and every recorded four-step core used a short or odd cycle

> **Referee report R1, 29 November 2026: confirmed with fixes, two Blocks; all six gates and both frozen predictions
> hold** ([the report](referee-R1/report.md)). The referee replayed every growth and reading. It extended P2 to every
> witnessing bond, excluded pattern and minimal core on this archive: all use a short or odd cycle. Read this record
> with these corrections (logged in `docs/CORRECTIONS.md`):
> - **Block: what can select six.** Hand item 5's "the ruler could select six only by refusing closings at seven or
>   more" is withdrawn. Refusing earlier proposals changes which closings become available. At closing bias 0.6,
>   seed 19, all 13 refusals closed nothing, yet the free growth keeps a cycle of seven and the kept one only a cycle
>   of five. In this sample 16 refusals would have closed at seven to ten.
> - **Block: from cores to a growth law.** "As far as four steps tell, even counts above six never make it read short,
>   so a deeper ruler could not single out six either" is withdrawn. In these growths every recorded four-step core
>   uses a short or odd cycle; the weighting of counts under a deeper ruler is open. Only one grown base has an even
>   count above six and no short or odd closed count (one cycle of eight, no shortcut in 776 four-step pairs). And a
>   no-shortcut test at every depth can admit a count above six: the knots 012, 0·j·(j+1) for j = 2 to 79 and 0·1·80
>   grow faithfully with no shortcut at any prefix and close distinction 0 at a count of 80.
> - **Narrowing: denominators.** 337 refusal events over 279 distinct candidate patterns. 25 closing-bias-and-seed
>   runs per arm grew past four knots, from 18 distinct seed numbers. Over all 40 runs per arm, the shares at six are
>   28 of 200 (14%) and 32 of 268 (12%); short cycles 148 and 199; and 16 kept and 15 free runs stopped before 80 knots.
>   Besides the 15 four-knot endings per arm, one kept growth stopped at nine.
> - **Narrowing: overlapping counts.** Of the free growths' 1,102 four-step cores, 517 use a short cycle without an odd
>   count above six, 580 use both, and 5 an odd count above six without a short cycle. 71 of the 517 also use an even
>   count above six.
> - **Narrowing: the old bond and the matching reading.** If the old four-set still passes K2 when the pair moves to
>   three steps, the old bond witnesses the new shortcut. In all five such cases here it was free before. The matching
>   reading needs a boundary convention: on the ten-knot patch, 0 of 212 states pair every knot within the patch.
> - **Not a block.** The ruler-off loop is a separate loop making census.grow's proposals and transitions. Prior-work
>   commands should be single lines, naming the review-leads, long-loop and knot-map studies too. The cumulant result
>   concerns cumulant distance on knot trees.

Epic `KEPT-RULER-20261128-001`, under G1 Space from a law, at the owner's go-ahead ("Let's do 1") on the short-cause
study's direction 1. Design, frozen predictions, review and results: [README.md](README.md); code
[keptruler.py](keptruler.py); outputs [gates.json](gates.json), [summary.json](summary.json) and `results.json.gz`. The
free-growth study's disc-rule growth at closing biases 0.6 and 0.9, seeds 0–19, with and without the ruler test (no
pair three steps apart in a bond of four). 25 closing-bias-and-seed runs per arm grew past four knots. Refereed (R1,
confirmed with fixes, two Blocks; [report](referee-R1/report.md)).

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — does keeping the ruler at three steps select cycles of six? | **Status:** Successful | No. P1 (a replication) held at 337 of 337 refusal events and P2 at 1,133 of 1,133 four-step cores, with all six gates. 20% of the kept closed distinctions are at six against 15%, pooled over the runs past four knots (14% against 12% over all 40 per arm) |
| Local direction — the three-step ruler in growth | Retire as a computation | It refuses only through cycles of fewer than six and still keeps 88 of them. Every four-step shortcut left on a kept base uses a cycle of seven or nine |
| Broader exploration — which counts the law's ruler tolerates | Known alternatives | The literature's three-colouring of triangulations and its dimer reading of not-all-equal states mark the odd counts; the weave-heights theorem is the flat case |
| Long-term goal — G1 Space from a law | Obstruction learned | The law's own reading, kept one step beyond faithfulness, does not select six. In these growths every selected four-step core uses a short or odd cycle; the weighting of counts under a deeper ruler is open (R1) |

The ruler test refuses a knot only when the pattern would then read short at three steps. In this growth every such
refusal went through a cycle of fewer than six: the short-cause study's necessity, on 337 refusal events across 279
distinct candidate patterns (R1). Refusing them
does not make the growth flat:
- 79 of the refusals would have closed a distinction, and 258 closed nothing;
- the kept bases still hold 88 distinctions at a cycle of fewer than six, against 139 under free growth;
- 5 of those have every co-knotted distinction closed, against 23.

At four steps the law reads short where the three-step ruler cannot see. Every one of the 31 four-step shortcuts left
on kept bases uses a cycle of seven or nine. Across kept and free bases, every one of the 1,133 four-step cores uses a
cycle of fewer than six or of an odd count; the referee found the same for every minimal core of every witnessing
bond. Even counts above six (eight, ten, twelve, fourteen) appear in 262 of those cores, always beside one of the
others.

Before the freeze, a ten-knot patch whose one distinction off the selvage is at a cycle of seven read short at four
steps. That answered the short-cause study's direction 2 in the negative: the no-shortcut lower bound fails on the
literature's systolic class.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The even-count bound: on a patch whose distinctions off the selvage all hold an even count of six or more knots, does every bond holding two distinctions have at least steps + 2 members? | 3/3 — Barrier | 2/3 — Testable | Read every pair of hand-built patches with cycles of eight and ten (alone, two sharing a pair, with knots at the edge) to five steps by truth table → a counterexample, or a proof attempt by the weave-heights height functions | Selected · awaiting go-ahead |
| 2 | A ruler kept at four steps in growth: does it refuse odd counts too, and what does it keep? | 3/3 — Barrier | 1/3 — Stated | Time a four-step check limited to pairs with a member near each new knot, then test it against a full reading on 20 grown bases → a check that misses nothing there, or a stop on its cost | Alternative · deferred |
| 3 | The reach of each count: at how many steps does a cycle of k (4, 5, 7, 9, 11) with six elsewhere first make the law read short? | 2/3 — Theorem | 3/3 — Ready | Hand-built patches with one distinction at a cycle of k, read to six steps → the first step count for each k, or none to six | Alternative · deferred |
| 4 | The stall: why the kept growth at closing bias 0.9, seed 9 stopped at nine knots | 1/3 — Incremental | 3/3 — Ready | Read every legal knot on its nine knots → the reason each is refused | Alternative · deferred |

1. **Payoff 3/3:** it would name a class on which the law's ruler never reads short: no positive curvature and the
   literature's three-colouring. A growth that kept its ruler at every depth would never refuse a knot that keeps the
   pattern in that class, so the ruler alone could not single out six. G1's question becomes whether anything in the
   law does, or whether it reads the whole class as space.
   **Concreteness 2/3:** the patches are small and the truth tables exact. The weave-heights proof's height functions
   need the three classes, which exist exactly at even counts, but the bound beyond six is unproved.
2. **Payoff 3/3:** the growth version of the same question. **Concreteness 1/3:** a full four-step check costs 10 to
   25 s a pattern, and a local one is not yet shown to miss nothing.
3. **Payoff 2/3:** a map of where each count first reads short. **Concreteness 3/3.**
4. **Payoff 1/3.** **Concreteness 3/3.**

**STOP** on the three-step ruler: it does not select six, and why is settled on this population. Its refusals go
through short cycles, and the 31 selected kept witnesses at four steps all use seven or nine (R1). **GO** on direction
1, put to the owner, who
has chosen each step of this line in this session.

**Corrections:** at close, none from this study. After referee R1: two Blocks and three Narrowings, logged in
`docs/CORRECTIONS.md` (the notice above). Before the freeze the study answered the short-cause study's direction 2 in the
negative, noted in that record.

**Goals:** G1 gets an "Obstruction learned" checkpoint row and a line under "Stands on". No goal changed.

**Assumptions:** A323 entered (the ruler test, scaffold): depth three, the whole pattern after each knot. It was not
yet tested against another depth or a local check (direction 2).

**Scaffolds:**
- The growth is the free-growth study's disc rule, closing biases, seeds, 80-knot cap and stall. Gate (i) reproduces
  its archive.
- The population is the disc rule only, closing biases 0.6 and 0.9, seeds 0–19. 15 of the 40 seeds closed into the
  four-knot pattern at once.
- The ruler test is A323. The core reading is A322: the first excluded pattern, one deletion order, and for a refusal
  the first shortcut found.
- The four-step reading is exact. Only its gate (iii) samples pairs.

**Basket:** `BOTH-LONG-20261126-001#1` (3/3, 3/3) leads this line's group, then B196 and `REDUCE-BLOCKS-20261119-001#1`
(3/3, 2/3). None was taken: the first belongs to the entanglement line, B196 to bounded reach, and the third to blocks
that share two knots.

**Advisor:** unavailable (claude-fable-5-2 not recognized, claude-fable-5-1 at its usage limit; logged). An independent
reviewer checked the design before the freeze and computed outside the population. Its three Blocks were adopted
(README, "Review before the freeze"):
- the drafted P2 had already failed;
- the drafted P1 could hardly fail;
- the distinction-count restore was a no-op.

## What was found

- **Gates: all six hold.** The ruler-off growth reproduces the archive (20 of 20), and the two readers agree. Kept
  bases are faithful with no three-step shortcut, every core is minimal and in no weave patch, and the truth tables
  agree.
- **P1 holds:** 337 of 337 refusals go through a cycle of fewer than six (median core 5 knots).
- **P2 holds:** 1,133 of 1,133 four-step cores use a cycle of fewer than six or of an odd count; 987 of 987 without
  the two bases read before the freeze.
  - Kept bases: 31 cores, all using a cycle of seven or nine, 12 also a short cycle.
  - Free growths: 1,102 cores. 517 use a short cycle without an odd count above six, 580 use both, and 5 an odd count
    above six without a short cycle (R1).
- **P3, measured.** Closed distinctions pooled over the 25 runs per arm that grew past four knots:
  - Kept: 140, at 4, 5, 6, 7 and 8 knots 71, 17, 28, 9 and 9; share at six 20%.
  - Free: 208, at 4, 5, 6, 7 and 8 knots 93, 46, 32, 22 and 5; share at six 15%.
  - Short cycles kept 88 against 139, with 5 against 23 having every co-knotted distinction closed.
- **P4, measured.**
  - Three-step shortcuts: 0 on kept bases, 311 on free growths.
  - Four-step shortcuts: 31 of 16,616 pairs on kept bases, 1,102 of 16,577 on free growths.
  - The three kept bases with no short cycle have no four-step shortcut.
  - One kept growth stuck at nine knots (closing bias 0.9, seed 9).

## Intuitions (exact links, not evidence)

- **The literature's three-colouring of triangulations.**
  - A triangulated disc's vertices can be given three classes, every triangle holding one of each, exactly when every
    vertex off the boundary has an even degree (the literature's result for discs, after Heawood's theorem for
    triangulations of the sphere). In the program's words: a patch has such classes exactly when every distinction off
    the selvage holds an even count of knots.
  - The weave-heights proof reads the law's states as height functions through those classes.
  - P2 says that every recorded four-step shortfall used a count under six, which is the short-cause study's
    positive curvature, or an odd count, which breaks the classes. An even count of six or more breaks neither, and on
    these bases none was used alone.
  - Cheapest test: direction 1.
- **Not-all-equal states as the literature's dimer coverings.**
  - Under not-all-equal, each knot's three values hold exactly one equal pair. Where every pair lies in two knots,
    the equal pairs choose one shared pair per knot: a perfect matching of the dual pattern, knots joined through
    shared pairs. This is the literature's mapping of the triangular Ising antiferromagnet's ground states to dimers
    and heights (Blöte and Hilhorst, 1982).
  - A distinction with k knots becomes a dual cycle of length k. On a simply connected patch the knots take two
    alternating classes across shared pairs exactly when every closed count is even (R1). The usual two-class dimer
    height construction needs that, with a convention for the selvage.
  - So the odd counts are where the height reading of the law's states cannot be drawn.
  - What this adds: the same parity, read off the law's own states.
  - Cheapest test: on the ten-knot patch, check that the usual two-class dimer height construction lacks its required
    two-colouring there. The referee found that 0 of its 212 states pair every knot within the patch.
