# Referee R1: FAMILY-SHAPE-20261210-001 (is the count-once family the three-part stages?)

**Verdict: confirmed with fixes.**

- **The reads reproduce exactly.** I reread all 250 drawn members at 21, 27 and 30 names, plus the 100 pilot members at 18 and 24, with my own code. For every member these agree with the records:
  - whether it is exactly three-part;
  - how many splits work (always 1: 269 of 269 three-part members);
  - the fewest knots missing a split.
- **The confined count is sound.**
  - The base formula is exact.
  - The identity inside X × Y × Z holds exactly at every level at 6 and 9 names.
  - out_exact6.json reproduces exactly.
  - An exact count at 9 names confirms both the authors' ladder and mine within 0.3 bits.
  - My own ladder at 21 names reproduces tri_21_7-7-7 and tri_21_6-7-8 within 0.15 bits per split.
- **The reading holds for 24 to 30 names when it is stated as shares.** Exactly three-part members are two thirds at 24, nine in ten at 27 and 73 of 75 at 30. The rest miss 1 to 9 knots of a split. "The family is the three-part stages from about 24 names" overstates the share at 24.
- **Fixes needed:**
  - **The split-switch count is wrong.** It skips switches that pass through members that are not three-part. At 21 names every chain changes split 2 or 3 times; at 27 names seed 8 changes once. So "each run keeps one split" is false at 21 and 24, and V2 fails.
  - **The citation is wrong.** arXiv:0910.2941 is Balogh and Mubayi's theorem on *cancellative* triple systems (free of F4 and F5). Faithful stages are not F4-free (52% of them at 6 names), so that theorem does not cover them. The F5-only statement is the same authors' Combinatorica 2012 paper. Their count is also ruled by systems with about n³/54 triples, not n³/27.
  - **"Each pair of names from different parts lies in a knot with chance about 3.5/n" is false.** About 4/n is the share of crossing triples that are knots. A pair from different parts lies in 1.3 knots on average, and 70% of such pairs lie in at least one.
  - **Unscored predictions.** V1 (as written), V2, V3, F1 and F4 fail; V4, V5, V6, F2 and F3 hold.

Nothing here imports the authors' modules or the counting-once study's sampler.py or ladder.py.
- I ran `ladder_tri.py` once as a black box at 9 names, through its command line, only to compare it with my exact count.
- My 21-name ladder uses my own gate in C. It is checked against the full definition of faithful on every sampled stage.

## 1. Three-part reads

**Method** (shape_check.py, maxcut.c):
- **Splits.** A split works exactly when every pair of names that share a knot lies in different parts. So the working splits are the proper 3-colourings of those pairs, divided by 3! (every knot uses all three parts). I counted them by a forward-checking search, with no SAT solver.
- **Fewest knots missing a split, for members that are not three-part:**
  - With z3's Optimize, a different solver and encoding from the authors' RC2 MaxSAT: one integer part per name and a soft "all different" constraint per knot. Every call proved optimality within its limit.
  - For one-name members exactly, with no solver. With common name h, putting any other name in h's part only loses knots. So the minimum is the knot count minus the largest cut of the pairs {a, b} with (h, a, b) a knot (the literature's max-cut), found by brute force over 2^(n−2) sides.

**Results** (all agree with split_*.json, and with mult_*.json where those exist):

