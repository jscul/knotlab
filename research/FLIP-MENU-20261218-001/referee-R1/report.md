# Referee R1: FLIP-MENU-20261218-001 (the flip menu)

**Verdict: the STOP on the flip menu is upheld. There is no Block.** Lemmas F1 and F2 are correct line by line. Every
number in claims 1 to 5 that I recomputed with code of my own matches the finding to the unit. I found no counterexample
to F2: no state grown from the seed under the flip menu lets two names with different holders meet, in 666 states (cap
three) and 804 (cap four) decided by the exact table through five births, and in 58,297 to 85,669 states (caps three to
six) decided by syndromes through seven births. Before the record is used I recommend one narrowing of the stop's scope,
one addition that widens it in the study's favour, and four smaller fixes:

1. **Narrowing: the closure of "the knot-and-table family" is wider than the evidence.** The finding says "no yes/no
   menu of pairs read from the table in this family grows anything but a blind draw or a chain of doubled links". The
   three-name flip, which the finding itself names as untested, is such a menu. In an exploratory probe of mine (not
   frozen; definitions in section 7), the flip menu together with three-name flips makes births at d ≥ 1. Its short
   share, the brief's stop measure, is 0.42 to 0.67 against the blind draw's 0.33 to 0.47: above on **16 of 16** tapes,
   which under the brief's rule would be a GO. So the evidence closes L1, the flip menu F and count weights, not the
   family. That sentence must be cut or restricted to L1 and F, and the G1 checkpoint should name three-name flips as
   open. Also, the three-name flip alone is **empty at the seed** under the odd rule: every seed name has the same
   syndrome, and three equal nonzero syndromes never sum to 0. "It already lets a seed name meet a fresh name of the
   first born knot" holds only after a first birth made by another menu, which is one more hand-set choice for
   direction 2.
2. **Addition: every other knot rule empties the flip menu from the seed.** The finding treats only the odd rule, the
   even rule and W0. Of the 88 count rules on eight names that pass K1 to K3 (W proper, nonempty, and meeting {m, m+1}
   for every m from 0 to 7), only the two parity rules give a nonempty flip menu at the seed. This is proved in section 7
   and computed. At all 89 canonical states through three births the flip menu is empty under all 86 other rules, and
   under the even rule it equals the odd rule's at all 2,112 states. So on "other rules", the stop's scope is closed:
   from the seed, F either never starts or is F under the odd rule.
3. **"Tells apart every group" needs one precision.** It holds as group separation: 79 of 79 and 5 of 5 groups hold two
   or more different flip menus. But 3 history pairs inside those groups (the same 3 under both readings) are not told
   apart: 194 of 197 and 45 of 48. Their odd-rule tables are identical, so no reading of the odd table can separate them.
   Their W0 tables differ.
4. **F3 is called a proof in the evidence-class line but a sketch in the preregistration.** I checked its case analysis
   at cap three and found no gap (section 6), and its bound holds start for start on all 2,023 starts. Label it one way.
   Corollary (iii), that every hank has at most cap knots, is asserted but not proved in the record. A proof is in
   section 3.
5. **"Twin" clashes with the records.** It is not in the glossary. It already means three other things:
   SPACE-ORDER-20261117-001's rewired twin of a weave (`docs/ASSUMPTIONS.md`, A96),
   GRADED-ORDER-20261126-001's "chained twins", and NEWBORN-FACTS-20261209-001's or RELATION-ROUTES-20261209-001's "twin
   kinds" and "follower twins". Use a phrase such as "the two names one birth took", or ask the advisor for a word, as
   the words rule requires.
6. **Smaller points.** F's growth is a *tree* of small hanks, not a "chain" (a knot can carry several hanks). The
   nearest prior reading is not cited: READ-THE-NEXT-SIX-20261212-001's joint flips of proposed pairs inside the missing
   list (section 9).

