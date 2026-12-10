# Referee R1 report: ORDER-FREE-20261210-001, part 1 (lemmas, census, gate, locality by names)

**Verdict: confirmed with fixes.**

I recomputed every number below with my own code. Each one matches the study exactly:
- the census on 4, 5 and 6 names;
- the refusal classes on seven regrown histories;
- the redundant knots on nine stored histories;
- the Part 5 bits on three histories, including all nine of the study's random draws on each.

The lemmas and propositions are right as instrument.md states them. proof.md has one false sentence, the last one of Lemma 3.

The fixes, most important first:
1. **The Part 5 reading is not supported.** The reading is "the first names matter because they hold the most knots, not because they were born first". My matched controls go against it. If you delete whole late-born names, matched on the number of knots deleted, names 100 to 115 keep far more bits than when you delete the first ten names.
2. **Lemma 3 in proof.md.** Its order-only half is false as written, and the label "order-only" covers refusals that no order avoids (17 of 44 on seed 7,000,003).
3. **The superseded classification.** The first, three-class classification in instrument.md is still in the text. It equates being robust to the weighting with being about the structure, and needing birth labels with being about the order.
4. **G5 fails.**
5. **The converse of Lemma 2 with held pairs is still open.** It is proved only ignoring held pairs, and for stages with at most one redundant knot.
6. **Small items:** wording, two labels, and a transcription swap.

**Records used.** I read `runs/gate/results.jsonl` at 23:24 PST on 2026-12-09, taking the latest record per case:
- 250 `red:` records, all ok;
- 80 `ref:` records, all ok;
- 23 law-A `loc:` records ok. Five law-A `loc:` cases have a 1,800 s timeout as their latest record: A_7000021, A_7000022, A_7000030, A_7000031 and A_7000032. A_8, A_9, A_7000037 and A_7000038 had no record yet.
- No walk-law `loc:` record yet.

I also read analysis.json as written at 22:46.

**Where this report is.** The brief asked for report.md in referee-R1/. The harness refused that write, so the full report is here. My code and outputs are in `/home/jscul/p-vs-np-contact-first/research/ORDER-FREE-20261210-001/referee-R1/`: the `*.py` files, `census6.json`, `census7.json`, `props.json` and `out/`. I did not import any of the authors' modules. I imported only the archived growers and the growth module they load.

---

## 1. The proofs

**Lemma 0 (a faithful stage is fixed by its allowed states): correct.** I checked it exhaustively on 4 to 7 names: no two faithful stages share their allowed states. That is 16, 261, 8,809 and 615,584 stages.

