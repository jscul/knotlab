# FLIP-MENU-20261218-001: preregistration

**Frozen 2026-12-18 at 08:52Z, before any evidence run** (draft written 08:30Z; advisor consulted 08:29Z to 08:50Z;
amended once with its answer, then frozen). Brief: [brief.md](brief.md). Source of the direction: the advisor's close
answer for THIRD-KNOT ([answer](../THIRD-KNOT-20261218-001/advisor_close_answer.md), section A, item 1).

**What was run before the freeze (not evidence; disclosed).**
- A smoke test of `bench/flip.py` on four states (the seed, then births (1,2), (3,4), (9,10)): under O the exact F equals
  S name for name and the diagram's missing-word count equals 2^L − |coset| at all four; under W0 F is empty at all
  four.
- A timing run of `bench/gen_hist4.py` at depth three under W0 (11.6 s). It printed its table: **F is empty at all 89 W0
  states through three births.** I saw this before freezing; prediction 2 below was written before it and is left
  unchanged.
- A timing run of `bench/grow_flip.py` on a tape outside the sixteen (seed 99, cap three, exact check at every birth,
  timing lines only): the exact F equalled S at every state through 18 births (an assertion that did not fire); the
  exact check took 6.2 s cumulative to birth 12 and 129 s to birth 18 (20.5 million diagram nodes), so the check is cut
  at birth 12 (fixed). The pairs drawn and their d were not printed.

## Definitions

- **The variant law (cap three).** As THIRD-KNOT-20261218-001 ([finding](../THIRD-KNOT-20261218-001/finding.md),
  "Definitions"): the seed is one knot on names 1..8; birth k places a knot on two available names and the fresh names
  9+6(k-1)..9+6(k-1)+5; a name is available while it has one or two holders and spent at three; the table is the set of
  missing words, the words on the available names that no assignment of the spent names completes. Engine:
  `../THIRD-KNOT-20261218-001/bench/variant.py`, imported unchanged; it reads the knot rule from `KNOT_W`.
- **The rules.** The odd rule O = {1, 3, 5, 7}: a knot allows a row with an odd number of ones (a parity relation; it
  passes K1 to K3 on eight open names, so it is a knot rule). The law's rule W0 = {0, 1, 3, 5, 7, 8}. O is the main
  rule; W0 is checked only for whether its constant rows empty the menu.
