# Towers joined by knots on their held tops — what stands

`TOWERS-JOINED-20261203-001`. An exploratory study, not frozen; outputs in `out/`. **Refereed**
([referee-R1/report.md](referee-R1/report.md)): confirmed with fixes, no Block; the narrowings are folded in below
(3 December 2026, `docs/CORRECTIONS.md`), and the referee ran both of the advisor's unrun predictions, which held:
**with plain distinctions at the upper A and B slots, a second held level carries every law beneath** (360 of 360
pattern laws needed for each held upper C top; one knot on three such tops needs 1,080 of 1,080), and the interleaved
upper holding removes the 72-law cost at 27 towers (972 of 972). The advisor's
direction 1 after `HOLD-STRICT-20261203-001`, on the coordinator's go-ahead: three P6^2 with their C tops held through
their own pairs, joined by one knot on the held readings, need all 108 tower laws; does that layer carry a layer above
it with every law beneath needed?

**Answer.** Yes for one more layer. Nine P6^2, each C top held through its own pairs (19 births each), joined by a P6
pattern of six knots on the nine held tops: every birth passes the registered gate (every prefix read), the upper top is
bound, and every one of the 324 tower laws and all 6 upper laws are needed for it; the three towers read keep their 36
laws needed at their own tops; the only spare outside knots are the 81 anchors the gate forces. The same with S6 as the
upper pattern. With 27 P6^2 joined by a P6^2 pattern of 36 knots, the upper top is bound with all 972 tower laws and all
36 upper laws needed (the towers with their holdings through the gate, then every one of the 55 upper prefixes).

**But "every law beneath" does not pass a second held level in the first design** (the advisor, from a stored row): holding
the upper C top the same way (19 births through the upper pairs, output O) needs all 36 upper laws but only the 324 laws
of the nine towers beneath the upper C slots, since a tower beneath an upper A or B slot meets the upper stage only at its
output; so a knot on three such O would need at most 3 × 360 of the 3 × 1,008 laws beneath. The upper holding also costs
the upper top the laws of the towers at upper slots 9 and 14 (900 of 972 needed). The advisor's repair, run by the referee: plain
distinctions at the upper A and B slots, so that each held level is nine towers, every law beneath O needed, by
induction at any depth: **run by the referee and confirmed** (360 of 360 pattern laws needed for O per assembly, 1,080 of
1,080 for one knot on three held upper C tops, every birth legal under one-held-distinction births; the iteration to
every finite depth argued and witnessed, not run past 81 towers).

