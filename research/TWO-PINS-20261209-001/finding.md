# Two kinds laid in a row always give "two pins force a parity" on seven names; natively the seven-name layer is not seen, but three six-name sets of its form occur under pins that share a name, none of them two kinds in a row

**Built: two least stages of the five-name kind laid in a row always give a seven-name implied knot, "a = b and x = y force x′ ⊕ y′ ⊕ z′".** The second stage is laid through its own pinned pair onto a held pair of the first. All 512 such layings that use a pair the first stage holds are admitted write by write. Each gives exactly 112 of 128 words on the seven names, every six-name part free. The seven names are full again when either stage is deleted. This holds for:
- every combination of the three signed classes (9 class pairs);
- both layings: the second stage's pin on one pinned name and one triple name of the first, or on two triple names;
- both orientations;
- 80 of 80 plants on grown stages of law A and the walk law.

An implied knot is a set the stage constrains as a whole with every part free. Computed, refereed (confirmed with fixes; the referee recomputed all 512 builds, 12 plants and the native census with its own code). [Instrument](instrument.md) · [Analysis](analysis.json) · [Build](build.py) · [Plant](plant.py) · [Census](two_native.py) · [Deviation](deviation.md) · [Referee](referee-R1/report.md)

**Native: the layer's three-condition form occurs, rarely, only in a six-name shape, and not as two kinds in a row.** On the 16 stored histories at read 200 (pins on names 0 to 99):
- **The seven-name layer is not seen on the pins read.** No two-pin parity is a seven-name implied knot under disjoint pins seeded from the native kinds, or in the uniform control. The referee confirmed this exhaustively on 418 pin pairs over five histories.
- **Under two pins that share a name, three six-name sets of the same form occur, all under law A** (the referee's exact search):
  - {2, 5, 9, 29, 38, 59} on seed 0: 2 = 59 and 2 ≠ 9 force 2 ⊕ 5 ⊕ 29 ⊕ 38;
  - {3, 12, 25, 31, 52, 58} on seed 0: 12 = 58 and 3 = 12 force 3 ⊕ 25 ⊕ 31 ⊕ 52;
  - {12, 17, 37, 39, 114, 134} on seed 2: 37 ≠ 39 and 12 = 39 force 12 ⊕ 17 ⊕ 114 ⊕ 134.

  Each misses 8 of 64 words with every five-name part free, and its missed words are exactly the three conditions. The shared arm was searched in full on seeds 0, 8, 10 and 16 and the walk law, and in part on seeds 2 and 6 (seed 15 not), so there may be more.
- **None of them is two kinds in a row.** For each, every addition of one or two names among its knot neighbours was tried, and no two kinds of the five-name kind cover it through a middle name; no pair of the native kinds covers it either. On {2, 5, 9, 29, 38, 59} about 20 names are tied to 2 under both pins, so the parity comes through a long chain. This is the instrument's "genuinely new" case, read within that search's scope.
- **The record holds three relatives** (the kinds study's "check" sets, one on law-A seed 9 at read 300). Each also has three conditions of widths 2, 2 and 4, but under disjoint pins, with the parity through one name of each pin.
- **The 8 places where two native kinds lie in a row** read only 40 to 76 words on their seven names, so the stage around them constrains those names further.

B394's layer, two pins forcing names, is common by contrast. Its pair of units "a = b and c = d force x = y = 1 − a" occurs on all 10 histories that hold a kind: at least 176 seeded pin pairs, at least 83 of them with B394's carrier knot. These counts are lower bounds, since the census labels only one fact per dimension. It occurs once in the control.

## What the layer is

**About the model, about the build, and logic.**
- **Logic.** The 112 words, the free parts and the signs follow from the build. The second stage shares only two names with the first, so the names of both kinds allow exactly the join of the two kinds' words; this was checked on all 512. Eliminating the middle name leaves three conditions, each at one value. Deleting either stage leaves a part of one kind, so the seven names are full. None of this needs the gate; it holds for any two relations sharing two names (the advisor's derivation).
- **About the model.** The archived gate admits the laying: every admitted case passed the incidence test, and the 6 held pairs that fail it are refused at the first write (the refusal control). Which least stages hold the pairs a laying needs is also about the model:
  - all 32 eq_same 10-name stages hold their pinned pair, and the 10 with a pair-rule order attach through it;
  - no fewest-knot ordered eq_opp or neq stage holds it (two 13-knot eq_opp stages with no order do);
  - 6 of the 7,197 neq 11-name stages hold (0, 1), and five of them attach through it (the referee's count).
- **About the build.** The choice of stages, pair, orientation and the second stage's order (the referee laid three other orders on 72 builds) changes only the signs; all eight sign patterns occur. The law changes nothing in the build: admission depends on faithfulness and incidence alone, and the plants pass on both laws' stages. Every built stage is attachable on some pair, so by the refereed recurrence theorem, under the walk law on a history that does not stall, it is written again and again almost surely; at each completion its seven names read 112. Possible under the walk law, but not seen at read 200. The laying itself is a scaffold (A484).

**A new rule one level up, or the same fact moved?** Neither, on the evidence (the advisor's reading, checked here).
- **It is not the same fact moved.** The knot lift's six names lost whatever the base lost. Here deleting either stage empties the layer, and the layer has three conditions where the kind (and a knot, and the lift) has two.
- **It is not a new rule either.** It is one resolution step: the join of two facts with the shared name left out. Three conditions is also the form of two knots in a row (the one-pair four-name set) and of the two-pin units above. The layer is that form with a three-name parity in place of one name.
- **By A347's first arm it counts as a level,** as two knots in a row do: its reading differs from the kind's after every renaming and sign choice, and it passes the owner's further test (every missed word minimal, more names than the kind). Its second arm, a binding that joins two separately grown parts, is unresolved: the two stages are supplied least stages with no certified histories, and no history meets a least stage.
- **What would be new:** a native set of this form with no middle name. The three native six-name sets are that case, within the referee's search scope (one or two added names among knot neighbours): each is a fact one layer above the kind that is not two kinds in a row. Whether they have a middle name further away, and what their closed causes are, is open.

## Part 1: built

| Laying | Choices with a held pair | Admitted | 112 words, every six-name part free | Full with either stage deleted | Words equal the join | Whole stage attachable |
|---|---:|---:|---:|---:|---:|---:|
| Pin-triple (the middle name in the first's triple) | 368 | 368 | 368 | 368 | 368 | 368 |
| Triple-triple | 144 | 144 | 144 | 144 | 144 | 144 |
| Refusal control (pair failing incidence) | 6 | 0 (all refused at the first write) | — | — | — | — |

- **The stages.** First stages: eq_same 6, 9 and 20; eq_opp 1241, 1467 and 2262; neq 4468 and 7131. Second stages: eq_same 6, 9 and 20; eq_opp 162, 171 and 237; neq 3642 and 6409. Of the 1,152 choices (8 × 8 × 9 × 2), 512 use a pair the first stage holds and 640 do not; 6 more rows are the refusal control.
- **Sign patterns** (pin-triple; a ⊕ b = s₁, x ⊕ y = s₂, x′ ⊕ y′ ⊕ z′ ⊕ a = c missed): all eight occur, 16 to 90 times each.
- **Part 1b.** Four built stages, each planted on five held pairs of stored stages at 300 births (law A seeds 0 and 2, walk-law seeds 1 and 3): 80 of 80 admitted, each reading 112 words with every part free.

## Part 2: native

| | Law A (8 histories, 212 native sets) | Walk law (8 histories, 7 native sets) |
|---|---:|---:|
| Kinds in a row (two native sets, the second's pinned pair through the first's middle name) | 8 rows (plus 2 overlapping) | 0 |
| … reading 112 words, every part free | 0 (40 to 76 words) | — |
| Seeded pin pairs; with new two-pin dimensions | 726; 726 | 36; 36 |
| Seeded two-pin parities: implied knots / not | 0 / 937 | 0 / 13 |
| Seeded ties of a free name to a pinned name (either value): five-name implied knots / not | 7,785 / 9,594 | 281 / 459 |
| Seeded B394-type pairs (two units at 1 − a under two equal pins); with a carrier knot (lower bounds) | at least 164; 76 | at least 12; 7 |
| Control pin pairs; with new dimensions | 480; 143 | 480; 59 |
| Control two-pin parities that are implied knots | 0 | 0 |
| Control B394-type pairs | 0 | 1 (no carrier) |

- **What is counted.** The forced spaces under each pin and under both are computed exactly. A two-pin fact is a dimension of the two-pin space above the span of the single-pin spaces, labelled by its least-weight tie or four-name parity. 31 seeded dimensions (law A) and 20 in the control have no label of weight 2 or 4 and are counted as unlabelled (wider).
- **The 8 rows of kinds in a row** are the advisor's count before the run: law A seeds 0, 2, 6 and 8 with 4, 1, 2 and 1 rows, and two more dropped because the two sets share a further name.
- **Scope.** The frozen reader read a parity through a pinned name's class on a set holding a tie, so it could not certify a "none" ([deviation](deviation.md)). The referee re-read 46 such labels with the pinned name substituted: none is an implied knot, so the disjoint-pin result stands. Pins sharing a name were not read by the frozen census (Part 2b and the referee did).

## The advisor's predictions, frozen before the run

| Prediction | Credence | Outcome |
|---|---:|---|
| Kinds in a row: 8 rows under law A (4, 1, 2, 1), none under the walk law, 2 dropped for a shared name | 0.9 | holds |
| Every kinds-in-a-row row reads at most 112 | 0.99 | holds |
| A_s0's two rows with first set {5, 9, 12, 15, 78} and A_s8's row read at most 104, not implied knots | 0.85 | holds (62, 76, 60) |
| At least one of the other five rows reads exactly 112 with every part free | 0.55 | fails (40, 44, 66, 52, 54) |
| All five do | 0.07 | did not occur, as predicted |
| A seeded two-pin parity that is an implied knot, law A | 0.6 | fails as frozen (none with the second pin inside the triple); with pins sharing a name, three six-name sets (the referee) |
| The same, walk law | 0.1 | none |
| None in the control on all 16 histories | 0.9 | holds |
| Control pin pairs with new dimensions between 6 and 24 of 60, on 13 of 16 histories | 0.7 | fails (12 of 16) |
| Seeded units that are implied knots: between 0.35 and 0.8 of seeded units | 0.7 | holds (0.45) |
| A seeded B394-type pair on 8 of the 10 histories holding a kind | 0.8 | holds (10 of 10) |
| A B394-type pair in the control on at most 2 of 16 histories | 0.75 | holds (1) |
| Every seeded implied-knot parity has a middle name | 0.85 | fails on the six-name sets: none of the three has a middle name within one or two added neighbours (the referee) |

The rows for Part 1, its refusal control, Part 1b and the neq second stages were seen before the freeze (all hold) and are left out.

## Scaffolds

- **The laying of two least stages in a row** (A484, new). The model is expected to replace it with native composition; natively the form arose instead without a middle name, under pins sharing a name.
- **The choice of least stages, pair and orientation.** Varied: it changes only the signs.
- **The plants' bases and pairs** (seed 1). They pass on both laws.
- **The native pin pairs:** seeded from the native kinds, and a uniform control of 60 per history (seed 1), at read 200 on names 0 to 99. The frozen reader's choice of representatives was a scaffold that hid the facts; Part 2b replaces it.

## Not shown

- A two-pin parity under pins other than these, or at other reads; the shared-pin arm on law-A seed 15, and fully on seeds 2 and 6.
- The closed causes of the three native six-name sets, and a middle name further than two names away.
- Why the 8 native rows of kinds in a row are over-constrained (which further knots tie their seven names).
- How long the built layer keeps its 112 words as a history grows around it.

## Part 2b: the mended census (after the run), and what the referee found in it

The mended reader ([two_native2.py](two_native2.py)) represents each tie class by a pinned name, re-reads each parity with its names swapped one at a time for class-mates, adds second pins sharing a name, and reads the dropped rows. It found 4 readings on law-A seed 0 under shared pins. The referee's review:
- **Double counting.** Those 4 are two sets each counted twice: under P₁ = (a, b), the second pins (a, q) and (b, q) are one constraint.
- **One is not of the form.** {6, 22, 29, 39, 44, 53} reads 54 of 64 words; it is an implied knot, but its missed words are not three conditions.
- **Two sets missed.** {3, 12, 25, 31, 52, 58} on seed 0 and {12, 17, 37, 39, 114, 134} on seed 2. Part 2b keeps one labelled parity per new dimension and swaps one name at a time, so a parity that differs from its label by a single-pin fact is never read.

The three sets in this finding's opening are the referee's exact search: every forced four-name parity, filtered by an exact condition count. Part 2b's counts are kept in `out/native2_*.json` as run, and are superseded.

**Cost.** About one minute of wall time on 12 processes for the frozen run, and two minutes for Part 2b.
