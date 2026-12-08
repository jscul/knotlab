# No paid A454 depth-two close within ten births in a stretch

**Every legal A454 continuation inside one stretch of six selvage names was searched on stored 60-name bases: up to ten
births on all 45 stretches of sample 0, up to nine on all 47 of sample 1 and all 45 of sample 2. No close is a paid
depth-two join.** Five exact conditions, each necessary for a close that `search.py` would grade paid and each computed
over the stretch's 64 patterns of original values without the reader's order or support book, cut the closes down: none
meets them all before ten births on any base, and at ten births on sample 0 they leave 32 rows, 2 distinct stages (one
per family, each kept eight times per stretch and seen from two overlapping stretches) on 4 of the 45 stretches. The
frozen reader credits the last close in none of the 6,210 legal orders of the two stages (3,105 each; this study's order
enumerator read 882 of them, fixing each name's birth knot, and the referee read the rest), nor in six orders each with a
wider support book. So the answer within this reach is none, and the bound of the reach holds the first candidates: a
larger reach could contain a paid close. Computed; refereed, confirmed with fixes ([report](referee-R1/report.md)).
[Contract](preregistration.md) · [Analysis](analysis.json)

## What was run

- **Bases.** The stored weight-one A454 samples 0, 1 and 2 (`ROUGH-WEAVE-20261206-001A/samples`), each cut where its
  roster first holds 60 names; those names are the originals (A466's reading).
- **Continuations.** In each stretch of six consecutive selvage names (pairs held once), every continuation whose births
  are A454 moves naming only the stretch and new names, breadth-first, merged up to renaming new names (`canonical`, which
  sometimes keeps one stage twice, the advisor found; no stage is lost).
- **Exact conditions** (`exact.py`). For each close with three upper-born names after two earlier closes, and each
  choice of free name f with operands p, q: **A** four-to-three; **B** a pattern where every state has p = q and f takes
  both values (needed by the sibling); **C'** for each operand, an earlier knot holding it whose omission, with the close
  written, leaves a state with f at the word's value where the operands are fixed (needed by the part cuts); **E'** a
  pattern where q is fixed and some state has p opposite to it with f equal to q, and the same with p and q exchanged
  (needed by a prime word on two readings neither inside the other); **D** (`separate.py`) a pattern meeting B where some
  set of upper knots forces p and the rest force q (the reader's rule that a closing's two readings use separate upper
  knots). The first version used C, which tried cuts only at the closes of the one kept order; the advisor showed that
  which knot births a name is not a function of the stage, and C' replaced it (`exact.conditions2`, `exact2/`).
- **Reader.** Direction 1's frozen reader (A464) with the archived paid checks (`search.py`): on every close with two
  upper-born names after two earlier closes at up to seven births on sample 0's 45 stretches; and on every survivor of the
  exact conditions in every order of its births that is a sequence of A454 moves (`grade_separate.py`), with five orders
  each also read at a wider support book (cap 48, six-letter original supports).
- **Controls.** Both archived paid depth-two joins (47 originals birth 10, 139 originals birth 10) meet A, B, C', D and E'
  with their own free name; both of the planting study's depth-two reader credits meet B, C, D and E' with their credited
  free name and fail A (`exact_control.json`, `exact_control2.json`, `separate_control.json`); the reader grader
  re-finds the two planted credits (`control.json`).

## Results (computed)

Closes with three upper-born names after two earlier closes, sample 0 (counted once per kept stage, which at ten births
runs about three to four times the distinct closes up to renaming; a close counts for a condition when some free name meets
it, and the later columns need one free name to meet them together; the "and E'" column is A, B, C' and E'):

| Births | Closes | A | B | A and B | A, B, C' | and E' | and D | and D and E' |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 684 | 684 | 369 | 0 | 0 | 0 | 0 | 0 |
| 7 | 9,328 | 9,328 | 2,667 | 0 | 0 | 0 | 0 | 0 |
| 8 | 83,459 | 83,459 | 13,904 | 0 | 0 | 0 | 0 | 0 |
| 9 | 608,956 | 608,956 | 66,914 | 750 | 750 | 270 | 0 | 0 |
| 10 | 4,041,567 | 4,041,567 | 306,853 | 5,163 | 5,115 | 2,036 | 112 | 32 |

Samples 1 and 2 at nine births: 631,598 and 595,497 closes; A and B together 720 and 690 (all meeting C'), E' 180 and
270, D 0 and 0. Stages kept: 22.0 million at nine births on sample 0 (5.6 and 5.3 million at eight on samples 1 and 2).
Distinct (stage, close) pairs, merging renamings and overlapping stretches (the referee's count): 606 meet A, B and C'
(50 and 462 on sample 0 at nine and ten births, 48 and 46 on samples 1 and 2 at nine), 10 also D, 2 also D and E'. (The
first version of this table gave 2,084 in the "and E'" row at ten births, which counted A, B and E' without C'.)

- **Every close meets four-to-three with its centre free.** On stretch 0 up to eight births (`roles.json`) the centre as
  free name always meets A and never B (1,451 closes); a partner as free name meets B on 122 and A on 651, never both.
  Fixing both operands and freeing the third name, and letting the two operands take all four values, need two different
  free names until the continuation holds nine births.
- **Separate readings are rare.** Of the 7,275 rows meeting A, B and C' (606 distinct), 7,163 fail D (596 distinct): the
  operands cannot be forced by separate upper knots, most building one operand's forcing through the other (a rough
  ancestry count, `ancestry.py`, puts 7,263 in that class). E' leaves 32 of the 112 rows meeting D, all at ten births on
  sample 0, on stretches 3, 22, 26 and 33: 2 distinct stages, each seen from two overlapping stretches.
- **The reader.** At up to seven births on the 45 stretches it graded 39,503 closes and credited none at depth two (22
  stretches also read in reversed order: 13,768 closes, none). On the first version's 18 survivors of A, B, C and D it
  never credited the last close in the 3,416 orders read (the same enumerator, so not every legal order), also with the
  wider book; the advisor traced this to the two operands' readings sharing an upper knot, nesting, or failing prime,
  which E' then refused on all 18 (also with every pattern allowed). On the 2 stages meeting all five conditions it never
  credited the last close in any of their 6,210 legal orders (referee, `referee-R1/reader_orders.json`; this study read
  882 of them, `graded_separate2.json`), nor with the wider book. In 2,880 of the 3,105 orders of each stage the reader
  finds no pair of separate, non-nested readings at all; in the rest every candidate word fails "not lost" and a few "not
  prime". The refusal comes from the reader's form of credit (forward along births, through credited closings), which the
  exact conditions do not capture, not from its book.

## Predictions

| # | Prediction | Outcome |
| --- | --- | --- |
| P1 | No survivor at up to 10 births on sample 0 (A, B, C) | Fails: 5,115 rows meet A, B and C'; 32 rows (2 distinct stages) meet all five conditions; none is paid |
| P2 | Some close meets A and B with one free name at 9 or 10 births on sample 0 | Holds: 750 at nine, 5,163 at ten |
| P3 | No survivor at up to 9 births on samples 1 and 2 | Fails: 720 and 690 meet A, B and C'; none meets D |
| P4 | The reader credits no depth-two closing at 7 births on the 45 stretches | Holds at the last close (a wider-book read on a survivor credits an intermediate tied closing at depth two, outside P4) |
| P5 | No reader-graded close is paid | Holds |

## What this does not show

- **Not "never".** The reach is one stretch of six names on a base of 60, up to ten births on one sample and nine on two;
  the first candidates appear at its bound (ten births, seen on sample 0 only), so more births, a wider stretch, another
  base or sample could hold a paid close.
- **The conditions are necessary, not sufficient**, and they are necessary for any reader of this form (supports that are
  sound and record their upper knots, separate and non-nested readings, prime words), whatever its order and book; they
  are not the archived standard itself. The last step on the 32 rests on the frozen reader.
- **Distinct stages.** Counts are per kept stage, about three to four times the distinct closes at ten births, and the same
  knots seen from two overlapping stretches count twice (distinct counts above).
- Samples 1 and 2 were not run to ten births; the reversed-order reader runs stopped at 22 of 45 stretches (the exact
  conditions made the order moot).

## Intuition, not evidence

In a not-all-equal state each knot has exactly one pair of names that agree, and a pair held by two knots agrees for both
or for neither; so a state is a choice of one agreeing pair per knot, up to reversing every name. On every A454 stage this
holds exactly, states = 2 × choices: a choice labels every held pair agreeing or differing, and such a labelling comes from
exactly two states when every closed run of pairs is accounted for by knots, which A454 stages satisfy (names − pairs +
knots = 1 with one selvage cycle, asserted by `accretion.audit`; the literature's vanishing first cohomology mod 2). It
fails on a ring of six knots, which A454 never makes (20 states against 2 × 18). Checked by brute force on nine A454
stages of 10 to 18 names, and by the referee on 11 of 20 to 100 names. In the literature's words the choices are perfect
matchings of the graph of knots and shared pairs once each pair held once gets its own extra end, the case of Kasteleyn's
counting and of Moret's theorem that planar not-all-equal satisfiability is easy (the advisor's link). It gives the
parity behind the relay: a close's centre takes the value its partners force, and a part can only be read separately
when two knots of its own fix its output. It does not show that joins are absent.

## Records

- `search.py`, `control.py`: the reader search (7 births, `runs/`). `search_swap.py`: reversed order (`swap/`, partial).
- `exact.py`, `search_exact.py` (first version, `exact/`), `search_exact2.py` (second, `exact2/`), `separate.py`
  (`separate.json`, `separate2.json`), `grade_survivors.py`, `grade_separate.py` (`graded/`, `graded_separate.json`,
  `graded_separate2.json`), `analyze.py` (`analysis.json`).
- `screen.py` was a first four-to-three screen that tested the wrong free name (the advisor's check); it was stopped and
  its outputs dropped; `screen_control.json` (the archived joins pass four-to-three) stands.