**Plainly:** the upper layer is the same pattern written again on held tops (in A347's terms a copy), but it is not the
substituted tower: it sits on one output per tower, so every word the upper pattern allows extends (P6 and S6 above allow
126 and 130 output words with the same deletion counts), while substitution shares whole blocks (narrowed after the
referee). Nothing in the rows is lacking in P6^(h+1), where an upper law also needs every law beneath; what differs is
that these towers share no distinction and that only one of each tower's three tops, C, is read upward (by this construction; A and B tops were not tried through the tower). The upper pattern's C top can be held
only from its second layer. S6 towers fail with this recipe: it holds C[00] in every pair's words, so the output is
refused at the 14th birth (a bond of another shape on (A[00], C[00], o)) and tied to C[00] at the 19th; holdings with
fresh pairs in the lists are not excluded. And it is built: the 19 births as the first births have a chance of about
10^−85 to 10^−62 in the written order under W_one(b) and W_pair(b), and in 4,000 sampled stages with 40 outside births each
no new distinction holds either sign of any of the twelve readings tested (at most 3 of the 19 knots for one output; the
four weightings reuse one set of seeds, and a planted 40-birth stage holding C passes, so the sample has little power at
the recipe's scale).

## The stages (`joined.py`, `spare27.py`, `prefix27.py`, computed)

| Stage | Towers | Outside knots | Gate | Upper top bound | Tower laws needed at the upper top | Upper laws needed | Outside knots needed | Each tower at its own top |
| --- | ---: | ---: | --- | --- | --- | --- | --- | --- |
| Three P6^2, one knot (HOLD-STRICT) | 3 | 58 | every prefix | yes | 108 of 108 | 1 of 1 | 31 (27 anchors spare) | 36 of 36 |
| Nine P6^2 under P6 | 9 | 177 | every prefix | yes (not without the upper laws) | 324 of 324 | 6 of 6 | 96 of 177 (81 anchors spare) | 36 of 36 |
| 27 P6^2 under P6^2, no upper holding | 27 | 549 | towers with holdings; every upper prefix | yes | 972 of 972 | 36 of 36 (follows from the row below) | — | 36 of 36 (towers 0 to 2 read) |
| 27 P6^2 under P6^2, upper C top held (19 more births) | 27 | 568 | towers with holdings; every upper prefix | yes | 900 of 972 (towers at upper slots 9 and 14 spare) | 36 of 36 | — | 36 of 36 |
| Nine S6^2 under P6 | 9 | — | refused: the recipe's 14th birth makes (A[00], C[00], o) a bond of another shape; the whole holding ties o to C[00] | — | — | — | — | — |
| Nine P6^2 under S6 (the other upper pattern) | 9 | 177 | every prefix | yes (not without the upper laws) | 324 of 324 | 6 of 6 | 96 of 177 (81 anchors spare) | 36 of 36 |

- **The upper holding at 27.** The held output O equals the upper C top (computed from the towers' readings) in every
  state; removing any of the 36 upper laws or any of the 324 laws of the nine towers in the upper C group breaks it, and
  no other law can (a tower beneath an upper A or B slot meets the upper stage only at its output). Its chains on the
  outputs of the upper A and B towers were said to make the C tops of the towers at upper slots 9 and 14 forced by the
  rest... (withdrawn as a mechanism, the advisor's counterexample: two states differing only at slot 9); rather, no
  state lets either tower alone decide the upper top, so each tower's 36 laws are spare there alone, while all 1,296
  choices of one law from each together release the bound (the referee): the same kind of cost the written
  chains carried inside one tower (HOLD-STRICT), which the referee's interleaved lists avoided; the advisor predicts the
  interleaved lists remove it here too (about 103 births), not run.
- **Why nine cannot be held further.** The upper pattern at nine towers is P6 itself; its C top is the majority of
  three held outputs, two of which share an allowed C word of an upper pair, so the first gadget knot is refused
  (checked).

## How often (`chance.py`, `budget.py`)

The 19 births beside P6^2, each birth's chance exact (a proposal repeating a distinction or knot drawn again; one the
gate refuses never a birth):

| Weighting | log10 chance of the prescribed next 19 accepted births, written order | log10 of 18! times it (a scale; at W_one(0.3) the all-order chance is at least 1.0845 × 18! times the written order's, the referee) | Each birth after the first |
| --- | ---: | ---: | --- |
| W_one(0.3) | −85.0 | −69.1 | about 2.7 × 10⁻⁵ |
| W_one(0.6) | −72.7 | −56.9 | about 1.3 × 10⁻⁴ |
| W_pair(0.3) | −69.0 | −53.2 | 1.3 to 2.5 × 10⁻⁴ |
| W_pair(0.6) | −62.3 | −46.5 | 3 to 6 × 10⁻⁴ |

Sampled with a budget that can contain the holding (`budget.py`, `out/budget_*.jsonl`): beside P6^2, 40 outside births
one at a time through the gate, 1,000 stages for each of W_one(0.3), W_one(0.6), W_pair(0.3), W_pair(0.6), seeds
20261204000 onward. Read exactly on every stage: no new distinction equals any of the twelve readings of layers 1 and 2
or its opposite (0 of 4,000); the most of the 19 holding knots present for one output is 3 (2 stages), 2 (93), 1 (2,595),
0 (1,310). The table is one recipe as the next 19 births; a 40-birth stage has many placements and other lists, so it
gives no number of runs, and no bound over intervening histories was computed (the advisor's 10^−41 withdrawn).

## About the model or about a scaffold

| Result | Scaffold | Tested under another choice | About |
| --- | --- | --- | --- |
| A layer of knots on held tops needs every law beneath | the upper pattern P6; three, nine, 27 towers | the upper pattern S6 at nine: the same; 3, 9, 27 towers | the holding through the towers' pairs |
| The upper C top held at 27 costs two towers | the written chain lists of the upper holding | not varied (the referee's interleaved lists avoided the cost inside one tower) | the written lists |
| S6 towers fail | the 19-birth construction | — | the construction on S6's cubes |
| Built | W_one(b), W_pair(b) | both, two b, 40 outside births sampled | the weighting |

## Prior work in the program

`HOLD-STRICT-20261203-001` (three towers, 108 of 108; the referee's 502-birth crossing), `HELD-READING-20261203-001` and
its referee (the 19-birth holding through a tower's own pairs, `proof_check.py`), `TOWER-AMONG-20261203-001` (Lemma T).

Notes from the advisor's check: the first law on each upper row has no held pair, so 3 of 6 (nine towers) and 9 of 36
(27 towers) upper births are legal under A342's one-held-distinction rule, not the registered held-pair rule; a growth
law that lays knots lays only the forced anchors (a laid knot restricts nothing), so every knot binding towers together
is a drawn birth; under W_one(0.6) a first join of three of nine held tops has chance 1/88,200 per proposal and
4/340,051 per accepted birth (the referee); all 84 first triples of outputs pass the gate, with one-held support and no
held-pair support.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — towers joined by knots on held tops | **Status:** Successful (refereed, with the referee's runs) | One layer up across 9 and 27 towers needs every law beneath; with plain upper A and B slots a second held level does too (1,080 of 1,080) |
| Local direction — recursion by held tops | Continue | Plain upper A and B slots carry every law beneath at each held level (argued at every finite depth, run to two); what selects the upper pattern is open |
| Broader exploration — growth laws for towers (G18) | Known alternatives | Upper births use one held distinction; laying supplies nothing that binds |
| Long-term goal — G18 and the recursion rung (A339, A347) | Capability gained | Held levels above held towers, each needing every law beneath, built; the pattern is written each time and the law supplies none of it |

**Next step:** Research directions — selected: #1

The directions are the advisor's (at extra-high effort, at the close), with my checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Held towers as the supplied start, the law's own births above them | 2/3 — likely confirms the reduction; 3 only if a knot above held samples arises | 3/3 | Three held towers: every proposal holding two or three outputs at the first birth, kept or refused, and its need beneath → classed | Selected · awaiting go-ahead |
| 2 | Composition: three assemblies of nine towers with plain upper A and B slots, one knot on the three O | 2/3 — restates the recursion as a C chain | 3/3 | Build and read needs → one reading | Alternative · awaiting go-ahead |
| 3 | Can an A or B top be held through the tower, or does some pattern lend all three tops? | 2/3 — likely no for P6 | 2/3 | A holding failing on one law's removal, or an obstruction | Alternative · deferred |
| 4 | Role-order census, then interleaved lists at 27 | 1/3 | 3/3 | Census → 972 of 972 or the least spare | Alternative · deferred |
| 5 | S6 with interleaved lists; the tie criterion on T7, C7, F5 | 1/3 | 3/3 | Class each | Alternative · deferred |
| 6 | Leftovers (all 27 towers' own tops, lists of four) | 1/3 | 3/3 | Read them | Alternative · deferred |

- Checked here: the S6 refusal at birth 14 (a bond of another shape on (A[00], C[00], o)) and the tie at 19, as the
  advisor predicted; the 27-tower upper prefixes (none refused), as predicted.
- Checked by the referee: the interleaved lists (972 of 972 at the upper top, 103 births, 116 with held-pair support), the plain upper A and B slots (360 of 360, 1,080 of 1,080), the joining chance (1/88,200 per proposal); the best of 512 role choices on the written lists keeps 26 towers.
- The advisor recommends #1 with #2 as its proof half, and I agree; the coordinator asked to stop at 27 towers.

**Corrections:** one logged during the study (the 16-knot samples could not contain the 19 births; HELD-READING and
HOLD-STRICT reworded).
**Goals:** G18 checkpoint row.
**Assumptions:** A360 entered for this study's written choices (scaffold).
**Scaffolds:** the holding recipe and its lists, the upper pattern (P6, S6), the slots read (C only), the number of
towers; none is expected to stay in the model.
