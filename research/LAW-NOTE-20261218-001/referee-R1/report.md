# Referee R1: "What the Law Can See" (LAW-NOTE-20261218-001)

**Verdict: every theorem is upheld. There is no Block.** Four statements need narrowing or new attribution: the
case table of Theorem 5, the source cited for "representable is more than an even delta-matroid", the "Yes" column of
the summary tables, and the novelty claimed for Theorem 3. These fixes, and the smaller ones below, are needed before
the draft goes to John. I read every proof line by line. I ran the replay (quick and full) and recomputed the
note's main numbers with code of my own (`code/`, `code/results.log`).

| Statement | Verdict | Note |
| --- | --- | --- |
| Lemma 0 (filling), Lemma 1 (meeting) | Upheld | Lemma 0 is ODD-EXCEPTIONS's "Necessity" paragraph |
| Lemma 2 (one exception) | Upheld | In this general form (any exceptions of the other parity) it is ODD-EXCEPTIONS's section "Parity with arbitrary exceptions", reviewed in its audit. It is not BEYOND-EIGHT's, which has constant exceptions only |
| Theorem 1 (local tables) | Upheld | Matches BEYOND-EIGHT reduction/proof.md 12–35 |
| Theorem 2, Corollary 1 | Upheld | The Kazda–Kolmogorov–Rolínek sentence is a non sequitur (below) |
| Lemma 3 (node lemma, any number of places) | Upheld | Four short gaps in the presentation (below) |
| Theorem 3 (one-parity rules) | Upheld; narrowed as new | Immediate from Lemma 2, and so already in ODD-EXCEPTIONS (11 December). Subsumed by Theorem 4 |
| **Theorem 4** (every K2 rule reads only labelled blocks) | **Upheld** | Every step checked (below) |
| Corollary 2 (growth reads the table) | Upheld | The origins chance is also a function of the labelled block tree |
| Proposition 1, histories A and B by hand | Upheld | The README overstates which rules it covers |
| Theorem 5 (menu) | Proof upheld; case table narrowed | One kind is missing from the table, and the sentence "at least six rows" is false for that kind |
| Full-state counts | Upheld | Recomputed independently |

The study labels used below are records of the program. ODD-EXCEPTIONS-20261211-001 holds the parity certificate for
missing words. BEYOND-EIGHT-20261215-001 holds the local tables. SHARING-LINKS-20261217-001 holds the free-fermion form.
KEEP-LINKS-20261218-001 scanned the 510 count rules. MENU-TREE-20261218-001 holds the menu by propagation.
JUNCTION-ORDER-20261217-001 holds the ring of a block. LINK-COUNT-20261217-001 holds the full-state counts.

## 1. Theorem 4, line by line

- **Necessity, (v, B) fixed.** 𝒟 is the set of assignments of I that extend into D(v,B). By Lemma 0 it meets every
  pair of assignments of I that are one letter apart: apply Lemma 0 to the component D(v,B) with the differing name
  free. That component is connected, and the names joining it to v occur in it once.
  - The other components can be filled, by Lemma 0, since each has at least one free link to v.
  - 𝒜 meets every one-letter pair by K2 at v.
  - 𝒜 and 𝒟 are disjoint, since a common member completes x.
  - Each pair therefore has exactly one member in each set. So a ∈ 𝒟 ⇔ a⊕e_i ∉ 𝒟 for every i, which makes 𝒟 one
    parity class (I is nonempty) and 𝒜 the other, whatever was fixed elsewhere. **Correct.**
- **Test (a).** The components of G − v share no names except those they offer to v. So every row with parity y_vB on
  each group extends into all of them at once. **Correct.**
- **Block step (b).** Removing B from the incidence tree leaves one part per v ∈ B. These parts are disjoint, so their
  fillings are independent, and each v's allowed slice on B is the class 1 + y_vB.
  - B's links form a connected multigraph, every link with two different ends. Its parity system is solvable exactly
    when Σ(1 + y_vB) = 0.
  - A solution would complete x, so Σ y_vB = |B| − 1. **Correct.**
- **Converse.** There is one disagreement per knot and an odd number of agreements per block. Each link is counted
  twice in a block, so the parities of the actual assignment sum to zero there. That needs n + b distinct incidences,
  and the tree has n + b − 1. **Correct.**
- **Hypotheses where the note applies the theorem.**
  - The law's histories are connected, and every spent name lies in two different knots: its maker, and a later knot
    that spends it.
  - The replay's random systems are connected by a spanning tree of links between different knots.
  - Every rule that passes K1–K3 on its own places has K2, which is the same condition as no two missing rows being
    one letter apart.