| Claim | Verdict | Note |
| --- | --- | --- |
| 1. F1 proved; F = S on 922,413 pairs at 2,112 states | Upheld | Proof checked line by line. My count engine, with no linear algebra, gives 0 disagreements on all 922,413 name pairs. Legal pairs 163,650 = 118,336 + 26,680 + 18,634 at d = 0, 1, 2 |
| 2. 79 of 79 groups; 5 of 5 under reading 2 | Upheld; precision (item 3) | 194 of 197 and 45 of 48 history pairs told apart. The other 3 have equal odd tables. Worked case reproduced: knot pairs (1,2), (3,4) and (1,4), (2,3), all at d = 2; 201,326,592 missing words |
| 3. F2 proved; 1,600 births at d = 0 at caps 3 and 4; short share 0 against 0.33 to 0.47; STOP | Upheld | Proof checked line by line; corollary (iii) proved here. All 32 flip tapes replayed birth for birth (same pairs, same d); exact F = S along each tape's first 7 or 8 states; blind tapes replayed (cap 3: 0.33 to 0.47; cap 4: 0.36 to 0.56); 0 of 16 at both caps |
| 4. 95 of 2,112 reachable, none with a pair at d ≥ 1; W0 empty at all 2,112; cap 2 every pair legal | Upheld | F's own histories are 95 states. All are in the 2,112, and they are exactly the states where I1 and I2 hold. Under W0, F is empty and the table depends on every available name at all 2,112. At cap 2, every pair is legal at all 203 states |
| 5. F3 held on all 2,023 four-birth starts (at most 13 births at d ≥ 1) | Upheld; labelling (item 4) | B and births at d ≥ 1 equal the study's start for start; 7,609 in all; maximum 13 |
| 6. Deviations disclosed; frozen stop unchanged | Upheld | Hash matches; every evidence output postdates the freeze; F2 fixes the verdict whatever the deviations |
| Scope of the stop | Narrowed (item 1), widened (item 2) | Three-name flips pass the stop measure in a probe; every other knot rule gives an empty menu |

Code: `referee-R1/code/` (my engine `engine.py` imports nothing from the study's `bench/` or THIRD-KNOT's
`variant.py`). Outputs: `referee-R1/out/`. Every run was capped at 8 GB, and all but one finished in under 10 minutes.
The exception was a tape run with exact checks through eight births, which was too slow at cap four. I stopped it
after about 14 minutes, at 20 of 32 tapes (`out/r1_tapes_first_attempt_cut.log`; all 20 agree), and reran each cap
separately, cap four with exact checks through seven births.

## 1. My code and its check against brute force

- **Count engine (any rule W).** A knot sees a word only through its count of ones. So whether a word on the available
  names is allowed depends only on p, the vector of per-knot counts of available ones. The table is then a boolean array
  G over prod_v [0, n_v]: G(p) holds when some reachable spent-name contribution t has p + t in W at every knot.
  - Flipping x and y keeps the table when, on the set P′ of count vectors the other available names can reach,
    G(p′) = G(p′ + h_x + h_y) and G(p′ + h_x) = G(p′ + h_y). Here h is a holder indicator.
  - Flipping x alone keeps the table when G(p″) = G(p″ + h_x) on the set reachable without x.
  - L1 is "some p′ has both words of (00, 11) missing, or both of (01, 10)".
  - Missing words are counted with binomial weights.
- **Rule S by spans (no basis of checks).** x and y have equal syndromes when χ(H(x)) + χ(H(y)) lies in the span of the
  spent names' holder indicators; s(x) = 0 when χ(H(x)) does. This uses my own echelon basis keyed by lowest bit, with
  canonical remainders.
- **Against brute force** (every word, every spent assignment, `code/r1_brute.py`): on the 38 canonical states with at
  most 24 available names, under both the odd rule and W0, I checked missing counts, the flip menu and L1 on 608 class
  pairs per rule. There were 0 mismatches (`out/r1_brute24.json`, `out/r1_brute.json`).
- **The state list.** I regenerated THIRD-KNOT's enumeration with my engine (canonical histories, L1-legal under W0,
  cap three). It has 1, 1, 6, 81 and 2,023 states and equals the study's `hist4_w0_list.jsonl` as a set
  (`out/r1_states.json`).

## 2. Lemma F1, line by line

