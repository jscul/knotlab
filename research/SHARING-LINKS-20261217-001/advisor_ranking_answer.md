[advisor · models used: claude-fable-5-2 · refused edits: 0 · cost $6.55 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

**Status.** Everything below is by hand from the files cited; I ran nothing. Every "never" or "none" is `unverified` unless marked checked. BEYOND-EIGHT, on which most of this rests, has only review within the project (`decision.md` 34; no referee folder; WHOLE-CHOICES `referee-R1/report.md` 339 says "not re-refereed") — checked in the record.

## A. Ranking

| Rank | Direction | Payoff | Concreteness | First step → stop when | Goal |
|---|---|---|---|---|---|
| 1 | **Four groups: divided six ways or seven?** (replaces "separations that cross") | 2/3 | 3/3 | Rank of every division at 16 names and in the 20-name draws 3 and 4 → a rank-two division outside the predicted list, or four names with exactly two pairings; otherwise write the lemma | G1, A97 |
| 2 | **Free-fermion form as a theorem** | 2/3 | 3/3 | One skew matrix built from the tree for the 12-name table, then the three 16-name tables → first pattern that does not match; otherwise the proof at every size | G16, G19; settles row 1's check |
| 3 | Forbidden modulo p | 0–1/3 | 3/3 | Park | none |

Ranks 1 and 2 tie on score and are independent as runs, so run both in parallel. They are not independent as evidence: both fall if the reduction is wrong. If only one runs, take rank 1, since it is the one that bears on G1.

Shared first step for both: build the tree from the rule network (`reduction/proof.md` 26–35) and compare its table with `words.py` exactly at 12, 16 and 20 names.

Why rank 1 is 2/3 and not 3/3: I put a positive (four groups divided exactly six ways) under one in ten at one bit. The expected result is a proved negative for the whole odd-or-constant and even family. The missing table keeps of a block of rules only one parity site, so any distance built from separations of the present is a tree of hubs. That says what a plane would need: a rule whose blocks do not collapse to parity, or a reading of more than the missing table.

## B. Predictions to freeze for rank 1

1. **16 names, all three states.** The rank-two divisions are exactly the 16 single names and the tree links (2, 3 and 2 of them). No two cross, so the registered 16-name search returns "none".
2. **20 names, draws 3 and 4 (390,600 words).** The four rules lie in one block, which gives a parity site on four groups of 4, 5, 5 and 6 names. Rank-two divisions are the 20 names, the 4 links, and the three pairings of the groups. The pairings cross one another and no single rule's removal makes them. The other six draws have 4 links and no crossing.
3. **Every four names, every state.** The pairings of rank two number 0, 1 or 3, never 2. The same at rank ≤ 3 and ≤ 4, with less confidence.
4. **Draws 3 and 4** have different rule networks (a block with a chord; a ring with two doubled links) and equal tables under a renaming.
5. **The triple double (1,2),(3,4),(5,6)** has 411,120 words and a T site on four; its pairings have rank three.

What a referee presses first:
- **The definition of one bit.** Row classes differ by side from three up. At the seed, names 1 and 2 against the other six give three distinct rows and four distinct columns. Freeze rank over the rationals.
- **Divisions not aligned with the tree.** No lemma on record says they exceed two classes. I computed one case (four classes).
- **The reframing.** The registered test was "crossing", which comes out positive at 20 names. "Six or seven" must be frozen before the run.
- **Why six.** Lines divide four points of a plane in general position in exactly six of the seven ways (the literature's Radon theorem). All three pairings alone is not the opposite of a plane: a point inside a triangle of three others has them. The parity site on four has seven of seven, because every single group is also a separation.
- **Divisions that cut two parts.**

## C. Your three suspicions

**1. Separations.** Upheld by hand, with refinements.
- The local equations of `proof.md` 26–35 reproduce all six word counts of the bench log: 1,920; 28,704; 27,900; 390,600; 401,760; 417,600.
- Sites at 16 names: old-old and fresh-fresh are C7–C6–C7; old-fresh is one parity site on three with C6, C6, C7. No P or Q site of degree four.
- At 20 names, P on four occurs in the bench's own draws 3 and 4. The bench's `cut_check` removes one rule, so it cannot see the three pairings.
- No Q site before four payments; the first T site is the triple double.
- P and Q give two classes for every grouping of branches, T gives three, C three or four. All site tables are symmetric in their places (C within and outside its mask), so no order of a ring survives inside a site.

**2. Free-fermion form.** I found no hole in the argument; four corrections.
- The seed is a C site with the full mask (`proof.md` 71), not T. T needs one zero entry and no cancellation. C needs one zero entry and one vanishing sub-Pfaffian. Masks smaller than the site (C7 at 12 names) are untested.
- "At most one filling" is of the tree's bits (lines 33, 59, 65), which is what the argument needs. I checked those lines.
- The pattern is the missing table. A payment intersects cofactors (`words.py` 58–63), a "for all", not a contraction. So closure under payment comes from the theorem, and no fixed update of the matrix should be expected.
- "Never holds an answer in three" fails for parity: old-fresh has a parity site on three groups. "No copying of a letter" already follows from fixed parity of each part (line 8). What the form adds is exchange for all missing words; so far it is proved only for those with the fewest ones (PRICE-THE-SWITCH `exchange/proof.md` 3). That would decide row 1's check by proof.

**3. Modulo p.** Park it.
- Fillings by parity alone number 2^n in every history of n payments, so the power of two says nothing about the meeting pattern.
- After one payment, (odd, odd) has two fillings and (000000, 000000) has three, so the tables modulo 2 and 3 do differ.
- The law's prices never read these counts.
- A sharper form, at 1/3: do the counts tell draw 3 from draw 4?

## D. Scaffolds for `docs/ASSUMPTIONS.md`

- **Rank 1.**
  - Separations are divisions of the living names of one part.
  - Measured by the rank over the rationals of the missing table, with threshold two.
  - Read from missing words only.
  - The plane criterion (six of seven) is taken from the literature.
  - States: all to 16 names, the eight bench draws and the triple double at 20.
  - Existence claims need no weighting; any "typical" claim needs the frozen draw (`words.py` 166).
  - If divisions are reduced by exchanging names issued by one rule, that symmetry is a scaffold too.
- **Rank 2.**
  - The field is the rationals.
  - A base word is chosen (existence does not depend on it).
  - One supplied matrix per site.
  - An order of the names is fixed; it is immaterial to the pattern given single fillings.
- **Modulo p.** The primes 2 and 3; the counts are of fillings of spent names, which depend on the history beyond the present.
- **All three.** BEYOND-EIGHT's theorem and the eight-name law.

I added one consultation entry and one standing fact to the hivemind, both `unverified`.