- **"Reads only the table."**
  - In `words.py`, `menu`, `pay` and the named chance (1/a + 1/b)/n (line 166) are functions of the table.
  - Under any rule W, the next table is a function of the old table, the pair and W, including when the rule's
    places are ordered.
  - The origins chance (line 167) reads `issue()`. The issuing knot of an available name is, however, a label of
    the labelled block tree. So under "same labelled block tree" the origins chance agrees as well. The exclusion in
    "Exact scope" matters only for comparisons up to renaming, as in JUNCTION-ORDER.
- **My own check** (`code/thm4_check3.py`, networkx blocks, brute force).
  - Systems: 20,716 random connected systems with arbitrary K2 rules on 3–6 places, not fixed by counts.
  - Each was re-paired inside its blocks with every place's block kept: 0 tables changed (4,601 had a proper nonempty
    table).
  - Control with rules that may fail K2: 2,940 of 20,716 changed.

**Known mathematics to cite once.** A relation with K2 (no two missing rows one letter apart) is exactly a
*co-independent* delta-matroid: Feder, "Fanout limitations on constraint systems", TCS 255 (2001), and Kazda et al.
2019, Def. 61. Any such relation satisfies the exchange axiom. Feder proved that edge CSPs with these constraints are
tractable. Theorem 4 adds the form of the certificate, which reads only the labelled block tree.

## 2. Theorem 3 and Lemma 2

Lemma 2's proof is correct and needs no K2: parity counting, the solution component by component, and the end of
the least subtree with the even count in its component.

Theorem 3 follows at once. But Lemma 2 in this generality, with any set of exceptions of the other parity, is
ODD-EXCEPTIONS messages/proof.md 74–96, upheld in its audit/review.md ("For parity with compatible exceptions..."). So
Theorem 3 was already a theorem on 11 December, not "proved here".

- Credit ODD-EXCEPTIONS for Lemma 2 and Theorem 3.
- Correct the Status line, "Lemmas 0–2, Theorem 1: BEYOND-EIGHT's first section". Lemma 0 is from ODD-EXCEPTIONS,
  Lemma 1 from `words.py` and Lemma 2 from ODD-EXCEPTIONS.
- Correct the authorship line to match.

## 3. Lemma 3

I checked these steps and found them correct:
- the choice of X and {i, j};
- X ∈ F;
- that z′ = D Δ {i,j} is nonempty, differs from {i,j} and never holds both i and j (both cases, |D| ≥ 4 and |D| = 2);
- that the variety does not involve a_ij;
- that the generic Pfaffian is irreducible;
- the witness matchings;
- the pivot back, which needs ∅ ∈ F.

My code checked the combinatorial steps for all 5,214 ordered pairs (z1, z2) with p ≤ 7. It also built exact
supports at p = 9 and 10 for 30 tables (mod 2^61 − 1), independently of `node_matrix`.

Gaps to close in the text:
1. Z = ∅ is not treated. Point to the all-ones matrix.
2. In the one-set case, name the variety V = {a_ij = 0}.
3. "Rational variety" needs its reason: Pf A[z′] is linear in each entry, so solving for one entry parametrizes V
   rationally, and the rational points are dense. The referee's sketch said this, and the draft dropped it.
4. Show that the witness matching exists. When S ⊇ {i, j} with z′ ⊊ S, pair i with a member of z′ other than j.
   When z′ ⊄ S, any matching that does not pair i with j works.

## 4. Proposition 1, A and B

- At a spent knot the rows are the even y other than 0 and μ, with μ = e_B1 + e_B2. That table is exactly
  {y even : y off B1, B2 ≠ 0}, which is invariant under flipping both odd bits. The one-exception rules {0,1,3,5,7} and
  {1,3,5,7,8} each exclude a single row. **Correct.**
- By hand, A and B:
  - Each non-seed knot lies in one block, so y = 1 + q_v = |x_v|.
  - The seed's blocks hold 3, 3 and 2 of its places, so its table is y_even = 1 with the odd pair of bits summing to
    one, and the sum is automatic.
  - y_even = q of knot 3 in both histories.
  - The block equations hold automatically for the sum-defined y. **Correct.**