**Lemma 1: correct for the total bits a fixed set hides.** Words only shrink as knots are added, so the total only grows. It does not hold term by term for the split by part size (the advisor's remark). The instrument claims only the total, which is right; keep it that way.

**Lemma 2: correct in both directions.** The held-pair hypothesis is never used in the proof. The corollaries hold, including that no gated history holds all of a self-implying set, or all of it but one. In my census, every order the search found was rechecked prefix by prefix with a direct faithfulness test, with no failure.

**The corrected converse (instrument.md): correct.** The statement is: ignoring held pairs, a faithful stage has an order exactly when it holds no non-empty self-implying set. proof.md does not contain a proof, and the instrument's "checked" refers only to the counterexample. Here is the proof; add it to proof.md.
- *Only if.* The last-written knot of a self-implying set is implied by the knots before it.
- *If.* A stage with no self-implying set has a knot the rest does not imply; otherwise the whole stage would be such a set. The rest is faithful, by the argument of Lemma 2's "if" direction, and it has no self-implying set either. Recurse, then reverse the peeling.
- *Peeling is confluent.* A union of self-implying sets is self-implying, so there is a largest one, M. Peeling never removes a knot of M, since each is implied by the rest of M. Peeling stops only on a self-implying set, so it stops exactly at M.

**With held pairs (the brief's question).**
- *What is proved.* The advisor's claim holds: a pair-joined faithful stage with at most one redundant knot has an order. Start at the redundant knot, then add the others in any pair-joined order. A knot the others do not imply is implied by no subset of them either, so it is never implied by those written before it.
- *What a counterexample would look like.* Beyond that case the question is open. A counterexample is exactly this: a faithful, pair-joined stage with no self-implying set in which every knot is either implied by the rest or needed to keep the rest pair-joined. An order's last knot can be neither.
- *My search found none:*
  - **Exhaustive on 7 names or fewer.** No such stage exists there. Every pair-joined faithful stage that holds a redundant knot also holds a self-implying set: 15 of 6,258 on 6 names, 2,625 of 424,672 on 7. So held pairs never block an order on 7 names or fewer.
  - **Peeling grown stages, 872 peelings in all.** At each step I removed an admissible knot, either uniformly or adversarially (every redundant knot and a least set implying it kept until last). Stages: 64 law-A and 16 walk-law stages at 150 names, 10 peelings each; 8 law-A and 4 walk-law stages at 300 names, 6 each. None got stuck. The study's own 320 peelings never got stuck either.
  - **Small grown stages.** Of 120 stages grown by a law-A-like rule on 10 and 11 names, only one held two redundant knots, and it did not get stuck.
- *Recommendation.* Keep "ignoring held pairs" in the statement and record the held-pair version as open.

**Lemma 3: structural half correct; the order-only half's last sentence is false.**
- *Structural half.* No state, a tie, or a missing mixed class persists in every larger stage, so no faithful stage contains S + k.
- *The false sentence.* proof.md says: "in the order 'I first', k is not refused (Lemma 2), when I's own triples hold pairs as needed."
- *Counterexample* (the instrument's own; I rechecked it by enumeration):
  - S = the 6-name stage without (0,1,2) and (3,4,5) is faithful.
  - S + (0,1,2) misses only the one-colour words of (3,4,5).
  - S + (3,4,5) implies (0,1,2), so writing I first refuses k as well.
  - No faithful 6-name stage holds S + (0,1,2) without holding the whole 6-name stage, and by Lemma 1 none on more names does either.
- *What to change.* The instrument's "Lemma 3 refined" handles this case, but proof.md was frozen without it. The label "order-only" is wrong for the share whose closure holds a self-implying set: no single-write history ever holds S + k, in any order.
- *My recount on law-A seed 7,000,003.* 17 of its 44 order-only refusals are blocked for ever. Their largest self-implying sets are 8 knots on 6 names (13 times), 12 on 8 names (twice) and 16 on 9 names (twice). All 17 come at the 88th birth or earlier. The pilot's 27 and 17 are confirmed.

**Lemma 4: correct.**

**Proposition 5 (the stall): correct.** Each of the six pair-sharing extensions of the four knots on {0,1,2,3} by a new name misses a mixed class (enumerated). I regrew law-A seeds 7,000,001, 7,000,007 and 7,000,011 with the archived grower: each stalls after three births on exactly those four knots.

**Proposition 6 (the 6-name stage): correct.**
- It has 18 of 64 states (9 up to the global flip).
- Each knot is implied by the other seven.
- The two Pasch halves, (0,1,2),(0,3,4),(1,3,5),(2,4,5) and the other four, each allow the same 18 states, and each implies the other.
- Each of the three four-name sets made of two fixed pairs takes 12 of its 16 words, with every pair and every three-name part free.
- Up to renaming, it is the only pair-joined faithful stage without an order on 6 names or fewer.

My 7-name census adds two things (this answers A26, which the study did not run):
- every pair-joined faithful stage without an order on 7 names holds the 6-name stage;
- the largest self-implying sets there are either the 6-name stage (2,520 stages) or the 12 triples {0,6}×{1,5}×{2,3,4} (105 stages), which hold three copies of it.

**"The gate passes exactly the faithful stages": correct at cadence 1, given that the stage before is faithful.** Both laws here use cadence 1. I read `growth.py` and `gate_words.cpp`:
- **`bad_fan` is sound.** Both branches certify held knots (x,y,u), (x,y,v), (u,v,w) with w not in {x,y}. Then x = y forces u = v ≠ x, which forces w = x, so a mixed class is missing on (x,y,w). It never refuses a faithful stage.
- **The fresh-birth shortcut is correct.**
  - Under the pair weighting, a fresh offer is (a,b,z), with (a,b) a held pair and z new.
  - Old words are unchanged.
  - The new knot shows its three mixed classes, because (a,b) is not tied.
  - A class on (x,y,z) can be lost only if pinning x and y forces a = b and also fixes a against x.
  - Every such forcing removes a mixed class from some three names of S, which is impossible, except one: x = y forcing a = b ≠ x. That case needs (x,y,a) and (x,y,b) both held, which is exactly `bad_fan`'s second branch.
  - Triples that meet {a,b} work the same way.
- **`ModelBank.check` is exact.**
  - Every triple is scanned; held triples are exempt only from the one-colour class.
  - Every candidate is decided by SAT.
  - Padding uses real states.
  - `repair` rechecks every knot a flip touches.
  - "No state" goes to SAT.
- **Empirically:** on the seven histories in point 3, my own exact reader read every one of the 11,885 offers the gate decided (births and refusals), and the gate's verdict equalled faithfulness on all of them.

## 2. The census

My own code is a pruned depth-first enumeration over all triples, reading all 2^n states. It prunes on an empty state set, a missing mixed class, or a missing one-colour class on a triple already decided not to be a knot.

| names | faithful (any names) | using every name | pair-joined | pair-joined with a redundant knot | pair-joined, no order | no order, up to renaming |
|---|---:|---:|---:|---:|---:|---:|
| 4 | 16 | **11** | 11 | 0 | **0** | 0 |
| 5 | 261 | **195** | 180 | 0 | **0** | 0 |
| 6 | 8,809 | **7,453** | 6,258 | 15 | **15** | **1** |
| 7 | 615,584 | 558,897 | 424,672 | 2,625 | 2,625 | 3 |

- The bold numbers are the study's, all confirmed. The study does not state the pair-joined count; it is 6,258 on 6 names.
- On 4 to 6 names, the breadth-first order search ran on every pair-joined stage and agreed with both shortcuts: a self-implying set means no order, and at most one redundant knot means an order.
- The 6-name stage has 18 states and every knot implied by the other seven, as in point 1.

## 3. The refusals

**Which histories.** I regrew seven histories to 150 names with the archived growers:
- law A: seeds 7,000,000 and 7,000,003 (both seen in the pilot), and 7,000,064, 7,000,096 and 7,000,103 (drawn from the 64 with `random.Random(20261210)`);
- walk law: seeds 8,000,000 (seen in the pilot) and 8,000,011.

**How I classed them.** I read every offer exactly with my own reader. It samples states and scans every three-name set in numpy; every missing class and every tie is decided by SAT.

| history | refused | mixed / tie | order-only | matches `ref:` record | regrowth = stored | gate = faithfulness |
|---|---:|---:|---:|---|---|---|
| A 7,000,000 | 916 | 895 / 6 | 15 (1.64%) | identical | yes | 1,308 of 1,308 offers |
| A 7,000,003 | 994 | 944 / 6 | 44 (4.43%) | identical | yes | 1,376 of 1,376 |
| A 7,000,064 | 1,147 | 1,110 / 7 | 30 (2.62%) | identical | yes | 1,521 of 1,521 |
| A 7,000,096 | 1,532 | 1,238 / 276 | 18 (1.17%) | identical | yes | 1,948 of 1,948 |
| A 7,000,103 | 2,178 | 1,338 / 825 | 15 (0.69%) | identical | yes | 2,659 of 2,659 |
| W 8,000,000 | 1,120 | 842 / 260 | 18 (1.61%) | identical | yes | 1,506 of 1,506 |
| W 8,000,011 | 1,188 | 939 / 239 | 10 (0.84%) | identical | yes | 1,567 of 1,567 |

- **"Identical"** means two things match the record:
  - the tally by gate reason (three held knots or word scan) × fresh or old × class;
  - the count of implied triples per order-only refusal.
- No refusal left no state.
- No refusal made by `bad_fan` is order-only.
- **Shares on these seven:** law A 122 of 6,767 (1.80%); walk law 28 of 2,308 (1.21%).
- **Pooled from the study's 80 records** (my own reader of the file): law A 1,613 of 89,852 (1.80%), with 64 of 64 histories under 10%, the largest 6.08%; walk law 205 of 17,328 (1.18%). These agree with analysis.json.
- **Transcription fix:** instrument.md lists the pilot counts in the wrong seed order. 950 of 994 belongs to 7,000,003 (whose 44 order-only refusals the instrument cites) and 1,155 of 1,187 belongs to 7,000,002.

## 4. Redundant knots

Knots implied by all the others, on nine stored histories, shown as redundant / knots. S marks a stage where (0,1,2) is among them.

| history | 150 names | 300 | 600 | 1,200 |
|---|---|---|---|---|
| A 0 | 10/382 | 24/779 | 41/1,587 | 57/3,113 |
| A 2 | 11/390 | 24/780 | 27/1,538 | 38/3,150 |
| A 7,000,000 | 9/392 S | 20/786 S | 25/1,540 S | 37/3,112 S |
| A 7,000,064 | 12/374 S | 18/779 S | – | – |
| A 7,000,096 | 17/416 | 23/821 | – | – |
| W 8,000,000 | 3/386 | 20/775 | 40/1,507 | 57/2,984 |
| W 8,000,011 | 3/379 S | 10/760 S | 18/1,469 S | 28/2,952 S |
| D 15,000,000 | 7/363 | 11/773 | 15/1,526 | 22/3,012 |
| T 14,000,000 | 0/148 | 1/741 | 4/1,498 | 10/3,035 |

- The counts, the positions of the redundant knots in the order, and the start-knot flag are identical to the `red:` records at every size read.
- A second, independent test agrees on every knot found and on 40 sampled others. It uses a fresh MiniSat solver without the knot, asking for a state with the knot's three names equal.
- **Label fix:** arm T starts from 201 knots, so (0,1,2) is not its start knot. The "start knot" rows for T in analysis.json need that label.

## 5. Locality by names (Part 5)

**Replication.** Bits that names 100 to 115 hide at 1,200 names, with deleted knots in parentheses.

| history | all knots | names 0–9 deleted | ten busiest | ten busiest outside 0–9 | study's random draws (three per arm, in arm order) |
|---|---:|---:|---:|---:|---|
| A 7,000,000 | 4.573 | 0.215 (544) | 0.095 (692) | 0.423 (553) | 1.78 1.26 0.83 / 1.10 0.77 1.29 / 1.69 1.31 1.42 |
| A 0 | 4.701 | 0.671 (355) | 0.000 (651) | 0.000 (614) | 1.97 2.76 2.55 / 1.35 0.49 0.38 / 1.12 1.98 0.68 |
| A 7,000,017 | 4.759 | 0.0015 (407) | 0.000 (597) | 0.000 (576)\* | 2.55 1.57 1.82 / 1.41 0.46 1.33 / 1.87 1.33 1.39 |
| A 7,000,021 (study timed out) | 3.635 | 0.680 (312) | 0.000 (781) | 0.0095 (642) | 1.61 1.69 1.80 / 0.21 0.47 0.09 / 0.38 0.34 0.10 |

- On the first three histories, every value equals the study's to 1e-9, including the replayed random draws.
- My reader is exact and faster than the study's. It does three things:
  - removes knots on names outside W that appear in only one knot (Lemma 4);
  - splits the knots that share names into separate groups;
  - enumerates words with W's first names fixed cube by cube, so blocking clauses never pile up in one solver.

  A whole history takes 127 to 205 s; the study's cases time out at 1,800 s.

\* **W's own names are not excluded from the arms.** On A 7,000,017 the "ten busiest outside 0–9" arm deletes name 115, which is in W. The same arm deletes W's names 103 on walk-law 8,000,007 and 106 on walk-law 8,000,011. Exclude W from every arm.

**The reading is not supported.** The reading is "the first names matter because they hold the most knots, not because they were born first."
- **The study's arm does not separate the two.** In all 48 locality histories, the ten busiest names outside 0–9 are all born among the first 130 names of 1,200 (most between the 10th and the 70th). So that arm compares the first ten names with the next-earliest ones; it never compares early with late names.
- **My matched controls, on the same three histories,** delete whole names and keep the number of deleted knots fixed while birth varies:

| history | names 0–9 | late names, matched on knots deleted (2 draws) | ten busiest outside 0–9 | late names matched to that (2 draws) | ten names of 10–59 with fewest knots | ten busiest names born after 200 | names 10–19 | three random ten-name blocks |
|---|---:|---|---:|---|---|---|---:|---|
| A 7,000,000 | 0.215 (544) | 2.99, 3.32 (550) | 0.423 (553) | 3.43, 3.20 (555) | 2.72 (173; mean rank 37) | 4.16 (202; rank 274) | 1.03 (423) | 4.52, 3.86, 4.32 (42–104) |
| A 0 | 0.671 (355) | 3.54, 4.03 (365, 355) | 0.000 (614) | 3.45, 2.93 (627, 618) | 2.84 (136; 41) | 4.08 (206; 270) | 0.0001 (548) | 4.46, 3.96, 2.97 (48–176) |
| A 7,000,017 | 0.0015 (407) | 4.23, 3.87 (417, 424) | 0.000 (576) | 3.96, 2.87 (581) | 3.18 (177; 42) | 4.14 (217; 258) | 0.76 (417) | 4.75, 4.39, 4.35 (47–103) |

The late names are drawn uniformly from names 60 to 1,199 outside W; their mean birth rank is 551 to 666.

- **What the table shows:**
  - With the number of deleted knots fixed, deleting late-born names removes 0.5 to 1.8 bits, while deleting the first ten removes 4.0 to 4.8 bits of 4.6 to 4.8.
  - Ten early names with few knots (136 to 177 knots) remove 1.5 to 1.9 bits. The ten busiest late names, with more knots (202 to 217), remove only 0.4 to 0.6 bits.
  - So the knot count does not carry the effect. Birth time does, or what it carries in the stage.
- **The likely order-free reason.** Names 100 to 115 were born onto names born before them:
  - 8, 6 and 8 of the first ten names share a knot with a name of W, against 2 to 4 of the busiest late names.
  - The uniform-knot control is expected to delete more of W's own knots (48, 34 and 39) than the first-ten arm does (27, 12 and 25), yet it keeps more bits.
  - So W's hidden bits pass through the early names they were joined to, not through W's own knots.

**Is random knot deletion the right control, or a random block of ten names? Neither, for this reading.**
- **Uniform knot deletion** thins every name, W's own knots included. "Below random" therefore says only that deleting whole names, concentrated where W is joined, removes more than spreading the same number of deletions.
- **A random ten-name block** deletes 42 to 220 knots, against 312 to 781 for the structured arms. It keeps 2.4 to 4.7 bits whatever the reading, and it is not matched on knot count or on birth.
- **What is needed:**
  - whole-name deletions matched on knots deleted that differ in birth, as in my table above;
  - for an order-free statement, arms chosen by a name's place in the stage relative to W, with no birth label (for example, the names sharing most knots with names that share a knot with W), matched on knots deleted.

**Unaffected by this.** The frozen predictions L1 and L2 stand (point 6). Only the gloss put on them changes.

## 6. The reading

**a. Two classifications in instrument.md.**
- The earlier section, "The classification", defines:
  - "about the structure" as "holds on every faithful stage, or … on the law's stages and under W1";
  - "about the order" as "stating it needs birth labels or a chain".

  These are the brief's two overclaims. The later "four classes" paragraph corrects both, but the earlier text was frozen unrevised. Mark it superseded.
- Even "holds under W0, W1 and W2" is not "about the structure":
  - every single-write law gives no weight to a faithful stage holding a self-implying set (Lemma 2);
  - W1 never enters such a stage;
  - so all three weightings see only stages that single writes reach (never a stage holding the 6-name stage), at fixed size and pair-joined.

  Call that class "robust to the weighting, on stages single writes reach".
- The same limit applies to "its stages are samples of the structure under that weighting". The law samples only that reachable part of the structure.

**b. "Order-only."**
- Rename the class, for example "not structural".
- Report the blocked-for-ever / avoidable split (refusals2.py) beside G1–G3 and A20 before reading them as being about the order. On 7,000,003, 17 of the 44 are refused in every order.

**c. Part 5.** Replace the reading as in point 5. On these three histories the data contradict "not because they were born first".

**d. The frozen predictions.**

| # | Prediction | Result | Score |
|---|---|---|---|
| G1 | Law A pooled order-only < 6% | 1.80% (1,613 / 89,852) | pass |
| G2 | Law A < 10% on ≥ 60 of 64 | 64 of 64 (largest 6.08%) | pass |
| G3 | Walk law pooled < 6% | 1.18% (205 / 17,328) | pass |
| G4 | Regrowth equals stored | 64 of 64, 16 of 16 (mine 7 of 7) | pass |
| G5 | Redundant knots 1–3% at 1,200 names on every law-A and walk-law history | law A 0.87–1.83%, with 5 of 32 below 1% (7,000,020, 7,000,030, 7,000,021, 7,000,026, 7,000,010); walk law 0.95–1.91%, with 2 of 16 below 1% (8,000,011, 8,000,003) | **fail** |
| G6 | Start knot redundant at 1,200 names on ≥ ¼ of law A | 10 of 32 | pass |
| L1 | Median bits without the ten busiest ≤ median without 0–9 | 0.000 against 0.223, on 24 histories (23 study, plus A 7,000,021 mine) | pass (8 of 32 not run) |
| L2 | Ten busiest outside 0–9 keep fewer bits than their random mean on ≥ 24 of 32 | 24 of 24 histories with records (23 study, plus 1 mine with the study's own draws); 23 of 23 if A 7,000,017 is dropped | pass (threshold reached; 8 not run) |

L1 and L2 do not bear on "knots, not birth".

**e. Wording.**
- **"radius"** (instrument.md: the locality-at-150-names paragraph and A12–A16) is a word of metric space. Use "within one step of the set".
- **"outward"** in the question line is a spatial word; drop it.
- **proof.md, Proposition 6:** keep "the literature's octahedron" once, but drop "faces". Write "the eight triples taking one name from each pair".
- Otherwise the glossary words are kept: weightings are named wherever "often" appears, there is no "junction", and no start numbers appear without saying what they are.

**f. Related, outside this brief.** 3 of the 320 pair-rule orders in runs/reread deadlocked and are stored as None (A 7,000,077, 7,000,091, 7,000,103). These are forward dead ends, not stages without an order. Report them; do not drop them silently.

## What I could not check

- **Parts 4 and 6:** the W1, W2 and W3 chains and the re-order arm are outside this brief.
- **Locality cases not run:**
  - walk-law locality (no records yet);
  - law-A locality on A_8, A_9, A_7000022, A_7000030, A_7000031, A_7000032, A_7000037 and A_7000038 (the study's timed out or in flight). I stopped my own runs of four of them once L2 was settled.
- **Refusals on the other histories:** I relied on the study's records for the other 59 law-A and 14 walk-law histories.
- **The three-way split of order-only refusals:** I recounted only the blocked-for-ever share, and only on seed 7,000,003; I did not recount avoidable against not-through-S.
- **The held-pair converse of Lemma 2 in general:** no proof, only searches that found no counterexample.
- **Lemma 1's split by part size,** and the five-name study's stall share (4,456 of 10,000).

*Saved by the thread from the referee's reply (its own write of this file was refused).*
