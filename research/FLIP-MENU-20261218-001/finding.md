# FLIP-MENU-20261218-001: the flip menu reads joins it can never make

**Result.** Let two available names meet when flipping both letters in every word leaves the table of missing words
unchanged and flipping either alone does not (the flip menu, a scaffold). Under the odd rule this is exactly "equal,
nonzero syndromes" (the literature's syndrome), as the advisor said (Lemma F1, proved; checked name for name on all 2,112
states of THIRD-KNOT's enumeration, 922,413 pairs, no disagreement). On those states the flip menu does read the joins:
it separates every group of histories with equal labelled hank data, under either reading (79 of 79 and 5 of 5; inside
those groups it tells apart 194 of 197 and 45 of 48 history pairs, and the other 3 have equal odd tables), and
in the advisor's worked case it pairs born knots 1 with 2 and 3 with 4 in one history, 1 with 4 and 2 with 3 in the
other, at d = 2. But growth under the flip menu can never make such a pair. From the seed, every pair it allows is two
names with the same holders, so every birth is a doubled link (Lemma F2, proved before any run). On the sixteen frozen
tapes all 1,600 births are at d = 0. The short-cycle share is 0 on every tape, against the blind draw's 0.33 to 0.47.
The stop test finds 0 of 16. **STOP.** By the brief's rule this closes the flip menu for G1, as THIRD-KNOT closed the
law's existence menu and draws weighted by counts. Flips of three names stay open: in the referee's probe a menu that adds
them beats the blind draw on 16 of 16 tapes (see "After the referee"). Under the law's
rule W0 the flip menu is empty at every one of the 2,112 states, the seed included, so growth cannot start.

Evidence class: proof (Lemmas F1 and F2; F3 for other starts is a sketch whose cases the referee completed at cap three),
checked by computation (exact diagrams through four births and along the first twelve births of every tape; linear algebra
to 100 births). Refereed: upheld, no Block ([report](referee-R1/report.md)); the referee's narrowings are folded in below.

## Definitions

- **The variant law (cap three)**, as THIRD-KNOT-20261218-001 ([finding](../THIRD-KNOT-20261218-001/finding.md)) froze
  it: seed knot on names 1..8; birth k places a knot on two available names and fresh names 9+6(k−1)..9+6(k−1)+5; a
  name is available with one or two holders and spent at three; the table is the set of words on the available names
  that no assignment of the spent names completes. Engine: THIRD-KNOT's `bench/variant.py`, imported unchanged, with
  the rule from `KNOT_W`.
- **Rules.** The odd rule O = {1, 3, 5, 7} (a parity relation, a knot rule); the law's W0 = {0, 1, 3, 5, 7, 8}.
- **The flip menu F** (scaffold). Available x ≠ y may meet when flipping x and y in every word maps the table onto itself
  and flipping x alone does not. The draw is the named draw on F: a name uniformly among names with a partner, then a
  partner uniformly among its partners.
- **Checks and syndromes.** A check is a set of knots holding every spent name an even number of times (the literature's
  parity check); c is their number of independent ones. With a basis λ1..λc, a knot v has the membership vector e(v), and
  a name x the syndrome s(x) = Σ e(v) over its holders. **S**: x, y may meet when s(x) = s(y) ≠ 0.
- **A taken pair**: the two names one birth took, while both are available. On F's own histories they have the same
  holders and the same nonzero syndrome, which no other name or knot carries. (The draft called them "twins"; that word
  already has three other meanings in the records, so it is dropped.)
- **d, short, linked**, as THIRD-KNOT froze them: d is the least number of steps, in the graph of knots joined when they
  share a name with two or more holders, from a holder of x to a holder of y before the birth (0 when they share a
  holder). Short: d = 1 or 2. Linked: d = 1.

## Lemmas (proved before the runs; full proofs in [preregistration.md](preregistration.md))