| Names | Chain (start) | Exactly three-part | Splits per member | Distinct splits among its three-part members | Records' switches | Fewest missing, others |
|---:|---|---:|---:|---:|---:|---|
| 30 | seeds 1, 2, 3 (pilot) | 24, 24, 25 of 25 | 1 | 1, 1, 1 (all (9,10,11)) | – | 1, 1, – |
| 27 | 4 (sparse) | 24 | 1 | 1 (9,9,9) | 0 | 1 |
| 27 | 5 (sparse) | 19 | 1 | 1 (9,9,9) | 0 | 1–3 |
| 27 | 6 (sparse) | 24 | 1 | 1 (8,9,10) | 0 | 1 |
| 27 | 7 (one name) | 0 | – | – | 0 | 47–64 (exact by the cut) |
| 27 | 8 (on a (7,9,11) split) | 22 | 1 | **2**, both (8,9,10), one name moved at member 17 | 0 | 1 |
| 24 | seeds 1, 2, 3 (pilot) | 13, 18, 19 | 1 | **2**, 1, **2** ((8,8,8) and (7,8,9)) | – | 1–9 |
| 21 | 4 (sparse) | 14 | 1 | **4** | 0 | 1–4 |
| 21 | 5 (sparse) | 14 | 1 | **4** | 0 | 1–6 |
| 21 | 6 (sparse) | 12 | 1 | **3** | 0 | 1–4 |
| 21 | 7 (one name) | 0 | – | – | 0 | 24–38 (exact by the cut) |
| 21 | 8 (on a (5,7,9) split) | 16 | 1 | **4** | 1 | 1–8 |
| 18 | seed 1 (pilot) | 1 | 1 | 1 (6,6,6) | – | 1–7 |

**Other reads:**
- **One-name members.** Every one-name-start member at 21 and 27 names has a common name: 50 of 50.
- **Splits per member.** The instrument's pilot line "73 of 73 at 24 and 30 names" is 73 at 30 names alone. With 24 names it is 123 of 123.
- **Switches, for job.py.**
  - The bold entries come from the switch count in `job.py`. It compares only successive members that are both exactly three-part, so a change of split across a run of members that are not three-part is never counted.
  - At 21 names the changes move one name (most), three, six or seven names. For example, seed 5 at member 13 moves 7 names, and seed 8 at member 4 moves 6.
  - The 24-name switches are the ones the advisor already reported.

## 2. The confined count

**The base formula.**
- Σ_{i,j} (−1)^{i+j} C(a,i) C(b,j) ((a−i)(b−j))^c factors as Surj(c→a) · Surj(c→b). These are the ways to give each name of the largest part Z one knot, (x, y, z), so that X and Y are covered.
- At c knots every name of Z lies in exactly one knot, so the lowest level holds exactly these stages.
- Each is faithful and single-write:
  - every assignment of X ∪ Y extends;
  - each name of Z is free when its x ≠ y;
  - each knot has a name in no other knot, so no knot is implied by the rest.
- **Checks:**
  - The formula equals the lowest level of my exact enumerations at (1,2,3), (2,2,2), (2,3,4) and (3,3,3): 6, 4, 504 and 36.
  - It equals the base level of all 15 confined records (runs/files and pilot) to 10⁻⁶ bits, at the right knot count c.
  - It gives (k!)² for equal parts.

**The identity inside X × Y × Z.**
- The confined family (single-write faithful stages using every name, with all knots crossing triples of the split) is closed in both directions:
  - under removing a knot that is not implied and leaves no name bare;
  - under adding a crossing triple that keeps the stage faithful. Such a triple is never implied by the stage, so single-write is kept.
- So valid adds from level m and removable (stage, knot) pairs at level m+1 count the same pairs.
- **Exact check** (exact_tri.c, identity mode): the two counts are equal at every level for (2,2,2), (2,3,4) and (3,3,3) (identity_333.json: for example 46,063,107 both ways at level 10).

**The lemma** ("a three-part stage is faithful exactly when every unwritten crossing triple is one-colour in some state").
- **Proof.** The states with one part all 0, another all 1 and the third free:
  - show all eight words on every triple that is not crossing;
  - show the three mixed classes on every crossing triple.
- **Checked exhaustively.** At 6 and 9 names, counting by the lemma gives the same stages as the direct definition, and every leaf was rechecked in full (0 mismatches).

