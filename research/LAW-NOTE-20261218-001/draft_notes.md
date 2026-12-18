# Draft notes: LAW-NOTE-20261218-001, "What the Law Can See"

Files in this folder: `what_the_law_can_see.tex` and `.pdf` (12 pages, no LaTeX warnings), `README.md`,
`CITATION.cff`, `replay.py` (standard library; about five minutes in full, `--quick` under one minute),
this file and the brief. Nothing was committed and nothing under `publication/` was touched. Links in the
PDF point to knotlab at commit `ea6e3a2571781969c524b9d9dca6beb3f85b119f` (the local knotlab HEAD). LINK-COUNT-20261217-001
is not in knotlab, so the draft names it without a link ("a record not yet public").

## What each section rests on

| Draft | Statement | Source (file and line) | Status |
| --- | --- | --- | --- |
| 01 | Lemma 0 (filling) | ODD-EXCEPTIONS-20261211-001/messages/proof.md 25 ("Necessity", first paragraph) | proved in the draft |
| 01 | Lemma 1 (meeting) | COMBINE-AGAIN-20261215-001/words.py 54–67 (`pay`), 106–128 (`menu`) | proved in the draft |
| 01 | Lemma 2 (one exception, any exceptions of the other parity) | ODD-EXCEPTIONS-20261211-001/messages/proof.md 74–96 ("Parity with arbitrary exceptions"); audit/review.md 15 | prior work, reviewed; proof in the draft |
| 01 | Theorem 1 (local tables) | BEYOND-EIGHT-20261215-001/reduction/proof.md 12–35; re-derived in MENU-TREE-20261218-001/referee-R1/report.md 158–166 | proved in the draft |
| 02 | Theorem 2, Corollary 1 | SHARING-LINKS-20261217-001/freefermion.md 3–27 (statement), 30–90 (proof) | proved; refereed (SHARING-LINKS referee-R1) |
| 02 | Lemma 3 (node lemma, any number of places) | SHARING-LINKS-20261217-001/referee-R1/report.md 97–120 (fix 5, "sketch for the authors to check") | written out in the draft from the sketch |
| 03 | Theorem 3 (rules of one parity) | immediate from Lemma 2, so already in ODD-EXCEPTIONS (11 Dec); sketched again in KEEP-LINKS-20261218-001/advisor_stop_answer.md 17–33 | prior work; proof in the draft |
| 03 | Theorem 4 (every rule with K2) | ODD-EXCEPTIONS-20261211-001/messages/proof.md 7–43; review in audit/review.md 5–9 | proof rewritten in the draft; prior work, reviewed |
| 03 | Corollary 2 (growth reads the table) | words.py 106–128, 54–67, 152–171 (named chance line 166; issue-labelled origins 168) | proved in the draft |
| 03 | Ring of a block | JUNCTION-ORDER-20261217-001/referee-R1/report.md 156–186 (ring well defined); order.md 39–45 | cited; example replayed |
| 03 cont. | Proposition 1 (two odd blocks) | KEEP-LINKS-20261218-001/advisor_grow_answer.md 18–23 (the mechanism, unverified there); referee-R1/report.md 107–121 (`mech.log`) | **proved here** |
| 03 cont. | Example A, B and the 32-name pairs | KEEP-LINKS-20261218-001/referee-R1/report.md 79–106; referee-R2/report.md 58–64 | replayed |
| 03 cont. | Growth samples | KEEP-LINKS-20261218-001/scan.md 52–86; bench/grow_checks.log 1–9; referee-R2/report.md 71–150 | replayed exactly (same draws) |
| 04 | Theorem 5 (menu) | MENU-TREE-20261218-001/menu.md 7–50; referee-R1/report.md 134–203 | proved; refereed |
| 05 | Full-state counts | LINK-COUNT-20261217-001/preregistration.md 1–15; bench/pairs_checks.log; bench/pairs.jsonl | computed values only, replayed |
| 06 | G1 paragraphs | Theorem 4 and Corollary 2; section 05 | interpretation, kept to what the theorems say |

