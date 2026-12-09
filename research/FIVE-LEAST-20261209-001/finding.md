# The five-name parity kind has a growable, attachable stage on 10 names; law A forms the kind by birth 60 in about one growing history in 400, in none of them through a least stage

**The least faithful stage holding the five-name parity kind has 10 names and 13 knots, and the pair rule can grow it from one knot, one write at a time.** The kind: a sign of one pair forces the exclusive-or of three other names, every part free ("a = b forces x ⊕ y ⊕ z"). In its class "a = b forces x ⊕ y ⊕ z = a" (eq_same), the least stages are on 10 names. The fewest-knot ones that the pair rule can grow have 13 knots (the start knot and 12 writes; six stages under the symmetry clauses, three up to renaming), and each is attachable on every pair it holds. So under the walk law, on a history that does not stall, the stage's knots are written again and again almost surely (the refereed recurrence theorem), and at each completion its five names read the kind; whether later knots keep it is not covered. The other two classes need 11 names, where the fewest knots with an order is 14; whether a 12-name stage with 13 knots has an order is open. No stage holds the kind on fewer names; this was checked with and without the symmetry clauses, and again by the referee's own code. Computed, refereed (confirmed with fixes). [Instrument](instrument.md) · [Deviation](deviation.md) · [Analysis](analysis.json) · [Post-run checks](post_checks.json) · [Least inside](least_inside.json) · [Referee](referee-R1/report.md)

**A run sees the kind early, but not through a least stage.** Of 5,544 law-A histories that did not stall:
- 14 hold the kind at the birth-60 read (about 25 names; one in 235 to one in 720, two-sided 95%), 1 at the birth-40 read, and none at birth 20;
- none of their 30 sets is held by a least stage inside its history. This was checked exactly: no stage induced on 10 names (eq_same) or 11 (the other classes) around the set misses its 8 words. The referee searched every induced stage up to 12 names: no set has a cause on 11 names or fewer, one has a least cause of exactly 12 and the other 29 need at least 13.

The walk law showed none in its first 2,000 seeds (1,171 growing, 310 of them unread at birth 60; the sample was cut). At law A's rate, none in 861 has a chance of about 0.11, so this zero does not separate the laws. The native census's 219 sets on the 16 stored histories first complete at births 118 to 299 under law A.

## Leg 1: the least stages (exact)

| Class | Least names | Stages there (under the symmetry clauses) | Fewest knots | With a pair-rule order | Fewest ordered knots | Fewest-knot ordered stages, attachable |
|---|---:|---:|---:|---:|---:|---|
| eq_same: a = b forces x ⊕ y ⊕ z = a | 10 | 32 (16 up to renaming; 23,040 labelled) | 11 | 10 (5 up to renaming) | 13 | 6 (3 up to renaming), each on every held pair |
| eq_opp: a = b forces x ⊕ y ⊕ z = ¬a | 11 | 7,040 (2,471 up to renaming) | 13 | 5,862 (2,035) | 14 | 19 (6 up to renaming), each on some pair; 6 (2) on every held pair |
| neq: a ≠ b forces x ⊕ y ⊕ z = a | 11 | 7,197 (3,549 up to renaming) | 13 | 6,182 (3,070) | 14 | 7 (6 up to renaming), each on every held pair |

Counts "under the symmetry clauses" are of the stages the lex-leader clauses keep, which is neither a count of labelled stages nor of stages up to renaming; the counts up to renaming are the referee's.