**6 names (parts of 2)** (exact_222.json):
- Identical to out_exact6.json: 4, 32, 62, 48, 16 stages at 2 to 6 knots, 162 in all.
- One more faithful stage, all 8 crossing triples (the literature's octahedron), is not single-write and is rightly excluded.

**9 names, exact** (exact_333.json, exact_234.json):
- **(3,3,3):** 19,316,016 single-write stages (log2 24.203), peaking at 11 knots (4,277,826). Another 670,753 stages are faithful but not single-write.
- **(2,3,4):** 3,916,216 (log2 21.901).
- **Against the ladders:**

| Ladder | (3,3,3), exact 24.20 | (2,3,4), exact 21.90 | Worst single level, (3,3,3) |
|---|---|---|---|
| Authors' `ladder_tri.py` (job's parameters, seeds 1–3) | 24.2, 23.9, 24.5 | 21.9, 21.7, 22.2 | ±0.41 up to 16 knots; +0.52 at 17; +1.18 at 18 (27 stages) |
| Mine (cladder.c, seeds 1–3) | 24.18, 24.02, 24.19 | 21.86, 21.88 | within 0.20 up to 15 knots; +0.26 at 17 |

**21 names, my own ladder** (cladder.c, compare21.json).
- **Written from the identity:**
  - a swap chain inside the crossing triples (burn 3,000, 60 samples every 150 swaps);
  - every unwritten crossing triple of each sampled stage tested for a(m);
  - r(m) sampled until 40 removable knots were seen;
  - the exact base;
  - stop 15 bits below the best level.
- **The gate** is the lemma on bitsets over all 2^20 states up to the flip. Every sampled stage, and one valid and one refused add per sample for the first three samples of each level, were rechecked against the full definition over all 1,330 triples. None of the 5,266 and 5,205 rechecks failed.

| Type | Mine, one split | Records, one split | Mine, summed over its splits | Records, summed | Peak knots, mine / records | Level differences |
|---|---:|---:|---:|---:|---|---|
| (7,7,7) | 192.23 | 192.09 | 218.22 | 218.08 | 64 / 64 | ≤ 0.90 within 10 bits of the peak (≤ 0.43 to 80 knots); 1.01 at 82 |
| (6,7,8) | 190.28 | 190.31 | 218.66 | 218.69 | 63 / 64 | ≤ 0.34 within 10 bits of the peak; 0.56 at 83 |

- So the records' 218.1 for (7,7,7) and 218.7 for (6,7,8) reproduce.
- With the other three types from the records, the five-type sum is 219.48 against the records' 219.44.
- Single runs at 9 and 21 names agree with exact or independent values within about 0.3 bits.
- The 24–30 values are only as good as the long-ladder precision found by the counting-once referee (±5–10 bits at the unconfined family). I have not re-run them.

## 3. The share

**Do the draws support "three-part from about 24 names"?** As a rising majority, yes; as "the family is the three-part stages" at 24, no.
- **Share per chain** (members exactly three-part, chains that left their start):
  - 18 names: 0.04 (one chain);
  - 21 names: 0.56, 0.56, 0.48, 0.64;
  - 24 names: 0.52, 0.72, 0.76;
  - 27 names: 0.96, 0.76, 0.96, 0.88;
  - 30 names: 0.96, 0.96, 1.00.
- **The members that are not three-part miss only a few knots:** 1 to 9 at 24, 1 to 3 at 27, 1 at 30.
- **Suggested wording:** "from 24 names most members are exactly three-part (two thirds at 24, nine in ten at 27, 73 of 75 at 30), and the rest miss one to a few knots of a split".

**The counts against the family.**
- **At 21 names the count is a real cross-check.** The family is known to about a bit there. The five-type sum, 219.4, is 0.6 to 1.6 bits below 220.0–221.0, a share of 1/3 to 2/3. The draws give 56 of 100. These are independent and agree.
- **At 24 to 30 names the family values are good only to about ±5–10 bits** (counting-once referee). The three-part count equals or exceeds them:
  - At 24, 289.3 for balanced splits alone is already above every family value (282.7–288.7). Other types add roughly 1 bit more.
  - At 30, 454.0 for (9,10,11) alone is 5–12 bits above the records and 1.7 below the referee's 455.7.
- So at 24–30 the count comparison is consistent with "most of the family" but cannot measure the share; the share rests on the draws. "Matches within the ladders' precision (a few bits)" should say ±5–10 bits.
- **Multiplicity:**
  - Every drawn three-part member has one split, so the "up to multiplicity" overcount is small for the stages the chain visits.
  - The five-type sum omits types more than two from equal. Those fall several bits per step at 21 names (218.7 → 213.1 → 211.2), so they are negligible.