The draft uses no part of BEYOND-EIGHT's reduction beyond lines 12–35. Theorem 4 does not use BEYOND-EIGHT at all.

## What I proved that was only sketched

- **Theorem 3.** This was the advisor's sketch (advisor_stop_answer.md 24–33). The draft proves it from Lemma 2.
  The note's referee found that Lemma 2 in this generality is already ODD-EXCEPTIONS's "Parity with arbitrary
  exceptions" (messages/proof.md 74–96). So Theorem 3 was already a theorem, and the draft now credits it
  there.
- **Lemma 3** at any number of places. This was the SHARING-LINKS referee's sketch. The draft fixes the choice of
  X and the pair {i, j}, checks that z' is nonempty and avoids both of i and j, and states where
  irreducibility and the density of rational matrices are used. The replay checks the construction only up to
  eight places (67 kinds); the referee checked 264 kinds up to twelve.
- **Proposition 1** and the by-hand argument that A and B have one table under the law. The advisor stated this
  as a reading (advisor_grow_answer.md 18–23), and the referee checked it at one count vector.
- **Theorem 5's step from arc consistency to a solution.** The draft constructs the solution outward on the
  tree, so the citation is not needed for the proof.

## Found wrong or incomplete in the sources (for the corrections log)

1. **"Proved for 46 knot rules, scanned for the rest" understates what is known.** ODD-EXCEPTIONS-20261211-001
   (messages/proof.md 7–43, reviewed in audit/review.md 5–9) already proves the result for every rule with K2.
   It certifies a missing word by tests at knots and blocks that read only the labelled block tree. So all 88
   knot rules read only labelled blocks, and so does any K2 rule not fixed by counts or on ordered places. The
   understatement is in:
   - KEEP-LINKS-20261218-001/decision.md 10, 22 and 26, and the relayed report at 61 and 70;
   - KEEP-LINKS-20261218-001/scan.md 44–48 and 109–110;
   - KEEP-LINKS-20261218-001/advisor_close_answer.md 43.

   Suggested verdict: **Not a block** (the theory under test gains). The replay checks it name for name under
   all 88 rules on 544 groups through 28 names, and on 3,665 random K2 systems, with a control that fails
   without K2.
2. **KEEP-LINKS-20261218-001/advisor_stop_answer.md 41** says: "two bounded knots could act together as a cut
   inside a block. For these 42 rules the no-go rests on the scan alone." Theorem 4 refutes the first sentence
   for every K2 rule. Line 72, "an order on a knot's places can reach growth only through a mixed rule", is
   also wrong. An order reaches the table only through which places of a knot lie in which block, whatever the
   rule's parities. Suggested verdict: **Narrowing** of a relayed advisor claim.
3. **KEEP-LINKS-20261218-001/referee-R1/report.md 134** states as a conjecture "every knot rule's table, name for
   name, is a function of the labeled blocks". It was already a theorem (ODD-EXCEPTIONS, 11 December).
   Suggested verdict: **Not a block**.