- Independent engine (`code/tensor_law.py`, a numpy tensor with one axis per name, sharing no code with `words.py`):
  - A and B have equal tables with 51,894,000 missing words.
  - Exactly the six named rules separate them.
  - The missing counts are 89,602,656 and 13,893,386.
  - At 32 names, (12,27) is legal and (12,33) is not under {0,2,4,6,7} and {1,2,4,6,8}.
  - Under the law both pairs are legal and the table is fixed by swapping knots 4 and 5.
- README result 4 says "Six rules with one exception keep the difference". Only two are rules with one exception
  ({0,2,4,6,7} misses counts of both parities). Proposition 1 covers those two; the other four separate A and B by
  computation.

## 5. Theorem 5

The proof is correct: the system is Berge-acyclic, generalised arc consistency (GAC) implies a solution, and for
Boolean bits GAC is the same as the propagation.

The case table is incomplete, and one sentence is false. The kind *l = 0 with three even blocks* (counts 2, 2, 4) has
3 places and only 3 rows, {011, 101, 110}. It forces nothing on its own. One received 0 forces its other two bits to 1,
and two received 0s are a contradiction.
- The draft omits this kind and says "All other knots allow at least six rows of their full table".
- MENU-TREE menu.md 17 scopes that claim to "four or more places". The replay's own assertion is scoped the same way
  (`l + d >= 4`).
- This is exactly the seed's kind in the draft's 13-birth example. I checked that example by hand: knot 1 is spent
  in blocks of 2 and 6 places and forces a 0 into the seed; knot 2 has one name in an odd block and an even block and
  forces a second 0; the contradiction comes in round 3.
- **Fix:** add the row, and restore "four or more places".

The other 65 kinds are as stated (`code/knot_kinds.py`). The replay computes `transparent`, the check that every knot
with l ≥ 3 allows every row, but never asserts it.

## 6. Theorem 2, citations

The draft writes: "Being representable is more than being an even delta-matroid: Kazda, Kolmogorov and Rolínek (2019)
give even delta-matroids of arity six that are not matching-realizable." This does not follow. A matching-realizable
delta-matroid is representable through the Tutte matrix. Their Appendix A example, which fails their Lemma 59, is
itself the Pfaffian support of a rational ±1 skew matrix (`code/kkr_rep.py`). So it shows only that representable
delta-matroids include more than the matching-realizable ones.

The claim itself is true, and the right source is the following.
- The bases of the Fano matroid form an even delta-matroid on 7 elements that no rational skew matrix represents.
- Twisting by a base B forces the matrix into the form [[0, C], [−C^T, 0]], because pairs inside B or outside it are
  not feasible.
- Then Pf A[X ∪ Y] = ±det C[X, Y], so [I | C] would represent the Fano matroid over Q.
- This is Bouchet's correspondence (1988); the Vámos matroid gives an example over every field.

The same non sequitur is in SHARING-LINKS referee-R1/report.md 265–267. Log it as a correction with verdict
**Not a block**: the claim stands, and only its support was wrong.

The other citations are correct:
- Bouchet 1988 (nonsingular principal subsets of a skew matrix form a delta-matroid).
- Tucker 1960 (principal pivot).
- Bravyi 2005 (QIC 5).
- Freuder 1982.
- Beeri, Fagin, Maier and Yannakakis 1983.

Valiant 2002 is acceptable for matchgates. The exact equivalence between matchgate signatures and Pfaffian minors is
better cited to Cai and Gorenstein (2014).

## 7. Summary tables and section 06 (overstatement)