**Are the draws independent enough?**
- **At 27 and 30 names the chains are not 25 draws each.** Each chain sits on one split (except seed 8 at 27, one name moved once). Its non-three-part members come in runs: seed 5 at 27 has members 14–18 missing 3, 2, 1, 1, 3, one excursion.
- **So the evidence is about 4 chains at 27 and 3 at 30, not 100 and 75 members.** Even so, every chain at 27 and 30 is at least 0.76 three-part, and the rise from 21 to 30 is clear at chain level.
- **At 21 names the chains do move between splits** (2–3 changes each), so there the members are closer to independent draws of split and shape.
- **Report chain-level shares.** The pooled shares with 25 members per chain overstate precision.

**The one-name starts that stayed one-name.**
- **Not a problem for the count.** One-name stages are counted exactly and are 26 bits (21 names) and about 40 bits (27 names) below the family, so they carry no weight under the count-once law.
- **A problem for how much the draws can say.**
  - The chain does not mix between shapes at these run lengths. F1 expected the one-name chain to leave; it did not. At 12–18 names the counting-once referee saw such chains leave within thousands to hundreds of thousands of steps.
  - So nothing guarantees that the sparse-start chains reach every heavy region. The draws show what the chain finds from sparse and three-part starts.
  - The guard against a missed heavy region is the count comparison. That is tight only at 21 names; at 24–30 it is limited by the same chain reach that limits the unconfined ladder.
- The finding should say this in its Nonclaims.

## 4. The link

**The claim that every faithful stage is free of {abc, abd, cde} holds.**
- **Proof.** Faithfulness of knot abc needs a state with a = b. In any such state c ≠ a and d ≠ a, so c = d. Then knot cde forces e ≠ c, so e = a. So (a, b, e), with e distinct from a and b, never shows a = b ≠ e, and loses two words whether or not it is a knot.
- **The archived gate's `bad_fan`** (growth.py 261–283) refuses exactly (x,y,u), (x,y,v), (u,v,w) with w outside {x, y}, which is F5.
- **Checks** (f5_census.c, f5_census.txt):
  - Over all sets of triples using every name at 4, 5 and 6 names, no faithful set holds F5 (0 of 11, 195 and 7,453).
  - None of the 425 drawn stages (18–30 names) holds F5.

**The citation needs fixing.**
- **arXiv:0910.2941 is "Almost all cancellative triple systems are tripartite"** (Balogh and Mubayi; arXiv record checked). For triples, cancellative means free of F4 = {abc, abd, bcd} and of F5.
- **Faithful stages are not F4-free:**
  - 5 of 11 at 4 names, 95 of 195 at 5, and 3,876 of 7,453 at 6 hold F4;
  - so do 22 of the 375 drawn members from other starts (all of them not three-part, since a three-part stage cannot hold F4) and all 50 one-name members.
- So that theorem's hypothesis does not cover the family.
- **The F5-only statement** ("almost all F5-free triple systems are tripartite") is the title result of Balogh and Mubayi, "Almost all triangle-free triple systems are tripartite", Combinatorica 32 (2012) 143–169, doi:10.1007/s00493-012-2657-4.
  - I checked the bibliographic record. I could not open the paper, so its definition of the triangle as F5 is from memory.
  - It may be the journal version of the arXiv paper with a stronger theorem. Cite the journal paper, and do not call the result "Theorem 1 of arXiv:0910.2941".
- **"Their count is ruled by dense systems with about n³/27 triples":** n³/27 is the most a split allows. A system counted once in their count holds about half of a near-balanced split's crossing triples, so about n³/54.