4. **The "ordered knots" direction is ruled out in its stated form.** The direction appears in
   MENU-TREE-20261218-001/advisor_close_answer.md 40–45 ("Only ordered rules whose missing words take both
   parities could read inside a block") and as #4 in KEEP-LINKS-20261218-001/decision.md. Under growth that
   reads only the missing table, Theorem 4 shows that no K2 rule, ordered or not, reads which knots of a block
   are linked. A rotation-invariant rule could still separate draws 3 and 4, but only through which of a
   knot's places were spent into which block, a label the construction supplies. It could never do so through
   the ring. This is a narrowing of a recommended next direction, not of a published result.
5. **Word conflicts with the glossary (not errors of fact).**
   - SHARING-LINKS and JUNCTION-ORDER use "junction" for a parity table of the block tree
     (JUNCTION-ORDER-20261217-001/order.md 15–16). The glossary's "Junction" means a knot of a growing structure.
   - The records use "block" in graph theory's sense, while the glossary's "Block; descent" is lesson 4.8's
     block of addresses.

   The draft avoids "junction". It marks "block" once as graph theory's word, not lesson 4.8's. The glossary
   may want a row in "One word, one meaning".
6. **Small count conventions.** SHARING-LINKS freefermion.md 54 says "All 94 cases with at most eight places".
   The SHARING-LINKS referee counts 74 types. The replay counts 67 kinds of "every even set except one or two
   given nonempty sets" up to renaming, by (places, sizes, overlap), and treats the all-even table separately
   with its proof. These are different conventions, not an error. Do not mix the numbers.

I found no error in BEYOND-EIGHT's lines 12–35, in freefermion.md's gluing step, or in MENU-TREE's forcing and
emptiness cases. The replay rederives each of them.

## What a referee should press first

1. **Theorem 4 and its scope.** Check the necessity step: two disjoint sets that meet every one-letter pair of
   an interface are its parity classes, and the components of the multigraph without v combine independently.
   Then check the block step (b). Next check that every system the draft applies it to is connected, with each
   spent name in two different knots. Finally check that "growth reads only the missing table" holds for the
   variant laws mentioned in section 06: ordered places, other rules, the named chance.
2. **Lemma 3's density argument.** The generic Pfaffian of size at least four is irreducible, and the
   perfect-matching witness lies in V. The two-set case with |D| = 2, where j lies outside D, is the
   delicate one.
3. **Proposition 1 and the by-hand equality of A and B under the law.** This argument uses that every knot but
   the seed lies in one block.
4. **The replay engine under rules other than the law's.** It relies on `node`'s assertion that two missing
   words never differ in one letter. That holds for every K2 rule by Lemma 0. The replay never runs a rule
   without K2 through the diagram engine.
5. **Numbers that are cited and not replayed.**
   - The SHARING-LINKS 24-name and 80-birth checks.
   - KEEP-LINKS's 387 of 412 non-knot rules.
   - The MENU-TREE referee's seeded runs.

## Changes after the note's referee (referee-R1/report.md)

The referee upheld every theorem and found no Block. Its fixes, as applied:

1. **Theorem 5's table.** The table now has the row for a spent knot with three even blocks (2, 2, 4). That
   knot has three rows, 011, 101 and 110, and forces nothing alone. One received 0 forces two 1s, and two
   received 0s are a contradiction. This is the seed's kind in the 13-birth example. "All other knots allow at
   least six rows" was false for it; the claim now reads "every knot with four or more places", which is
   MENU-TREE's scope. The replay asserts the new row and the claim that every knot with three or more available
   names allows every row (it computed that before, without asserting it). The wrong sentence never left its
   session, so no corrections entry is needed.
2. **"Representable is more than an even delta-matroid".** Kazda, Kolmogorov and Rolínek were cited for this, and
   their example does not show it. The draft now cites the bases of the Fano matroid instead, through Bouchet's
   correspondence. The same non sequitur stands in **SHARING-LINKS-20261217-001/referee-R1/report.md 265–267**.
   Log it with verdict **Not a block**: the claim stands, and only its support was wrong. Kazda et al. stays in
   the draft, cited for the co-independent definition (their Definition 61).
3. **Upper bounds only.** The cover table and the README table now say "at most". The law reads at most the
   parity of each count, and at some spent knots not even the block. Section 06 says "can at most tell", and
   the full-state margin is scoped to the seven 20-name histories.
4. **Attribution.**
   - Lemma 0 is ODD-EXCEPTIONS's "Necessity". Lemma 2 (general form) and Theorem 3 are its "Parity with
     arbitrary exceptions".
   - Lemma 1 comes from `words.py`.
   - The status and authorship lines are corrected: the note has now had an independent AI referee.
   - Feder (2001) is cited: a rule with K2 is a co-independent delta-matroid, and edge problems with such rules
     are tractable. Theorem 4 adds the form of the certificate.
   - Cai and Gorenstein (2014) is cited for the matchgate–Pfaffian equivalence.
   - Corollary 2 now says that the chance summed over issuing knots also agrees, since the issuing knot of a name
     is one of the labels.
5. **README and replay.**
   - README result 4: only {0,1,3,5,7} and {1,3,5,7,8} have one constant exception. Proposition 1 covers those
     two, and the other four separate A and B by computation. The weighting is named.
   - The replay now asserts every total it prints: 55,555 or 2,881 states, 200,960 words, 67 kinds, 5 and 18
     states, 1,920 words and 3,686,400 pairs, 544 groups and 2,079 histories, 9 kinds, 66 kinds,
     1,492,433 / 1,353,280 / 0 (or 58,043 / 55,554 / 0), and round 3. The README's claim that every number is
     asserted is therefore now true.
6. **Words.**
   - "side(s)" is replaced by "component".
   - "chord" is marked once as the literature's word: one more link, between two knots that are not next to
     each other on the ring.
   - Each study label is said once: the draft's last page and the README list what each record holds.
   - The abstract says "every nonempty missing table".
   - "Almost never" now names its samples and weighting.
   - No glossary row was added: the coordinator is consulting the advisor on "block".
7. **Lemma 3's four gaps.**
   - Z = ∅ is handled by the matrix of ones.
   - In the one-set case, V is the linear space a_ij = 0.
   - The density of rational points is justified: Pf A[z'] is linear in each entry, so solving for one entry
     parametrizes V rationally.
   - The witness matching is now constructed in each case. When z' ⊊ S ⊇ {i, j}, j ∉ z' is paired with a member
     of z' other than i. When z' ⊊ S and not both of i, j lie in S, a member of z' is paired across. When
     z' ⊄ S, i is paired away from j.
8. **More places with the "proved for 46, scanned for the rest" understatement** (the referee's list, for item 1
   above):
   - docs/RESEARCH_GOALS.md 9096 (the public G1 checkpoint);
   - tickets/KEEP-LINKS-20261218-001.json status, and the tracker/OBJECTS row;
   - MENU-TREE-20261218-001/advisor_close_answer.md 53, and advisor_source_answer.md 38 and 43;
   - WEAVE-ROOTS-20261218-001/advisor_close_answer.md 53;
   - KEEP-LINKS-20261218-001/advisor_close_answer.md 38.

   Item 4's narrowing concerns MENU-TREE advisor_close_answer.md 41.

## Changes after the advisor's closing check

1. **Section 06 names three exits from Theorem 4:**
   - a next step that reads more than the missing table;
   - a rule without K2;
   - a spent name held by more than two knots. Lemma 0 and Theorem 4 both use two holders. The note cites
     Feder (2001, "Fanout limitations on constraint systems") for that restriction, and claims nothing more from
     the paper.
2. **The claim about weighting pairs by full-state counts is removed.** The draft had said that a growth weighting
   pairs by full-state counts would read inside a block. Under the law, a birth on (i, j) gives each full state
   32 + [x_i = x_j] completions. In the ring history (1,2),(3,4),(9,15), a linked pair therefore outweighs an
   unlinked one by a factor of only 1 + 7.11e-6. The note now says that such a weighting would need an
   amplification set by hand. The replay asserts the identity 2Z' = 64Z + Z + C on one linked and one unlinked
   birth, and asserts the factor.
3. **Words.**
   - *Hank* replaces graph theory's "block" throughout the note, the README and the replay's printed messages. It
     is the advisor's proposed word, marked "not yet in the glossary". It is defined at first use, in the abstract
     and in section 01: a largest set of spent names any two of which lie on one cycle of knots, a spent name on
     no cycle being a hank alone. It is the literature's block, or biconnected component.
   - The parity table at a hank is the *hank table*.
   - "Block" now appears only where the literature's word is given.
   - "Junction" is not used. It appears only inside the label JUNCTION-ORDER.
   - The replay's code keeps the literature's name in its identifiers, and a comment says so.
   - No glossary row was added; that is the coordinator's step.

## Replay record

The full run (`python3 replay.py`, under a memory cap of 8 GB) passed every assertion in 308 s after the referee fixes and the closing check (it asserts every printed total). Its output is
saved in `replay.log`. The quick run (`--quick`) passed in 57 s. The growth samples reproduce KEEP-LINKS's
16 tapes per rule draw for draw: the first pairs for seed 1 are (3,6), (2,8), (7,13), (21,23), (29,19), as in
`bench/grow/W013578_s1.jsonl`.