The page 1 table and the README table answer "Yes" for "Which names are still available at each knot" and "Which
knots share a block; their places there". The note proves only upper bounds: the table is *a function of* the
labelled block tree.
- Under the law only m_vB mod 2 enters (Theorem 1; the draft's own page 3). So "how many places each has there" is
  not read beyond its parity.
- No lower bound is proved. Even block membership is lost at some spent knots (Proposition 1), and possibly elsewhere
  (KEEP-LINKS referee: 7 of 8 separations involve no spent knot).
- Section 06's "Such a law can tell which knots share a block and how many places each has there" should read "can
  at most tell".
- Rephrase the column as "The table is at most a function of", with the law's entry reading "parity of the counts".

Also in section 06, "a wide margin" is computed on the seven 20-name histories only, and prediction 6 was not run.
Scope it to those histories.

## 8. Numbers and replay

- **Replay.** Quick: passed in 58 s. Full: passed in 403 s, with a concurrent job running. The output is line for
  line identical to the recorded `replay.log` (`code/replay_*.log`).
- **Numbers against their records.** Every number I traced matches its cited record:
  - KEEP-LINKS scan and referees: 387 of 412; 51,894,000, 89,602,656 and 13,893,386; growth 98/2/0, 0/14/10 and
    278/75/90, which equal 17.4, 4.7 and 5.6 in 100.
  - MENU-TREE menu.md; SHARING-LINKS (24 names, two primes at 80 payments).
  - LINK-COUNT bench/pairs.jsonl and its preregistration.
- **Independent recomputation.** I recomputed Z, C and the pairing sums (`code/check_counts.py`).
- **Links.** Every `\source` link exists in knotlab at ea6e3a2.
- **Counts of kinds.** The replay's 67 kinds plus the seven all-even tables for p = 2..8 give the SHARING-LINKS
  referee's 74 (its node_check.log). This confirms draft note 6: different conventions, not an error.
- **Assertions.** The README says the script "asserts every number the draft marks computed". Several numbers are
  only printed, never asserted: 55,555 states; 67 kinds; 5 + 18 states; 3,686,400 pairs; 544 and 2,079; 9 kinds;
  66 kinds; 1,492,433, 1,353,280 and 0; round 3. They are correct in the log. Add asserts, or reword the README.

## 9. The author's list of source errors (draft_notes.md)

1. **Right, and incomplete.** ODD-EXCEPTIONS already covers all 88 rules. The same understatement ("proved for 46,
   scanned for the rest", or "supported by the scan") also appears in these places:
   - docs/RESEARCH_GOALS.md 9096 (the public G1 checkpoint);
   - tickets/KEEP-LINKS-20261218-001.json status, and the tracker/OBJECTS row;
   - MENU-TREE advisor_close_answer.md 53 and advisor_source_answer.md 38, 43;
   - WEAVE-ROOTS-20261218-001/advisor_close_answer.md 53;
   - KEEP-LINKS advisor_close_answer.md 38;
   - the report sent to John (decision.md 61, 70).

   The verdict Not a block is right.
2. **Right.** advisor_stop_answer.md 41 is refuted by Theorem 4. Line 72 is wrong as stated: an ordered one-parity
   rule with position-dependent exceptions also reads which places lie in which block, and no rule reads more than
   that. The verdict Narrowing is right.
3. **Right**, Not a block.
4. **Right in substance.** Log it as a narrowing of a recommended direction (MENU-TREE advisor_close_answer.md 41).
5. **Right.** The glossary's "Junction" is a knot, and its "Block" is lesson 4.8's block of addresses. Using "block"
   about eighty times for graph theory's block gives the word a second meaning. Per the words rule, consult the
   advisor and add a row under "One word, one meaning" before the note goes out.
6. **Right** (see §8).

## 10. Words

- "side(s)" (lines 131, 169, 290) is reserved by the glossary for the owner's words. Use "component", which the
  draft already uses as its definition.
- "chord" is a two-dimensional word, used six times unmarked for a link of a block off its ring. Mark it once as the
  literature's word, or say "a ring with one more link".
- The study labels in the README and the body are never said once to be records of the program, with what each did.
- README result 4 and section 03's "almost never" should name the weighting: KEEP-LINKS's draw, 16 samples of 100
  births.
- Abstract: "every *nonempty* missing table".
- No other words from two- or three-dimensional space are used for the program's own objects. "Junction" appears
  only in the label JUNCTION-ORDER, and "ring" agrees with the glossary.

## 11. Prior work and publication hold

- **Prior work.** `track.py objects` (to 2026-12-18, excluding this record) finds ODD-EXCEPTIONS/1 ("A unique parity
  certificate for every missing word"), MENU-TREE/1, SHARING-LINKS/2, KEEP-LINKS/1 and JUNCTION-ORDER/1, all
  credited. Nothing found anticipates Corollary 2 or Proposition 1 beyond the KEEP-LINKS advisor's reading, which
  the draft credits.
- **Publication hold.** These are edge CSPs with co-independent delta-matroid constraints, tractable since
  Feder 2001. Nothing in the note amounts to an efficient general method for SAT, factoring or cryptography.

**Corrections:** two found by this referee, for the log.
- SHARING-LINKS referee-R1/report.md 265–267 (Kazda et al. cited for representable ⊋ even delta-matroid): Not a block.
- The draft's Theorem 5 table and its "at least six rows" sentence: fix before release; it has not left its session.

**Goals:** none moved by the referee.
**Assumptions:** none added.
**Scaffolds:** the replay's growth draw (KEEP-LINKS's weighting) is a scaffold of the samples only. The theorems do not
use it.