**Is it fair as an intuition?** Yes, if it is labelled as one and two cautions are added.
1. **The sizes differ in kind.**
   - The drawn three-part members write about 4/n of the crossing triples (3.8 to 4.1 /n at 21–30 names; about 0.14 n² knots). Balogh–Mubayi's count is about half of them.
   - F5 has 3 triples on 5 names. A system of about n² triples is exactly the size at which a typical system's expected number of F5 copies equals its number of triples, the "typical" taken under the weighting that writes each triple independently with share 1/n.
   - That is where "almost all F-free systems are k-part" statements switch on or off in the sparse literature. For pairs and the literature's triangle, the switch is at about n^{3/2}√(log n) pairs (Osthus, Prömel and Taraz 2003; cited from memory).
   - So the dense theorem gives no reason to expect three-part shape at 0.14 n² knots. It is a resemblance, not a mechanism.
2. **F5-freeness does not by itself select the shape at the sizes one can count exactly.**
   - At 5 names the faithful sets using every name are exactly the F5-free ones (195), and 100 of them are three-part.
   - At 6 names, 7,903 sets are F5-free, 7,453 faithful, and only 3,955 and 3,505 of them are three-part.
   - So the three-part shape is a property of the count at larger n, not of the forbidden pattern alone.

The finding's sentence "with the step-by-step gate's refusal pattern playing the role of F5" is fair. "Yet ... the same shape appears" should keep the word intuition next to it.

**Words.**
- In finding.md, "3-graphs on n labelled vertices" uses classical names inside a statement of the literature's theorem. That is acceptable if it is marked as theirs.
- But the classical names appear several times: "3-partite (tripartite) 3-uniform hypergraphs", then "3-graphs", "3-partite" and the paper's title. The glossary allows a classical name once. Suggested: name it once ("the literature's 3-partite 3-uniform hypergraphs"). Then write the theorem in the program's words: "counting each labelled system of triples once, almost all F5-free systems are three-part".
- "Almost all" there names its weighting (each labelled system once); say so.
- "Chance about 3.5/n" names no weighting, and the sentence is wrong anyway (see Fixes).
- I found no words from a space of two or three dimensions in finding.md or instrument.md. "star" appears only as a code label in draw.py and job.py.
- The advisor's entry uses classical names (triangle-free in a title, Pasch, K(2,2,2)). That is fine in the hivemind; on the site each should be marked once.

## 5. The frozen predictions

| # | Prediction | Records and my reads | Score |
|---|---|---|---|
| V1 | 27 names: exactly three-part ≥ 80% | Pooled over the five chains 89/125 = 71%; without the one-name chain 89/100 = 89% | **Fails as written**; holds for the chains that left their start |
| V2 | 27 names: each seed keeps one split through the second half | Seeds 4, 5, 6 keep one. Seed 8 moves one name at member 17, which the records' switch count misses. Seed 7 has no split | **Fails** |
| V3 | 27 names: ≥ 2 of 3 sparse seeds on (8,9,10) | Seed 4 (9,9,9), seed 5 (9,9,9), seed 6 (8,9,10). analysis.json lists (8,9,10) for seed 5 only because MaxSAT's best split for its members that are not three-part has that type | **Fails** (1 of 3) |
| V4 | 21 names: exactly three-part 15% to 55% | Pooled 56/125 = 44.8% (sparse 40/75 = 53%) | Holds |
| V5 | 27 names: splits per drawn three-part member exactly 1 | 89 of 89 | Holds |
| V6 | 27 names: (8,9,10) per split 0.5 to 3 bits below (9,9,9) | 331.68 − 328.96 = 2.72 bits (single runs) | Holds |
| F1 | 27 names: ≥ 4 of 5 chains ≥ 80% three-part, the one-name start among them | 0.96, 0.76, 0.96, 0.00, 0.88: three chains, the one-name start not among them | **Fails** |
| F2 | 21 names: pooled share 20% to 70% | 44.8% | Holds |
| F3 | 27 names: five-type sum within 5 bits of the family | 367.7 against about 369 (referee) and 353.8–370.3 (records) | Holds (weak: the family is good to ±5–10 bits) |
| F4 | 27 and 30 names: (k−1, k, k+1) the largest type | At 27, (9,9,9) 366.82 > (8,9,10) 366.54, a 0.28-bit gap inside single-run noise. At 30 only (9,10,11) was read | **Fails** at 27; untested at 30 |