- **The flip menu F** (a **scaffold**: it replaces the law's menu L1, "two missing words differ exactly at x and y", an
  existence reading, by a reading of the same yes/no kind as the law's update). Available names x ≠ y may meet when
  flipping the letters of x and y in every word maps the table onto itself, and flipping the letter of x alone does not.
  (When the double flip maps the table onto itself, flipping x alone does so exactly when flipping y alone does; both
  are tested.) Spent names stay quantified away; F needs no weight.
- **The draw.** The named draw on F: a name uniformly among the names with a partner, then a partner uniformly among its
  partners (`random.Random(seed)`: `choice` among the names with a partner in ascending order, then `choice` among its
  partners in ascending order, as THIRD-KNOT's `grow2.py`). If no name has a partner the tape stops ("menu empty") and
  the remaining births are reported as not run.
- **Checks.** A check is a set of knots that holds every spent name an even number of times (the literature's parity
  check); c = knots − rank of the knot-by-spent-name incidence over the two-element field. Fix a basis λ1..λc. A knot v
  has the membership vector e(v) = (λi ∋ v)i; a name x has the **syndrome** s(x) = Σ e(v) over its holders v (the
  literature's syndrome: column x of the matrix ΛA, A the knot-by-available-name incidence).
- **The syndrome rule S.** If some check holds every available name an even number of times and has an odd number of
  knots, the odd system is inconsistent, the table is every word and S is empty; otherwise x, y may meet under S
  exactly when s(x) = s(y) ≠ 0. (On every history the system is consistent: in a nonempty set of knots, the latest-born
  holds its fresh names alone within the set, so no set holds every name evenly; the advisor's argument, checked by me.
  The clause is kept in the code and recorded.)
- **d, short, linked** as THIRD-KNOT froze them: d of a birth on x, y is the least number of steps, in the graph of
  knots joined when they share a name with two or more holders, from a holder of x to a holder of y, before the birth
  (0 when they share a holder; the birth closes a cycle of d + 2 knots). Short: d = 1 or 2. Linked: d = 1.

## Three lemmas found by hand before any run (each is checked by the runs below)

**Lemma F1 (the advisor's claim).** Under O, F = S at every state. *Proof.* A word u on the available names is allowed
when some assignment of the spent names makes every knot's row odd, i.e. when ΛA u = b with bi = |λi| mod 2 (the
spent names cancel in every check, and the checks are all the constraints the projection leaves). If the system is
inconsistent the table is every word, every flip maps it onto itself, and F is empty. Otherwise the allowed words are
one coset of D = {u : ΛA u = 0}, and flipping a set Z of names maps the table onto itself exactly when the word with ones
on Z lies in D, i.e. Σ_{z∈Z} s(z) = 0. With Z = {x, y} and Z = {x}: s(x) = s(y) and s(x) ≠ 0. ∎ The same holds under
the even rule {0, 2, 4, 6, 8} (b = 0), so on histories F under the even rule equals F under O.

**Lemma F2 (growth from the seed makes only doubled links).** Under O, at any cap of three or more, at every state
grown from the seed by births legal under F, every pair legal under F is at d = 0. Hence every birth is a doubled link
(d = 0), whatever draw is run on F. *Proof.* Invariant: (I1) every knot has e(v) ≠ 0 and no two knots have the same
e(v); (I2) a name with two or more holders and s(x) ≠ 0 has exactly one other available name with the same syndrome,
its **twin**, which has the same holders; and that syndrome is no knot's e(v). Under I1 and I2 the classes of equal
nonzero syndrome are the own names of one knot (class e(v)) and twin pairs, so every legal pair shares a holder (d = 0).
The seed has I1 and I2 (one knot, c = 1). Births:
- *Two own names of one knot v* (the only legal pairs of one-holder names, by I1). If neither is spent (always at cap
  three or more), the new knot k holds no spent name, so {k} is a new check: c rises by one, e(k) = f is a new
  independent vector, and every old e(w) and every untouched syndrome is unchanged. The fresh names have syndrome f,
  alone; x and y now have holders {v, k} and syndrome e(v) + f, which lies outside the old span and differs from f, so
  they are twins whose syndrome is no knot's e. I1 and I2 hold.
- *A twin pair x, y with holders H* (the only legal pairs involving a name with two or more holders, by I2). If they
  stay available (cap four or more and |H| + 1 below the cap), as above with a new check {k}: twins again. If both
  become spent, their two new incidence columns are equal (each with a one in the new knot's row, where every old column
  has a zero), so the rank rises by one with the one new knot and c is unchanged; every old check extends uniquely with
  λk = Σ_{v∈H} λv, so e(k) = s(x), which by I2 is nonzero and no knot's e. Only x and y had that syndrome, so k's fresh
  names form a class of their own. I1 and I2 hold.
- *One own name and one name with two or more holders*: never legal, since by I2 the second's syndrome is no knot's e.
∎

**Corollary (the advisor's sharpening; to be recorded at every state of E3, G and G4).** On F's own histories from the
seed: (i) F is exactly "two available names with the same holders" (a menu that reads no table at all); (ii) c = K − S/2
(K knots, S spent names); (iii) every hank (block of the incidence graph of knots and spent names, THIRD-KNOT's measure)
has at most cap knots, so the largest hank's share at 100 births is at most 3/101 at cap three; (iv) the menu is never
empty (the newest knot has six own names). At cap two under O, I1 fails at the first birth (the new knot copies its
parent's e), c stays 1 and F allows every pair: the named draw on F is the blind draw. Under W0, F is empty at the seed.

**Lemma F3 (other starts, a bound; amended with the advisor's M0).** From any start under O, let X0 be its available
names with two or more holders and nonzero syndrome, and M0 its one-holder names whose syndrome class holds a name with a
different holder set. Then growth under F makes at most B = |X0| + ⌊(M0 + 6|X0|)/2⌋ births at d ≥ 1. *Sketch.* A birth
on two one-holder names adds the new check {k} (k holds no spent name), so e(k) is new and the two taken names become
twins whose syndrome only they carry; a birth spending such twins (even with holders {v, k}, {w, k}: e(v) = e(w) makes
the sum of the two new columns orthogonal to every old check, so the rank rises by one) gives a class of its own; a birth
spending a twin pair is at d = 0. Only a birth that takes a name of X0 can add names (at most six, the fresh ones) to a
class holding names with different holder sets, and X0 never grows. A birth at d ≥ 1 either takes a name of X0 or takes
two one-holder names of such a class. ∎ The draft's M0 (one-holder names with a same-syndrome partner sharing no holder)
needed every e(v) ≠ 0 (the advisor's counterexample otherwise); both are recorded.

So, if F2 is right, the growth arm's outcome is fixed in advance: no short births at all. **The evidence class of the
result is therefore proof (F1, F2), checked by computation**; any birth at d ≥ 1 on a growth tape would be a defect to
find (in a lemma or in the code), not a result.

## What is run

All runs under `systemd-run --user --scope -q -p MemoryMax=8G`, with `.venv/bin/python -B`; code in `bench/`, outputs in
`bench/out/`.

**(E) Equivalence and W0.**
- (E1) The 2,112 states of THIRD-KNOT's enumeration through four births (one history per choice of holder classes,
  lowest names, L1-legal under W0; 1, 1, 6, 81, 2,023 states at zero to four births), regenerated with the THIRD-KNOT
  engine under W0 (`gen_hist4.py`) and replayed under O (`equiv_odd.py`, `KNOT_W=1,3,5,7`). At each state: an engine
  check of the odd table against the coset (missing-word count equal to 2^L − 2^(L − rank ΛA), and 64 sampled words per
  state from one `random.Random(1)`); the exact F from the diagram, name for name, against S. Reported: states and pairs
  where F ≠ S (expected none), and states where O is inconsistent (expected none).
- (E2) Under W0 on the same 2,112 states: the exact F from the diagram. Reported: states with a nonempty F and their
  legal pairs; in particular the seed.
- (E3) F's own histories under O (`own_hist.py`): one per choice of holder classes, legal under the exact F, through four
  births, with S compared; then by S alone through six births. At each state: the number of legal pairs at d ≥ 1 (F2
  says 0), I1 and I2, corollary (i) and (ii).

**(J) Does F read the joins?** On the 2,112 states of E1 under O, grouped by labelled hank data under THIRD-KNOT's
reading and under the referee's reading 2 (keys `hank1`, `hank2` of `../THIRD-KNOT-20261218-001/referee-R1/out/hist4.jsonl`,
matched by history): groups of two or more whose F menus differ name for name. The advisor's worked case by name
((1,2),(3,4),(1,3),(2,4) against (1,2),(3,1),(4,2),(3,4)), with its missing-word count under O. The number of states
whose F has a pair at d ≥ 1, by d, and (added at the advisor's suggestion) F's legal pairs whose two names have
different holder sets, by d. "Reads the joins" holds if F separates at least one group of two or more histories with
equal labelled hank data under reading 2.

**(G) Growth against the blind draw.** Sixteen tapes, seeds 1 to 16, 100 births each, cap three, O, F by S, the named
draw. Through birth 12 the exact diagram is grown alongside and its F must equal S name for name at every state
(asserted). The blind draw is THIRD-KNOT's (`../THIRD-KNOT-20261218-001/bench/out/grow/cap3_blind_s*.jsonl`; it never
reads the table, so the rule does not change it); `summarize.py` replays it and requires the same pairs and the same d.
- Measured per tape: the short-cycle share of all births (**the stop measure**, as THIRD-KNOT froze it); the short share
  of births with d ≥ 1 (reported; undefined if there are none); the linked share of all births and of births with
  d ≥ 1; the d = 0 share; the distribution of d; names spent; c and the number of syndrome classes at the end; the
  largest hank's share of knots; at every state, the number of F-legal pairs at d ≥ 1, I1 and I2, corollary (i) to
  (iii), and the exact chances of a short and of a linked birth under the named draw on F and under the blind draw
  (secondary).

**Scaffold tests and checks.**
- (G4) The cap of four: the same sixteen tapes at cap four (blind: THIRD-KNOT's `cap4_blind_s*.jsonl`).
- (G2) The cap of two: F's own histories from the seed through four births (exact F through three, S after), checking
  that F allows every pair at every state, so that the named draw on F is the blind draw there.
- (GS) Other starts, **a check of Lemma F3 only**: each of the 2,023 four-birth states of E1 as a start under O, grown
  under F with the named draw (seed 1) to 100 births in all; births at d ≥ 1 against B. These starts are not reachable
  under F (some break I1, which F's growth keeps), so by A347 they are not samples of F's own growth and say nothing
  about it; they test only F3, which bounds what any start can supply.
- The odd rule against the even rule: by Lemma F1 they give the same F on histories; not run separately.

## The stop rule (the brief's)

**STOP** if the short-cycle share of all births under F is above the blind tape's on fewer than 13 of the 16 tapes (a
tie is not above): then close the knot-and-table family for G1. **GO** only if it is above on 13 or more. The share of
births with d ≥ 1 and the linked shares are reported, not tested. By F2 the outcome is expected to be 0 of 16 (the blind
cap-three tapes have short shares 0.33 to 0.47, so no tie is possible).

## Predictions

The advisor's at THIRD-KNOT's close (before anything here): F reads the joins, 0.95; F passes the stop, 0.2; a G1
candidate, at most 0.03. **Its odds at this consultation (after reading F2):** passing the stop at most 0.01 (only by a
definition or code error; the 0.2 withdrawn); a G1 candidate from the flip menu at most 0.005; J (reads the joins) 0.97;
F empty at every W0 state about 0.85 (a guess).

Mine (after Lemmas F1 to F3, before any run; unchanged by the advisor except where marked):

1. (E1, E3) F = S at every state under O (0.97).
2. (E2) Under W0, F is empty at the seed (1.0: flipping two seed names maps the all-zero word, allowed, to a word with
   two ones at the seed, missing). F is empty at all 2,112 W0 states (0.7).
3. (J) The advisor's worked case holds as stated (0.95); F separates some group with equal labelled hank data under
   reading 2 (0.9). On E1, F's pairs of different holder sets exist only at states not reachable under F (by F2).
4. (E3, G) Every F-legal pair at every state grown from the seed is at d = 0; every birth on all sixteen tapes is a
   doubled link; the short share is 0 on 16 of 16 tapes; there is no birth at d ≥ 1; the stop test finds 0 of 16:
   **STOP** (0.95; the remainder for an error in Lemma F2 or in the code). Corollary (i) to (iv) at every state (0.95,
   added with the advisor).
5. (G4) The same at cap four (0.95).
6. (GS) On every start tape the births at d ≥ 1 number at most B with the amended M0 (0.9; amended with the advisor).
7. (G2) At cap two F allows every pair at every state (0.95).

## Scope of the stop (added with the advisor)

A STOP here closes, for G1, growth that reads its table through a yes/no menu of pairs in this family: L1 at cap two
(the note's Theorem 4) and at cap three or more (complete menus, THIRD-KNOT); F at cap three or more (it pairs only
names with the same holders); F under W0 (empty at the seed); and draws weighted by counts (near uniform, THIRD-KNOT's
close C2, C3). It does not test flips of three names (under O, flipping x, y, z together keeps the table exactly when
s(x) + s(y) + s(z) = 0; at the first state that already allows a seed name with a fresh name of knot 1, at d = 1); the
finding names it as untested.

## Scaffolds

The flip menu (above all); the cap of three holders (tested at four; at two F is complete and the draw is blind); the
odd rule (the even rule gives the same F on histories; W0 empties F at the seed); the named draw (by F2 any draw on F
gives only doubled links from the seed); the seed as the start (GS checks the bound F3 on other starts); short = d of 1
or 2.

## Advisor

Consulted once before freezing (Opus 5.5 at max effort through `/tmp/advisor/ask_opus.sh`, ticket
20261218T082916Z-flip-menu; [question](advisor_question.md), [answer](advisor_answer.md)). What it said and what I did:

- **No counterexample to F1 or F2**; F2 sharpened to corollary (i) to (iv). *Adopted*: recorded at every state of E3, G,
  G4.
- **A bug in `bench/flip.py` line 96**: the consistency test looked for pivot key 1 (the lowest available name) instead of
  the vector 1 (pivot key 0). *Checked and fixed* before any evidence run (`consistent = 0 not in aug`). It could not
  fire on F's own histories; it could have fired in E1 and GS.
- **On histories the odd system is always consistent** (latest knot of a set holds its fresh names alone). *Checked by
  hand; adopted* as a remark; the clause stays in the code and is recorded.
- **F3's M0 needed its hypothesis**, with a counterexample when some e(w) = 0; amended M0 needs none. *Adopted* (both
  recorded).
- **GS is not evidence about F** (its starts are unreachable under F; A347). *Adopted*: GS kept as a check of F3 only.
- **J: add F's pairs of different holder sets by d**, so that "reads the joins" and "only doubled links" are not read as
  contradicting. *Adopted.* Worked case: 2^28 − 2^26 = 201,326,592 missing words under O (to be checked).
- **Keep the stop; say that F2 fixes its outcome; evidence class proof checked by computation; scope of the closure;
  three-name flips untested.** *Adopted.*
- **Cut the exact check at a fixed birth.** *Adopted*: 12.
- Wording: "at cap two F allows every pair" holds under O only. *Fixed.*