- **The nulls.** No stage on 9 names or fewer holds eq_same, and none on 10 or fewer holds eq_opp or neq. All three cells were solved again with no symmetry clauses, with the same answer.
- **The symmetry check.** On 10 names with no clauses, eq_same gives 23,040 labelled stages. These are exactly the images of the 32 stages found with the clauses, under the renamings of the outside names and the 12 renamings of the five that keep the class.
- **The controls.** The closure study's 14-name stage and a 14-name stage built by hand each satisfy the encoding of their own class only, with their knots fixed. Every allowed word of each class lies next to a missed word, so "exactly 24 words" is the kind with every four-name part free. The reader finds the kind on the least stages, and on the neq stage with the pair's names swapped.
- **Why most stages have no order.** All 22 unordered eq_same stages on 10 names have a knot that shares no pair with the rest, so no order can reach it. On 11 names the unordered stages fall into pieces that share no pair (a lone knot on 908 of 1,178 eq_opp, 739 of 1,015 neq and 3,884 of 4,798 eq_same stages; pieces of several knots on the rest), except 4 neq and 6 eq_same stages that are joined and on which the gate refuses every order.
- **No fixed parity.** The whole stage forces no exclusive-or on all 32 eq_same stages. On 11 names, 11 eq_opp stages (7 of them a space of dimension 3), 232 neq stages and 98 of the 10,000 eq_same stages read force one.
- **Held is not attachable.** 13 of the 19 fewest-knot ordered eq_opp stages are attachable on all but three of their held pairs.
- **Second sets.** Two of the 32 eq_same stages (6 and 28) hold a second set of the kind besides {0, 1, 2, 3, 4}.
- **Past the least size.** eq_same on 11 names (cut at 10,000 stages): 5,202 ordered, fewest ordered knots again 13; the referee enumerated every 11-name eq_same stage with at most 12 knots and every name used (894, 77 up to renaming) and none has an order, so 13 is the fewest there. On 12 names both cells were cut at their caps and their orders were not run (deviation). The fewest knots in the capped part was 16, but that is where the enumeration stopped: the referee found a 12-name eq_opp stage using every name with 13 knots (unordered, in pieces), so an ordered 12-name stage with 13 knots or fewer is not ruled out.

**What the least stage is made of** (post-run checks).
- All 32 eq_same stages on 10 names read {2, 3, 4, 9} with exactly four words missing: 2 ≠ 9 together with 3 ≠ 4. That is half of a four-name parity, held with no pin.
- The pin a = b fixes name 9 through the knot (0, 1, 9), and the rest supplies the other half.
- On the neq 11-name stages, some pair of other names is knotted with both 0 and 1 on 7,182 of 7,197, so the pinned pair fails the incidence test there. The pair (0, 1) is held on 2,412 of 7,040 eq_opp stages.
- **How the least stage compares with what came before.** The four-name full parity class needs a 12-name stage that fixes a parity. This kind needs 10 names and fixes none: it is a parity that holds only under a sign of one pair. Every least eq_same stage holds the knot (0, 1, 9), and the pin acts through it; on eq_opp, 4,628 of the 7,040 stages hold no knot on the pinned pair at all. It is not a knot's fact carried either (the referee's reading): with dᵢ = xᵢ ⊕ a, the lift's six names miss the words whose three distinctions are all equal, which rules out 2 of the 8 patterns of (d₁, d₂, d₃); here, given the sign, d₁ ⊕ d₂ ⊕ d₃ is fixed, which rules out 4 of 8.
- **Known mathematics** (the literature's, from the referee's memory and a search; the co-clone entry not checked in the paper's table). Every relation closed under the global flip is definable from not-all-equal with names quantified away (Post's lattice, the co-clone IN₂; Böhler, Reith, Schnoor and Vollmer, "Bases for Boolean co-clones", 2005). So some stage whose five names read the kind exists classically. What this adds is faithfulness, the least size, an order the pair rule can grow, and attachability.

## Leg 2: the native sets, by class and birth

| | Law A | Walk law |
|---|---|---|
| Sets (of 219) | 212: 90 neq, 62 eq_same, 60 eq_opp | 7: 4 eq_same, 3 eq_opp |
| By pinned parity (history, pin, class) | 25 eq_same, 21 eq_opp, 11 neq | 4 eq_same, 3 eq_opp |
| First completing birth by history | 118 to 299 (7 of 8 histories) | 180, 363, 479 (3 of 8) |
| Earliest set | birth 118, eq_same, {2, 8, 9, 12, 23} on seed 0 (52 names then) | birth 180, eq_same, on seed 9 |

- **First births by class:** eq_same at 118, eq_opp at 150, neq at 230.
- These are sets still of the kind at read 200, with the pinned pair among names 0 to 99. A set that had the kind earlier and lost it is not counted, so first births are upper bounds.