## Fixes to finding.md

1. **Answer and title.** State shares instead of identity: about two thirds of members exactly three-part at 24 names, about nine in ten at 27 and 73 of 75 at 30, the rest one to a few knots off a split. "From about 24 names on, the family is the three-part stages" overstates 24.
2. **"Each pair of names from different parts lies in a knot with chance about 3.5/n" is wrong.**
   - In the drawn three-part members about 4/n of the crossing triples are knots: 3.8–4.1/n at 21–30 names, 0.13 to 0.19 of them.
   - A pair from different parts lies in 1.3 knots on average, and about 30% of such pairs lie in none.
   - Suggested: "each crossing triple is a knot with share about 4/n".
3. **"Each run keeps one split through its second half"**: true at 30 names and for three of the four three-part chains at 27. False at 24 (two of three chains change once) and at 21 (every chain changes 2–3 times). Fix the switch count in job.py/analysis (compare each three-part member with the previous three-part member) and re-derive the table.
4. **"Matches the whole family within the ladders' precision (a few bits)"**:
   - the family values at 24–30 are good to about ±5–10 bits;
   - the three-part count equals or exceeds them at 24 and 30;
   - so the comparison is consistent but the share rests on the draws, read per chain.
5. **The 12- and 18-name rows** are balanced splits only. Say so where the shares "an eighth to a sixteenth" are drawn; other types add roughly 1–2 bits.
6. **The link:**
   - cite Combinatorica 32 (2012) 143–169 for F5 alone, not Theorem 1 of arXiv:0910.2941, which is the cancellative (F4 and F5) theorem and does not cover faithful stages, which hold F4;
   - change n³/27 to about n³/54;
   - add the two cautions of §4;
   - mark classical names once.
7. **Nonclaims:** add that the chain does not leave one-name stages at 21 and 27 names. So the draws show what the chain reaches from sparse and three-part starts, and the guard against a missed heavy region is the count comparison, tight only at 21 names.
8. **Score the frozen predictions** (table above).
9. **The instrument's pilot line "73 of 73 at 24 and 30 names"** is 73 at 30 alone. It is frozen, so note it in the finding: 123 of 123 at 24 and 30.

## Could not check

- **Confined ladders at 24, 27 and 30 names.** My C gate keeps all 2^(n−1) states, which is too large above about 22 names. I re-ran only 21 names, two types, one seed each. The 27- and 30-name counts, and V6 and F4, rest on the records' single runs.
- **The unconfined family at 21–30 names.** It is taken from the counting-once records and their referee.
- **Whether the sparse-start chains miss another heavy region.** Only a global estimator would show it; none exists above 12 names.
- **The states beyond 2^a + 2^b + 2^c − 3 at 27 names, the one-step identity on the draws, and the share identity at 18 names.** The authors list these as not run.
- **The Combinatorica paper's text.** Its definition of the triangle and its exact theorem were not opened (paywalled). The arXiv record of 0910.2941 was read.
- **Faithfulness of the drawn members themselves**, which I did not recheck above 9 names. The counting-once referee validated the archived gate.

## Files (all in research/FAMILY-SHAPE-20261210-001/referee-R1/)

- shape_check.py, maxcut.c → shape_30.json, shape_27_21.json, shape_24_18.json: three-part reads.
- exact_tri.c → exact_222.json, exact_234.json, exact_333.json, identity_234.json, identity_333.json: exact counts, the lemma, the identity.
- cladder.c → ladder9/, ladder21/ (c777_s21.json, c678_s21.json and their .log files), and compare21.py → compare21.json: my confined ladder.
- authors_ladder9/: `ladder_tri.py` run as a black box at 9 names.
- f5_census.c → f5_census.txt: F5, F4 and three-part counts at 4–6 names.
- report.md: not written (the write was refused); the text above is its content.

Compute: every run took one core. The longest were the two 21-name ladders, about 9 minutes each, run in parallel under `prlimit --as=8589934592` with a 1,200 s limit.

*Saved by the thread from the referee's reply (its own write of this file was refused).*