**F1.** Under O, F = S at every state. The allowed words are one coset of the words u with ΛA u = 0 (the spent names cancel
in every check), so flipping a set of names keeps the table exactly when their syndromes sum to 0. On every history the
odd system is consistent: in a nonempty set of knots, the latest-born holds its fresh names alone within the set (the
advisor's argument, checked).

**F2.** Under O, at any cap of three or more, at every state grown from the seed under F, every pair F allows is at d = 0.
The invariant: knots have nonzero, pairwise different vectors e(v) (I1), and every name with two or more holders and
nonzero syndrome is one of a taken pair whose syndrome no other name or knot carries (I2). A birth on two own names of a
knot adds the check {k}, a new independent vector, and the two names become a taken pair; a birth on a taken pair either
keeps it one (cap four) or spends both, and then the new knot's vector is their syndrome, which no knot had. A one-holder
name and a name of a taken pair never share a syndrome. No birth changes the syndrome of a name it does not take (the old
checks extend with fixed values on the new knot).
**Corollary** (the advisor's): on F's own histories (i) F is exactly "two names with the same holders", a menu that reads
nothing of the table beyond the holder sets; (ii) c = K − S/2 (K knots, S spent names); (iii) every hank has at most cap
knots, and the hanks form a tree (proved by the referee, report section 3); (iv) the menu is never empty. At cap two under O, F allows every pair (c = 1), which is the blind draw.

**F3** (other starts, amended with the advisor's M0). From any start under O, growth under F makes at most
B = |X0| + ⌊(M0 + 6|X0|)/2⌋ births at d ≥ 1. Here X0 is the start's names with two or more holders and nonzero
syndrome, and M0 counts its one-holder names whose class holds a name with a different holder set.

## The frozen design and its deviations

The design is [preregistration.md](preregistration.md), frozen at 08:52Z before the first evidence run (its hash and
time are in `bench/out/FROZEN.txt`; it was not committed, so the freeze rests on file times and this statement). The
advisor was consulted once before freezing ([question](advisor_question.md), [answer](advisor_answer.md)). It found a bug
in the draft's consistency test (`bench/flip.py`, the pivot key 1 tested instead of 0), fixed before any evidence run. It
also amended F3's M0 and sharpened F2 to the corollary. Everything adopted is listed in the preregistration's last
section.

Deviations:
1. **E2 restructured.** The single-pass enumeration with the W0 flip menu (`gen_hist4.py` without `--list-only`) grew
   past 2.8 GB in 53 s and was stopped by me. Its 47 lines are kept as `bench/out/hist4_w0_killed_partial.jsonl`. The
   2,112 states were then listed without F (`--list-only`, 6 s). F was computed per state in a fresh diagram store
   (`flip_states.py`; `equiv_odd.py` also resets per state). The states and the test are unchanged.
2. **A timing run of G2** at a smaller depth (exact through two births, S through three; 0.07 s), run after the freeze,
   had its output files deleted by me before the frozen G2 run. The frozen run uses the same code to a larger depth and
   covers every state it covered.
3. **Added after the freeze, not preregistered:** `bench/reach_check.py`, which lists the 95 states F itself reaches;
   `bench/homology_check.py`, a check of the intuition below; and E3 at cap four (`own_hist.py 4 6 4`), beside the
   preregistered growth at cap four.

## Results

### E1: F = S, and the engine under the odd rule

[`bench/equiv_odd.py`](bench/equiv_odd.py), [`bench/out/e1_equiv_odd.jsonl`](bench/out/e1_equiv_odd.jsonl) (last line).
On all 2,112 states (1, 1, 6, 81, 2,023 at zero to four births, regenerated by
[`bench/gen_hist4.py`](bench/gen_hist4.py), [`bench/out/hist4_w0_list.jsonl`](bench/out/hist4_w0_list.jsonl)):

- Engine: the diagram's missing-word count equals 2^L − 2^(L − rank) at all 2,112 states, and all 135,168 sampled words
  (64 per state, `random.Random(1)`) agree with the linear-algebra test.
- The odd system is consistent at all 2,112.
- **F ≠ S on 0 of 922,413 name pairs.** F allows 163,650 of them: 118,336 at d = 0, 26,680 at d = 1, 18,634 at d = 2.

### E2: under W0 the flip menu is empty

[`bench/flip_states.py`](bench/flip_states.py), [`bench/out/e2_w0_flip.jsonl`](bench/out/e2_w0_flip.jsonl). Under W0, F
allows **no pair at any of the 2,112 states** (922,413 pairs). At every state the table depends on every available name,
and no double flip maps it onto itself. At the seed this is immediate: flipping two seed names takes the all-zero word,
allowed, to a word with two ones at the seed, missing. So the constant rows empty the menu, and the flip menu under W0
cannot make a first birth.

### J: the flip menu reads the joins, on tables it never grows

From the same run, grouped by the referee's keys `hank1` (THIRD-KNOT's reading) and `hank2` (reading 2):

| Reading | Four-birth groups | Groups of two or more (histories) | Groups the flip menu separates |
| --- | --- | --- | --- |
| THIRD-KNOT's | 1,906 | 79 (196) | 79 |
| Reading 2 | 2,007 | 5 (21) | 5 |

- **The advisor's worked case holds as stated.** Both histories have two checks. In (1,2),(3,4),(1,3),(2,4) born knots 1
  and 2 share one vector e and knots 3 and 4 another, so F pairs the own names of knots 1 and 2, and of 3 and 4. In
  (1,2),(3,1),(4,2),(3,4) knots 1 and 4 share one and knots 2 and 3 another, and F pairs those. Every one of these knot pairs is at d = 2. Under O both
  tables miss 201,326,592 = 2^28 − 2^26 words (the advisor's count).
- F has a pair at d ≥ 1 at 1,649 of the 2,112 states (2 at two births, 50 at three, 1,597 at four). Every such pair joins
  names with different holder sets.
- **None of these states can be reached by F.** F's own histories through four births are exactly 95 states
  ([`bench/reach_check.py`](bench/reach_check.py), [`bench/out/reach_check.json`](bench/out/reach_check.json)). They are
  exactly the 95 states among the 2,112 where I1 and I2 hold, and at none of them does F allow a pair at d ≥ 1. The joins
  F reads were all made by the law's menu under W0.

### E3 and G2: the flip menu's own histories

[`bench/own_hist.py`](bench/own_hist.py); [`bench/out/own_hist_cap3.jsonl`](bench/out/own_hist_cap3.jsonl),
[`bench/out/own_hist_cap4.jsonl`](bench/out/own_hist_cap4.jsonl), [`bench/out/own_hist_cap2.jsonl`](bench/out/own_hist_cap2.jsonl).
One history per choice of holder classes:

| Cap | States (births 0 to 6) | Exact F = S (states, pairs) | Pairs at d ≥ 1 | I1, I2, (i), (ii) |
| --- | --- | --- | --- | --- |
| 3 | 1, 1, 3, 13, 77, 571, 5,078 | through four births: 95, 39,094 | 0 | at all 5,744 |
| 4 | 1, 1, 3, 14, 88, 697, 6,641 | through four births: 107, 48,167 | 0 | at all 7,445 |
| 2 | 1, 1, 3, 18, 180 (to four births) | through three births: 23, 3,874 | 43,642 of 53,554 | every pair legal at all 203 |

At cap two F allows every pair at every state, and its 203 histories are the law's 203. That is the blind draw, as F2
says.

### G and G4: growth against the blind draw, 0 of 16

[`bench/grow_flip.py`](bench/grow_flip.py), [`bench/run_grow.sh`](bench/run_grow.sh), [`bench/summarize.py`](bench/summarize.py);
[`bench/out/grow_summary_cap3.json`](bench/out/grow_summary_cap3.json), [`bench/out/grow_summary_cap4.json`](bench/out/grow_summary_cap4.json);
tapes in `bench/out/grow/`. The blind tapes are THIRD-KNOT's. `summarize.py` replayed all 32 and got the same pairs and the
same d at every birth.

| Cap 3, sixteen tapes | Flip menu | Blind draw |
| --- | --- | --- |
| Births at d = 0 | 1,600 of 1,600 | 104 of 1,600 |
| Short share (the stop measure) | 0 on every tape | 0.33 to 0.47 (mean 0.407) |
| Linked share | 0 on every tape | 0.05 to 0.19 (mean 0.134) |
| Births at d ≥ 1; short share of them | none; undefined | 90 to 97 per tape; 0.36 to 0.50 |
| Largest hank's share of knots at 100 births | 0.0297 (3 of 101) on every tape | 0.18 to 0.37 |

- **Short share above the blind tape's: 0 of 16. Linked share above: 0 of 16. STOP.**
- At every one of the 1,600 states, F allowed no pair at d ≥ 1. The exact chance of a short birth under the named draw
  on F was 0. The blind draw at the same states would have made a short birth with mean chance 0.164 (linked 0.071).
- The exact diagram's F equalled S name for name at the 13 states from zero to twelve births on every tape (208 states).
- I1, I2 and corollary (i) to (iii) held at all 1,600 states. The largest hank had three knots, and the system stayed
  consistent.
- Descriptive: at 100 births c = 77 to 85 and 144 to 163 syndrome classes; 32 to 48 names spent, all as taken pairs.
- **Cap four (G4):** the same. All 1,600 births are at d = 0, against blind short shares of 0.36 to 0.56 (mean 0.454):
  0 of 16. The largest hank has four knots (share 0.0396), and corollary (i) to (iii) held at all 1,600 states.

### GS: other starts obey the bound F3 (a check of F3, not evidence about F's growth)

[`bench/grow_starts.py`](bench/grow_starts.py), [`bench/out/gs_starts.jsonl`](bench/out/gs_starts.jsonl). Each of the
2,023 four-birth states was grown as a start under F to 100 births (seed 1):

- Births at d ≥ 1 stayed within B on all 2,023 starts. The draft's M0 bound held on all 1,892 starts where every knot's
  vector is nonzero; 131 starts have a knot with e(v) = 0, the case the advisor's amendment covers.
- 1,564 starts made at least one birth at d ≥ 1: 7,609 in all, every one short, at most 13 of a start's 96 births (mean
  3.8), against bounds of 0 to 32 (mean 22.8).
- The tightest case used 7 of a bound of 8. The bound was met exactly only where it is 0.
- Such births can come late (up to birth 99), because the supply a start holds is drawn on slowly. But the supply never
  grows except by a birth on a name of X0. These starts are not samples of F's own growth (A347): F cannot reach them.

## Predictions

| # | Prediction (odds) | Outcome |
| --- | --- | --- |
| Advisor, at THIRD-KNOT's close | F reads the joins (0.95); passes the stop (0.2); a G1 candidate (≤ 0.03) | Reads the joins on THIRD-KNOT's states: held. Passes the stop: failed. G1 candidate: none |
| Advisor, before the freeze | Passing ≤ 0.01; G1 candidate ≤ 0.005; J 0.97; W0 empty about 0.85 | All four as stated |
| 1 | F = S under O at every state (0.97) | Held: 0 of 922,413 pairs in E1; 0 in E3 (87,261 pairs) and on the tapes (208 states) |
| 2 | Under W0 F empty at the seed (1.0); at all 2,112 states (0.7) | Held; held |
| 3 | The worked case as stated (0.95); a reading-2 separation (0.9) | Held (5 of 5); held |
| 4 | Every birth from the seed at d = 0; 0 of 16; STOP (0.95); corollary at every state (0.95) | Held; held |
| 5 | The same at cap four (0.95) | Held |
| 6 | Births at d ≥ 1 within B on every start (0.9) | Held (2,023 of 2,023) |
| 7 | At cap two F allows every pair (0.95) | Held (203 of 203 states) |

## Scaffolds

- **The flip menu**, above all. It is written by hand, and it decides the outcome. It is the "for all" reading of the
  table, set against the law's "there exists" (L1). Both are blind for growth, in opposite ways: at cap three L1 allows
  every pair, and F allows only names with the same holders.
- **The cap of three holders.** Tested at four: the same. At two, F allows every pair, which is the blind draw.
- **The odd rule.** The even rule gives the same F on histories (F1). Under W0, F is empty.
- **The draw.** By F2 every draw that reads F makes only doubled links from the seed, so no other draw is needed.
- **The seed as start.** GS takes the 2,023 four-birth states as starts. They can supply at most B births at d ≥ 1 (F3),
  but F cannot reach them.
- **Short = d of 1 or 2.** It does not matter here: there is no birth at d ≥ 1.

## What it means for G1

The flip menu asks of a pair whether exchanging both letters is a symmetry of the table. Under the odd rule this happens
exactly when the two names' holders can be traded for a set of spent names, counted with parity. On tables grown under
the law's own menu this holds across knots at 1,649 of THIRD-KNOT's 2,112 states, and there the flip menu sees which born knots are joined inside a
hank, as the advisor predicted. But it only lets names meet that are joined already, and a meeting it allows never joins
anything new. Each birth gives the new knot a parity of its own. From the seed, then, the flip menu meets only within one
knot or between the two names one birth took. Its growth is a tree of small hanks (at most three knots each, four at
cap four) with no cycle through two hanks: nothing that could add up to a space. The law's existence reading (L1) fails
the other way, since it allows every pair. Weighting pairs by counts gives nearly the same weight to every pair
(THIRD-KNOT's close).

So for G1 this is an obstruction learned for the readings tested: the law's existence menu (L1), the flip menu (F) under
the odd and even rules, F under every other count rule on eight names (empty from the seed, referee section 7a), and draws
weighted by counts. Each grows only a blind draw or a tree of doubled links. It does not close the family. The reading
not tested here is a flip of three names (under O, flipping x, y and z keeps the table when s(x) + s(y) + s(z) = 0). On
its own it is empty at the seed (three equal nonzero syndromes never sum to 0); after a first birth made by F it lets a
seed name meet a fresh name of the first born knot, at d = 1. The advisor guessed (from memory, unchecked) that it grows
like the literature's random 2-tree, whose steps apart grow like the logarithm of size, and put the odds of a G1
candidate from it at most 0.02. The referee's probe of F together with three-name flips beats the blind draw on 16 of 16
tapes (see "After the referee").

## Intuition (not evidence)

- **Link.** The flip menu under the odd rule is a homology test over the two-element field. Take the knots as
  generators and each spent name as a relation equal to the sum of its holders (the literature's cokernel of the
  incidence matrix, its zeroth homology). Then x and y may meet exactly when their holder sets are equal in that
  quotient, and x has syndrome 0 exactly when its holder set is zero there. F2 then says that F's own births never make two
  knots equal in the quotient. A birth on two own names adds a free generator. A birth on a taken pair adds a relation whose
  newest knot occurs in no other relation (the literature's free face), so no sum of relations has exactly two knots.
  The mechanism is union-find with unions allowed only inside one set (the literature's): it can never join two sets.
- **Checked.** On all 2,112 E1 states, every available name and every pair of them (985,806 tests): equal syndromes
  exactly when the sum of the two holder sets lies in the span of the spent names' holder sets, and syndrome 0 exactly
  when a name's own holder set does
  ([`bench/homology_check.py`](bench/homology_check.py), [`bench/out/homology_check.json`](bench/out/homology_check.json)).
- **Would reduce.** The hand-written flip menu becomes "meet only within a class of the quotient". The question for any
  later menu is then whether its births can merge two classes. The cheapest test is the one this study ran (corollary
  i): any menu that only pairs names already equal in the quotient grows no joins.

## Publication hold

Nothing here bears on SAT, factoring or cryptography. Under the odd rule the flip menu is linear algebra over the
two-element field: the literature's syndrome, polynomial and long known. Under W0 it was computed with diagrams on states
of at most four births and found empty. No method for any hard problem is proposed or found.

## Files

- Design: [preregistration.md](preregistration.md) (hash `bench/out/FROZEN.txt`); brief [brief.md](brief.md); advisor
  [question](advisor_question.md) and [answer](advisor_answer.md).
- Library: [`bench/flip.py`](bench/flip.py), with THIRD-KNOT's `bench/variant.py` (diagrams) and `bench/grow.py`
  (`hank_shares`) imported unchanged.
- E1, J: `bench/gen_hist4.py`, `bench/equiv_odd.py`, `bench/reach_check.py`, `bench/homology_check.py`. E2:
  `bench/flip_states.py`. E3, G2: `bench/own_hist.py`. G, G4: `bench/grow_flip.py`, `bench/run_grow.sh`,
  `bench/summarize.py`. GS: `bench/grow_starts.py`. Outputs: `bench/out/`.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — the flip menu under the odd rule | **Status:** Failed | It reads joins on the law's tables but grows only doubled links; 0 of 16 |
| Local direction — two-name yes/no menus read from the table | Practically exhausted | L1 allows every pair; F allows only same-holder pairs; W0 and every other count rule empty F |
| Broader exploration — laws that read their own meetings | Searching | Flips of three names (a referee probe passes the stop measure); the paper on G1's obstruction |
| Long-term goal — G1 Space from a law | Obstruction learned | A menu that lets only joined names meet never joins |

What the attempt leaves unresolved: three-name flips. This is the only yes/no reading of the same kind found that allows
a meeting across knots from the seed.

The author's table below was written before the referee's probe and is superseded by the advisor's ranking ("After the
closing advice").

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Write G1's obstruction as one paper: the note, the third holder, the flip menu | 2/3 — Substantial | 3/3 — Ready | Draft the third-holder and flip-menu sections → a referee finds a Block, or John declines | Selected · awaiting go-ahead |
| 2 | Three-name flips as the menu (x, y meet when some z makes s(x)+s(y)+s(z) = 0) | 1/3 — Incremental | 3/3 — Ready | Prove or refute "a 2-tree" by hand, then 16 tapes against the blind draw → steps apart grow like log size, or not | Alternative · deferred |
| 3 | Intuition link: menus that pair only names equal in the quotient grow no joins | 1/3 — Incremental | 3/3 — Ready | State it as one lemma for every such menu, with F2's argument (each relation's newest knot is in no other) → a menu in the family that merges classes | Alternative · deferred |
| 4 | Leave G1 for G19, line B544 (FOUR-RECEIVERS turnover) | 2/3 — Substantial | 2/3 — Testable | Read its turnover result and decision state first | Alternative · deferred |

1. Payoff 2/3: the walls make one statement about G1: two holders (a theorem); three holders, where L1 allows every pair
   and counts weigh pairs nearly alike; and the flip menu, which pairs only names with the same holders. Concreteness 3/3: the lemmas exist (THIRD-KNOT's A and B, F1 to F3) and need only writing. It was the
   advisor's #2 at THIRD-KNOT's close, "alongside #1", and #1 is now done. Publication is John's decision. Bound: a draft
   and one referee.
2. Payoff 1/3: the advisor puts a G1 candidate at most 0.02 and expects distances like the logarithm of size. Concreteness
   3/3: S is already linear algebra and the tapes exist. Main uncertainty: the choice of witness z is a further hand-set
   choice.
3. Payoff 1/3: it states F2 as a general obstruction for the paper, not a new capability. Concreteness 3/3: the check is
   run.
4. Payoff 2/3 and Concreteness 2/3 as the advisor rated it at THIRD-KNOT's close; I have not read its current state.

These ratings and this order are mine. Under the standing rule the advisor ranks next directions at the close, so the
orchestrator should put this table to it.

**Corrections:** none. No earlier claim is corrected. The advisor withdrew its own odds (0.2 to pass), which were a
prediction, not a claim.
**Goals:** G1, a checkpoint to add (by the orchestrator): obstruction learned, the flip menu reads joins on the law's
tables but its own growth makes only doubled links (0 of 16); with W0 it never starts.
**Assumptions:** proposed scaffold entries, none added (outside this folder): the flip menu as legality; the odd rule as
the knot rule; the cap of three holders (tested at two and four).
**Scaffolds:** the cap was varied: at four the result is the same, and at two F allows every pair, which is the blind
draw. The rule was varied: the even rule gives the same F, and W0 empties it. The draw was varied: by F2, any draw on F
gives the same result. The start was varied: other starts supply at most B joins (F3, checked on 2,023). Every result
about the seed is about the model as frozen (F under O). Every claim about other starts is about F3 only.

## After the referee

[Referee report](referee-R1/report.md): **the STOP on the flip menu is upheld; no Block.** With its own engine (it imports
nothing from this study or THIRD-KNOT, and agrees with brute force on 38 small states under both rules) the referee
matched every number in claims 1 to 5 to the unit, replayed all 32 flip tapes and 32 blind tapes pair for pair, found F1
and F2 correct line by line, and found no counterexample to F2: none in 666 and 804 states decided by the exact table
through five births (caps three and four), nor in up to 85,669 states decided by syndromes through seven births (caps
three to six). The text above has been revised to take in the points below; where it still differs, this section holds.

- **Narrowing: the stop closes the readings tested, not the family.** The draft said "no yes/no menu of pairs read from
  the table in this family grows anything but a blind draw or a chain of doubled links". A three-name flip is such a menu.
  In the referee's exploratory probe (its own definitions, not frozen; report section 7b) T lets x and y meet when s(x)
  and s(y) are nonzero and different and some other available name z has s(z) = s(x) + s(y); the menu "F or T" with the
  named draw, cap three, seeds 1 to 16, 100 births, beats the blind draw's short share on **16 of 16** tapes (0.42 to
  0.67 against 0.33 to 0.47; linked share 0.27 to 0.56). That is the brief's GO condition, though not a G1 test. Mean
  steps apart between knots grows with births (mean over seeds 1 to 4: 2.83, 3.89, 4.74, 5.53 at 25, 50, 100, 200
  births, against the blind draw's 2.32, 2.83, 3.23, 3.67; `referee-R1/out/r1_probe3_growth.json`); four sizes cannot
  tell a logarithm from a fourth root. T alone is
  empty at the seed, so the probe's first birth is made by F: one more hand-set choice.
- **Widening in the study's favour: every other knot rule empties the flip menu from the seed.** At the seed the table is a
  function of one count m on eight names, so F is nonempty exactly when the rule repeats with period two and is not
  constant: only the odd and even rules. Of the 88 count rules on eight names passing K1 to K3, the other 86 give an
  empty F at all 89 canonical states through three births (computed), and the even rule gives the odd rule's F at all
  2,112 states. Rules that are not count rules on eight names are outside this family and untested.
- **Precision on "tells apart".** Group separation holds (79 of 79, 5 of 5), but 3 history pairs inside those groups,
  the same 3 under both readings, have identical odd tables and so cannot be told apart by any reading of the odd table
  (194 of 197 and 45 of 48). Their W0 tables differ.
- **F3 is a sketch**, labelled so now; the referee completed its cases at cap three (report section 6) and found no gap,
  and its bound holds start for start on all 2,023 starts.
- **Corollary (iii)** (every hank has at most cap knots) had no written proof here; the referee gives one, and it shows the
  hanks form a tree, not a chain.
- **"Twin"** clashed with three earlier meanings (SPACE-ORDER-20261117-001's rewired twin, A96; GRADED-ORDER-20261126-001's
  chained twins; NEWBORN-FACTS-20261209-001's and RELATION-ROUTES-20261209-001's twin kinds) and is replaced by "taken
  pair", the two names one birth took.
- **Prior work.** The nearest prior reading is READ-THE-NEXT-SIX-20261212-001
  ([decision](../READ-THE-NEXT-SIX-20261212-001/decision.md)): at a cap of two holders, a disjoint family of proposed births
  can happen together exactly when some missing word stays missing under every combination of their pair flips, and an
  exchange of two names is scored by the share of missing words it moves. That reads the law's table by existence ("some
  missing word stays missing"). The flip menu asks instead whether a double flip is a symmetry of the whole table; at a
  cap of two holders it allows every pair (F2's corollary).

## After the closing advice

The advisor (Opus 5.5 at max effort, standing in for Fable 5.2; [question](advisor_close_question.md),
[answer](advisor_close_answer.md)) was given the referee's probe before ranking. Its ranking replaces the author's table
above: (1) three-name flips as a frozen study, Payoff 1/3, Concreteness 3/3, run to 6,400 births with F-or-T and T alone as
arms and F and the blind draw as calibrations, stopping when the increments of mean steps apart per doubling do not rise
and the growth has more than one large group; (2) the obstruction paper alongside, Payoff 2/3, Concreteness 3/3; (3) G19,
line B544; (4) G6, folklore linear algebra only. Its odds: steps apart keep growing like a logarithm 0.9; a fixed number of
directions at most 0.03.

What it said about T, and my checks against the records:
- **Not a 2-tree.** Every tape has births at d = 0 (27 to 46) and at d ≥ 2; on seed 16, 15 at d = 2, 21 at d = 3 and 2 at
  d = 4. Checked in `referee-R1/out/r1_probe3.json`: correct.
- **Increments of mean steps apart per doubling** are 1.05, 0.86 and 0.79 (the referee's 0.8 for the second rounds 0.856
  down). Checked from `referee-R1/out/r1_probe3_growth.json`: 1.054, 0.856, 0.789. A fourth root would need them to grow
  about 1.19-fold per doubling; they shrink, which leans against it, though an early transient is not excluded.
- **Short share among births at d ≥ 1** under F-or-T is 0.65 (seed 16) to 0.98 (seed 1). Checked: 0.646 to 0.982.
- **T merges classes of the quotient only when it spends both names** (the quotient is divided by a + b, and z's class
  becomes zero, closed for good); a birth spending neither adds a free generator, one spending one name keeps the
  dimension. By hand; not checked here. It implies that the key fact behind F2 and F3 (no birth changes the syndrome of a
  name it does not take) fails for T.
- **F's first birth is not a scaffold**, since every pair of seed names gives the same state up to renaming (the seed's
  rule treats its eight names alike): correct by inspection. The scaffold is F's use after birth 1, and T alone (F used
  only when T is empty) is the shrunk menu.
- **FOUR-RECEIVERS-20261216-001 has no decision record:** checked, it has `turnover.md` but no `decision.md`.
- Its hand estimate that births spread across all ages of knots (so steps to the seed stay of order the logarithm) is not
  checked.

## Correction after the paper draft

"Weighting pairs by counts gives nearly the same weight to every pair" and "draws weighted by counts" among the readings
closed (above) are narrowed: counts of joint states are within 33/32, but counts of missing words spread by up to about
1.6 at four births (THIRD-KNOT's `referee-R1/out/press.txt`), and no growth weighted by counts was run, so that reading is
bounded at the states sampled, not closed. Logged as a Narrowing in `docs/CORRECTIONS.md`.