## Leg 3: a rate a run could see

| Law, read | Growing histories read | With the kind | Other candidates | One-sided 95% bound |
|---|---:|---:|---:|---:|
| Law A, birth 20 | 5,544 | 0 | 270,519 | 5.4 × 10⁻⁴ |
| Law A, birth 40 | 5,544 | 1 | 1,014,100 | 8.6 × 10⁻⁴ |
| Law A, birth 60 | 5,529 (15 unread) | 14 | 2,030,378 | 4.0 × 10⁻³ |
| Walk law, birth 20 | 1,171 | 0 | 53,353 | 2.6 × 10⁻³ |
| Walk law, birth 40 | 1,171 | 0 | 192,277 | 2.6 × 10⁻³ |
| Walk law, birth 60 | 861 (310 unread) | 0 | 320,566 | 3.5 × 10⁻³ |

- **The samples.** Law A: 10,000 histories, of which 4,456 stalled. Walk law: 2,000 histories (829 stalled), a prefix of the frozen 10,000 seeds. Seeds 3,002,000 to 3,009,999 were **not run**. Every stalled history the referee regrew stopped after 3 births on 4 names, so the stalled rows carry no information and are left out of the table.
- **"Unread"** means the state list passed 10⁶ after some write up to that read (the rule is sticky); the walk law's read histories at birth 60 are those with the fewest states. The referee read 30 of the 33 unread walk-law histories in its 200 with up to 6 × 10⁶ states: none holds the kind.
- **Names at the birth-60 read:** about 25 under law A (15 to 36; the 14 histories with the kind have 24 to 32), about 31 under the walk law.
- **The bounds** are exact (Clopper–Pearson); `analysis.json` gives Wilson bounds for the nonzero rows (8.1 × 10⁻⁴ and 3.9 × 10⁻³). Its `sets_per_100_births` divides by the histories that hold a set only; over all census histories the native rate is 4.85 sets per 100 births under law A and 0.177 under the walk law (the referee's).
- **The reads** are at births 20, 40 and 60 only, so a set formed and lost between reads is not seen.
- **"Other candidates"** are sets on which a pinned sign forces a three-name exclusive-or but some part is not free.
- **The 14 law-A histories.**
  - Classes, by history: 8 hold an eq_same set, 4 an eq_opp set (one holds both) and 3 hold neq sets. By set, neq is commonest (18 of 30, 16 of them on one pair of one history).
  - **No least stage inside.** For each of the 30 sets, every stage induced on 10 names (eq_same) or 11 names (eq_opp, neq) around it was read (44 to 1,429 per set with enough knots): none misses the set's 8 words. A stage induced on some names of a faithful stage is faithful and misses at most what the whole misses, so this decides it.
  - **Least causes** (the referee's, every induced stage up to 12 names): none on 11 names or fewer; the eq_same set on seed 2,006,939 has a least cause of exactly 12 names, and the other 29 need at least 13. Deletion-minimal causes (two orders) take 12 to 19 names, and three of the 60 do not pass the gate. Seed 2,006,939's has 12 knots on 12 names, fewer knots than the least grown stage, in pieces that share no pair, so it is not a grown stage.

**The gap.** Law A forms the kind by birth 60 in about one growing history in 400, and in none of the 14 through a least stage (so the least stage's share of early formation is below about a fifth, one-sided 95%). The rate a run can see is the kind's formation by other causes. Three readings, in the advisor's order and unverified: a least stage must be met with no further knot among its ten names, while larger causes tolerate extra knots (early law-A stages put many knots on one name); a cause inside a history need not be a grown stage; and larger causes are far more numerous (32 stages on 10 names, over 10,000 on 11).

## The advisor's predictions, frozen before the run

| Prediction | Credence | Outcome |
|---|---:|---|
| Each null survives a run without the clauses | 0.95 each | holds (3 of 3) |
| Fewest ordered knots, eq_opp: 14 or 15 | 0.65 | holds (14) |
| Fewest ordered knots, neq: 15 to 18 | 0.6 | fails (14; the 0.15 arm "≤ 14" occurred) |
| The fewest-knot stage has no order (eq_opp / neq) | 0.8 / 0.75 | holds (13-knot stages unordered, 14 ordered) |
| No order exactly when in pieces: all 32 / at least 95% on 11 names | 0.95 / 0.75 | holds (22 of 22; 6,981 of 6,991 on 11 names) |
| Fewest-knot ordered stage attachable on some pair | 0.95 each | holds |
| … on every held pair (eq_opp / neq) | 0.55 / 0.5 | eq_opp fails (13 of 19, 4 of 6 up to renaming, short by three pairs); neq holds (7 of 7) |
| Forced dimension 0 on every stage of the three least cells | 0.9 | fails (11 eq_opp and 232 neq stages force one) |
| Both 12-name cells cut at the cap | 0.95 | holds |
| A 12-name ordered stage with fewer knots than on 11 | 0.15 each | not run (orders cut; a 13-knot 12-name eq_opp stage exists, unordered) |
| {2, 3, 4, 9} misses exactly 2 ≠ 9 with 3 ≠ 4 on all 32 | 0.85 | holds |
| (0, 1) held on at least 90% of eq_opp 11-name stages | 0.7 | fails (34% under the clauses, 56% of stages up to renaming) |
| A pair knotted with both 0 and 1 on at least 80% of neq 11-name stages | 0.6 | holds (7,182 of 7,197) |
| The mended reader finds no eq_opp or neq set on a 10-name stage | 0.93 | holds (follows from the nulls, so not independent) |
| By pinned parity, neq is not law A's commonest class | 0.7 | holds (11 against 25 and 21) |
| Law A's earliest set is an eq class | 0.65 | holds (eq_same) |
| The walk law's earliest set is eq_same | 0.55 | holds |
| At least one history with the kind, each law | 0.55 each | law A holds (14); walk law undecided (none in the 2,000 run, a fifth of the frozen sample) |
| None under either law | 0.25 | fails |
| None at the birth-20 read | 0.85 | holds |
| If any: fewer than 100 a law; commonest class eq_same | 0.9; 0.5 | holds; holds by history (8 of 14), not by set (neq 18 of 30) |
| If any: none whose cause is a ten-name stage | 0.9 | holds (exact: no least stage induced inside any of the 30 sets) |

Two rows seen before the freeze are left out of the table: the least ordered sizes 10, 11 and 11, and eq_same's 13 fewest ordered knots. Real misses: forced dimension 0 (0.9), (0, 1) held on eq_opp (0.7), neq's fewest ordered knots (0.6) and eq_opp's every-pair attachability (0.55). The two confident ones carried the 10-name anatomy over to eq_opp, where the pin mostly forces no name (the advisor's reading).

## Scaffolds

- **The pair-rule order** (a written test of growability, A347's "legal growth"). Attachability is the theorem's own definition.
- **The symmetry clauses:** checked against the plain encoding on every null and on the eq_same 10-name cell.
- **The stage caps** (10,000 stages, 30 minutes): the 11-name eq_same and both 12-name cells are cut, and say so.
- **The sample's laws, seeds, reads and state cap.** The walk law was cut to 2,000 seeds.
- **The deletion orders of the causes** (two). These are deletion-minimal, not least; the exact induced-stage check replaces them for the "least stage inside" question.
- **The nulls** rest on the explicit-state formulation, solved by two CaDiCaL versions in independent code, with and without symmetry clauses; there is no proof certificate.

## Not shown

- How long a set found by the sample keeps the kind as its history grows.
- The least cause of each native set.
- Orders on 12 names, and whether an ordered 12-name stage with 13 knots exists for eq_opp or neq.
- The walk law past its first 2,000 seeds, and any read past birth 60.

**Cost.** The cells and nulls took up to 45 minutes each (the plain eq_same 10-name enumeration). The 11-name order checks took about 25 minutes on 12 processes; the 12-name ones were cut after 71 minutes. The law-A sample took 1,400 to 2,550 seconds per 1,000 histories, and the walk-law sample about 34 minutes on 10 processes.