- **"A word u is allowed when ... ΛA u = b with b_i = |λ_i| mod 2."** Correct. Under the odd rule the full system is
  M u = 1. Its projection onto the available names is the set of u_A for which A_S u_S = 1 + A_A u_A is solvable. Over
  the two-element field that holds exactly when every λ in the left kernel of A_S (a check) gives λ·(1 + A_A u_A) = 0
  (the literature's Fredholm alternative). The parenthesis "the checks are all the constraints the projection leaves"
  is this fact.
- **"If inconsistent, the table is every word and F is empty."** Correct: every flip then keeps the table, including a
  single flip.
- **"Otherwise one coset of D; flipping Z keeps the table iff 1_Z ∈ D, i.e. Σ_{z∈Z} s(z) = 0."** Correct. A flip is a
  bijection of all words, so it keeps the missing set exactly when it keeps the allowed set. Translating a coset by z
  keeps it exactly when z ∈ D.
- **"Z = {x, y} and Z = {x}: s(x) = s(y) ≠ 0."** Correct.
- **Even rule.** Correct: b = 0, always consistent, the same D. Checked: F under the even rule equals F under the odd
  rule at all 2,112 states (`out/r1_scope.json`).
- **Consistency on histories (the advisor's argument).** Correct. In a nonempty set of knots, the latest-born knot's
  fresh names have no other holder inside the set. So M has full row rank, and also rank(ΛA) = c. Computed: the
  missing count equals 2^L − 2^(L−c) at all 2,112 states.

## 3. Lemma F2 and its corollary, line by line

- **Under I1, I2 every legal pair shares a holder.** Correct. One-holder names of v carry e(v), which is nonzero and
  unique by I1. A name with two or more holders and nonzero syndrome shares its class only with its partner, and that
  class is no knot's vector (I2). Names with syndrome 0 meet no one.
- **Birth on two own names of v.** Correct. The new knot k holds no spent name, so the checks are the old ones (with
  λ_k = 0) plus {k}. In that basis e′(w) = (e(w), 0), e′(k) = f, and every syndrome of a name not taken is unchanged.
  The fresh names have syndrome f; x and y have e(v) + f. Only names held by k have last coordinate 1. e(v) + f is not
  f (e(v) ≠ 0) and is no knot's vector. The old pairs keep their syndromes, which no new name carries. One step is
  implicit in the record: I2 for the *old* pairs after the birth. It holds for this reason.
- **Birth spending a taken pair.** Correct. The two new columns are equal and each has a 1 in row k, so the rank rises by
  one and c is unchanged. Each old check extends uniquely with λ_k = λ(H), so e(k) = s(x), nonzero and no knot's vector
  by I2. Only x and y carried s(x), so k's fresh names form a class of their own. The other pairs keep their syndromes,
  all different from s(x).
- **Cap four (the pair stays available).** Correct, as in the first case with a new check {k}. Equal holder sets mean
  the two names are spent together or not at all.
- **One own name with a name of two or more holders: never legal.** Correct by I2.
- **The key fact behind F2 and F3.** In both cases the old checks extend with fixed values on k, so no birth changes the
  syndrome of a name it does not take. The record uses this throughout. It deserves one line.
- **Corollary.** (i), (ii) and (iv) follow directly. For (i) the record needs that names with equal holders have equal
  syndromes, which is trivial, and that every name with two or more holders has its partner, which holds because births
  take same-holder pairs. (ii): c = 1 + births on own names, K = 1 + births, S = 2 × spending births.
  - **(iii) is not proved in the record. A proof:** at cap three every spent name is one of a pair held by {v, a, b},
    where a took the pair from v and b spent it; at cap four it is {v, a1, a2, b}. Each such set is one hank, the
    literature's K_{3,2} or K_{4,2}. A knot is a later member (a or b) of at most one such set, because its birth took
    one pair. Join each set to its first member v and to its later members. Every set has one first member, and every
    knot is a later member at most once. So this graph has no cycle (each vertex has at most one way back, and the
    member indices increase). The hanks are exactly these sets, which hold cap knots each, and they form a tree. This is
    why "chain" should read "tree".

## 4. Claims 1 to 4 recomputed (`code/r1_states.py`, `code/r1_spot.py`)

- **E1.** At all 2,112 states, F (count engine, odd rule) ≠ S (spans) on 0 of 922,413 name pairs. F allows 163,650
  pairs: 118,336, 26,680 and 18,634 at d = 0, 1, 2.
  - Pairs with different holder sets: 789 at d = 0, plus every pair at d ≥ 1.
  - States with a pair at d ≥ 1: 1,649, of which 2 at two births, 50 at three and 1,597 at four.
- **J.** Reading 1 has 1,906 groups, 79 of two or more (196 histories), and 79 separated. Reading 2 has 2,007 groups,
  5 of two or more (21 histories), and 5 separated. The keys are THIRD-KNOT's referee keys. Item 3's untold pairs:
  (1,2),(1,3),(2,9),(3,9) against (1,2),(1,9),(2,3),(3,9), and its two reorderings (`out/r1_j_untold.json`). In each
  pair the available classes and odd tables are equal and the W0 tables differ.
- **The worked case.** Two checks in each history. F pairs born knots (1,2) and (3,4) in one history and (1,4) and (2,3)
  in the other, all at d = 2. Under the odd rule, 201,326,592 = 2^28 − 2^26 missing words (190,576,656 under W0).
- **Reach.** F's own canonical histories through four births are 1, 1, 3, 13, 77 states (95). All are among the 2,112,
  and they are exactly the 95 where I1 and I2 hold (by spans). None has an F-legal pair at d ≥ 1. Cap four: 107
  states, 0 such pairs. Name pairs: 39,094 at cap three and 48,167 at cap four, as in the study.
- **W0.** F is empty at all 2,112 states, and the table depends on every available name at every one of them. At the
  seed: 126 missing words, and the double flip takes the all-zero word (allowed) to a word with two ones (missing).
- **Cap two.** 1, 1, 3, 18 and 180 states (203). Every pair is legal at every one (exact F), with 43,642 pairs at
  d ≥ 1, as in the study.
- **Tapes** (`code/r1_tapes.py`; `out/r1_tapes_cap3.json`, `out/r1_tapes_cap4.json`). With the named draw on S
  (`random.Random(seed)`, the study's calls), all 16 tapes at cap three and all 16 at cap four came out pair for pair
  and d for d as the study's. Every birth is at d = 0.
  - No state on any tape has an S-legal pair at d ≥ 1.
  - The exact F equals S at the first 8 states of each cap-three tape (128) and the first 7 of each cap-four tape (112).
  - The blind draw replayed equals THIRD-KNOT's tapes pair for pair. Its short shares are 0.33 to 0.47 at cap three and
    0.36 to 0.56 at cap four, so the flip menu is above on 0 of 16 at each cap.

## 5. Looking for a counterexample to F2 (`code/r1_scope.py`, `out/r1_scope.json`)

A counterexample would be a state reachable from the seed under F where F lets two names with different holders meet,
or two names at d ≥ 1. None found:

- **Exact table** (count engine, odd rule; legality and children by the exact F): every canonical history through five
  births, 666 states at cap three and 804 at cap four. There is no such pair, and F = S at every one.
- **Rule S** through seven births: 58,297 states at cap three, 81,288 at four, 85,232 at five and 85,669 at six. There is
  no such pair.
- The enumeration takes one history per choice of holder classes. Names within a class are interchangeable for the
  table and for growth, so this covers every history up to renaming.

## 6. F3 and the other starts (claim 5; `code/r1_f3.py`, `out/r1_f3.json`)

- **Recomputed.** I grew each of the 2,023 four-birth starts under S with `random.Random(1)` to 100 births and computed
  B with spans and the amended M0. Births at d ≥ 1 are within B on 2,023 of 2,023. B and the births at d ≥ 1 equal the
  study's start for start. There are 7,609 such births in all, from 1,564 starts, with a maximum of 13.
- **The argument at cap three, completed.** By the key fact of section 3, syndromes of names not taken never change, so
  classes change only through the taken names and the fresh ones. The cases:
  - A birth on two one-holder names (a new coordinate f) turns them into a pair whose syndrome only they carry, sharing
    k, so d = 0 thereafter.
  - Spending such a pair adds two columns whose sum lies in the old span (the two holder sets were equal in the
    quotient), so the rank rises by one and e(k) = s(x).
  - Spending one name x of X0 against a one-holder y gives e(k) = s(x). y's syndrome becomes s(y) + e(k) = 0, so y
    meets no one again, and k's six fresh names may join a mixed class (the 6|X0| term).
  - Pairs inside M0 are used two at a time.
  I found no gap. Write these cases out, or call F3 a sketch checked on 2,023 starts.
- **GS is correctly labelled** a check of F3, not evidence about F's own growth: F cannot reach these starts, and
  A347 (a supplied start counts as a sample only if it is possible under the law) therefore excludes them.

## 7. The scope of the stop

**(a) Other knot rules: closed, in the study's favour.**
- At the seed, the table is a function of one count m of ones on eight names.
  - Flipping two seed names keeps it iff [m ∈ W] = [m + 2 ∈ W] for m = 0..6.
  - Flipping one keeps it iff [m ∈ W] = [m + 1 ∈ W] for m = 0..7.
  - So F is nonempty iff W is periodic with period two and not constant, i.e. W is {1,3,5,7} or {0,2,4,6,8}.
- A count rule passes K1 to K3 on one eight-name knot iff it is proper, nonempty, and meets {m, m+1} for each m (K2:
  forgetting one name leaves the other seven unconstrained). There are 88 such rules. Computed: only those two have a
  nonempty F at the seed. At all 89 canonical W0/L1 states through three births, F is empty under all 86 others.
- Rules that are not count rules on eight names (knots of another size, rules that tell names apart) are outside this
  family and untested.

**(b) Three-name flips: open, and they pass the stop measure in a probe.**
- **Definitions** (mine, not frozen; `code/r1_probe3.py`, `out/r1_probe3.json`).
  - Under the odd rule, flipping x, y, z keeps the table iff s(x) + s(y) + s(z) = 0. I checked this against the exact
    table on 808 class triples along two tapes, with 0 disagreements (`out/r1_probe3_check.json`).
  - T: x and y may meet when s(x) and s(y) are nonzero and different and some other available name z has
    s(z) = s(x) + s(y), so that no smaller flip inside {x, y, z} keeps the table.
  - The menu is F or T, with the named draw, cap three, seeds 1 to 16 and 100 births.
- **T alone** is empty at the seed (menu empty at birth 1).
- **F or T, against the blind draw.** On every tape the short share is above the blind draw's, the brief's GO
  condition:

| Measure | F or T | Blind draw |
| --- | --- | --- |
| Short share (d = 1 or 2) | 0.42 to 0.67 | 0.33 to 0.47 |
| Tapes above the blind draw | 16 of 16 | — |
| Linked share (d = 1) | 0.27 to 0.56 | — |
| Births at d = 0 | 27 to 46 per tape | — |

- **Steps apart.** The mean number of steps apart between knots grows with the number of births
  (`out/r1_probe3_growth.json`, seeds 1 to 4). The mean over seeds rises by 1.1, 0.8 and 0.8 at the three doublings.
  This fits the advisor's guess of a logarithm (the literature's random 2-tree), but four sizes cannot tell a
  logarithm from a fourth root.

| Births | 25 | 50 | 100 | 200 |
| --- | --- | --- | --- | --- |
| F or T | 2.6 to 3.0 | 3.5 to 4.3 | 4.7 to 4.8 | 5.5 to 5.6 |
| Blind draw | 2.3 to 2.4 | 2.8 to 2.9 | 3.2 to 3.3 | 3.6 to 3.7 |

- **What this means.** Passing the short-share measure is the brief's GO condition. It is not a G1 test: it shows that
  this reading closes short cycles more often than the blind draw does, nothing about the shape of what grows. But it
  refutes the finding's general sentence (item 1). The probe changes the evidence behind direction 2's Payoff 1/3,
  which rested on the advisor's unchecked guess, so the orchestrator should put it to the advisor before the directions
  are ranked.

**(c) What the evidence closes.** These yes/no readings in this family grow nothing but a blind draw or a tree of
doubled links:
- L1 at cap two (the note's Theorem 4) and at cap three or more (THIRD-KNOT), as the finding reports; I did not
  recheck these;
- F at caps three to six under the odd and even rules (F2, checked to seven births);
- F under every other count rule on eight names, which is empty from the seed;
- draws weighted by counts (THIRD-KNOT's close; not rechecked).

Three-name flips, and menus that combine flips of several sizes, are not closed.

## 8. Deviations and the freeze (claim 6)

- `sha256(preregistration.md)` = f898d154…457f094, as in `bench/out/FROZEN.txt`. The file time is 08:52:22Z, and the
  earliest evidence output, `own_hist_cap3.jsonl`, is from 08:52:45Z. The freeze still rests on file times, since the
  file was not committed (disclosed).
- `gen_hist4.py`, `equiv_odd.py` and `flip_states.py` (new) changed at 08:53:56Z to 08:54:06Z, after the freeze.
  Deviation 1 discloses all three. They are memory changes: my independent regeneration gives the same state list, and
  my engine gives the same E1 and E2 numbers.
- Deviation 2 (a deleted timing output) and deviation 3 (scripts added after the freeze) cannot change the verdict.
  F2, proved before any run, fixes it, and every added check agrees with my recomputation.
- The preregistration's pre-freeze runs (the smoke test, the depth-three W0 table, the seed-99 timing tape) are
  disclosed. Prediction 2's 0.7 was, by the author's statement, written before the depth-three table was seen.

## 9. Words, prior work, publication hold

- **Words.**
  - "Twin": see item 5.
  - "Doubled link" and "linked" are THIRD-KNOT's frozen words for d = 0 and d = 1. Classical "link" means several closed
    ropes, so a gloss "a birth on two names that already share their holders" would help, but this is inherited.
  - "Free face", "cokernel" and "zeroth homology" each appear once, marked as the literature's, as the rule allows.
  - No unweighted typical or rare.
- **Prior work** (`track.py objects`, to 2026-12-18, excluding this record).
  - "Flip menu" and "syndrome": no prior record.
  - Nearest: READ-THE-NEXT-SIX-20261212-001 ("a common missing word predicts which legal births work together": joint
    flips of proposed pairs inside the missing list). Also COMMON-SETTING-20261215-001 ("reversals" that flip both
    letters, as tests of a relation) and UNTOUCHED-GROUPS-20261212-001 (simultaneous changes after a payment). All read
    the law's table at cap two by existence ("some missing word stays missing"). None asks whether a double flip is a
    symmetry of the whole table. Cite READ-THE-NEXT-SIX once and say how F differs.
  - The syndrome reading is standard coding theory, cited as such.
- **Publication hold.** Under the odd rule the flip menu is linear algebra over the two-element field (polynomial,
  long known). Under other rules it was decided exactly only on states of at most a few knots. Nothing bears on SAT,
  factoring or cryptography. Agreed.

**Corrections:** none against a claim that has left its session. Items 1 to 6 concern this unrefereed finding. Item 1
is a Narrowing of the finding's closure sentence and of its G1 checkpoint, to fix before either is used.
**Goals:** none moved by the referee. The proposed G1 checkpoint should read "the flip menu reads joins on the law's
tables but grows only doubled links; under every other count rule it never starts; three-name flips remain open (a
probe passes the short-share measure)".
**Assumptions:** none added. Among the finding's proposed scaffold entries, the odd rule as the knot rule can now say
that every other count rule on eight names gives an empty flip menu from the seed (item 2).
**Scaffolds:** the probe's menu (F or T), its minimality condition and its draw are my hand-set choices and test only
the scope claim. Claims 1 to 6 do not depend on them. My engine's canonical enumeration takes the lowest names per
holder class, as the study's does; the table and growth are blind to names within a class.
