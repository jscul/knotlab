# Referee report R1: PARITY-ATTACH-20261209-001

*Independent referee (Claude Opus 5.5). All code is in `research/PARITY-ATTACH-20261209-001/referee-R1/` and imports nothing from the study. From the archived module I used only `growth.faithful`, `growth.Held` (its pair list and `bad_fan`) and `growth.ModelBank`, as the brief allows, plus the stored histories and the study's stored outputs. Every run was capped at 8 GB and used one or two cores; the longest took under four minutes.*

## Verdict: confirmed with fixes

Every computed claim reproduced exactly with my own code, and the corollary follows from the refereed theorem as applied. The fixes are:
- one factual error in a side remark (the words a stalled history allows);
- one overstatement of variety (the 16 stages are 6 up to relabelling);
- a more exact account of which entrance pairs attach and why;
- several wording and labelling points.

## 1. Attachability

**My own search** (`ref_attach.py`) enumerates all 4,096 (or 8,192) states, reads faithfulness on every triple, and searches orders depth first over knot sets with dead sets remembered. I ran it on every entrance pair of all 16 stages in `out/stages.json` (1,068 pairs), not only the 21-knot stage and three others.

- **Agreement.** Attachable and incidence verdicts agree with `out/attach_all.json` on all 1,068 pairs (0 disagreements). The counts are 32, 30, 32, 32, 33, 33, 33, 33, 32, 35, 32, 32, 30, 33, 32 of 66 and 39 of 78, as reported. My checker also accepts all 523 orders the study stored, and the 62 order files used by the plants.
- **Each stage itself.** All 16 stages pass faithfulness by full enumeration, give names 0 to 3 exactly the eight even words, and fix exactly one exclusive-or, x0 ⊕ x1 ⊕ x2 ⊕ x3.
- **The search's reading of (i) to (iii) is the proof's.**
  - A write pays a pair of an earlier knot of H or the entrance pair, never a pair holding its fresh name, and at most one name is fresh per write.
  - Every prefix is checked by the archived reader on its own names. That is equivalent to my reading on all names, since absent names are free.
  - An old third must be reached from a name of the paid pair through names already present. That is the stricter reading, and the right one for Lemma 2, whose inner route names must lie in D.
  - Partners come from the pattern's own knots. The one partnership the exterior adds among pattern names is y with z, through the launch knot (a, y, z). It never matters, because the first write must pay (y, z) and so holds both.
- **Which pairs attach, exactly.** For every one of the 16 stages, the attachable entrance pairs are exactly the pairs that lie in some knot of the stage.
  - Every failing pair lies in no knot, so it can never be an entrance pair: the first write must pay the entrance pair, and nothing else is held yet.
  - In the 21-knot stage, 23 of the 34 failures also break the incidence condition (ii); the other 11 are simply unheld.
  - No held pair fails anywhere, and my search never had to backtrack (nodes visited equal the number of knots).
- **The route condition never binds.** Every write that pays a held pair keeps the pattern connected through partners, so every old third is always reached. I counted 0 held pairs without a route in all searches. The route columns in Part 2 (76 of 76 for each law) therefore add nothing beyond "pays".
- **The 16 stages are 6 up to relabelling** (isomorphism of the name-knot incidence, networkx):
  - the 21-knot stage: even12_21, lex_2, lex_3, lex_8, lexout_0, lexout_1, lexout_4 (7 copies);
  - the 20-knot form: even12_20, lexout_2;
  - a 22-knot stage: lex_4, lex_7;
  - a 20-knot stage: lex_5, lex_6, lexout_3;
  - a 22-knot stage: lex_9;
  - the 13-name stage.

  The second symmetry choice (lex-leader on outside names only) produced no stage that is new up to relabelling.
- **The 13-name stage is genuinely another size.** Deleting any one name and its knots leaves a faithful stage with no forced exclusive-or, so it does not contain a 12-name parity stage.

## 2. Plants

**My replay** (`ref_plant.py`) rebuilds the exterior from the stored history, launches y and z as the study does, and maps the study's order. For each write it computes four things, with no code from the study:
- the gate, as `growth.faithful` on the whole stage with the write: the archived exact reader, a different code path from the study's `bad_fan`, fresh shortcut and word scan;
- whether the write pays a held pair of the whole stage;
- the route through pattern names;
- the raw draw chance under the law, with the walk's end taken from a linear solve rather than iteration.

After the plant I scan the whole final stage for faithfulness myself and compute its forced exclusive-ors with my own SAT affine hull.

**The 12 plants replayed** cover both laws, both cuts (300 and 600 births), both forms, and four entrance pairs other than (0, 3):
- walk law: 21_0_3 s1 b300, 21_0_3 s4 b600, 20_0_3 s6 b600, 20_0_3 s3 b300, 21_6_8 s1 b300, 21_1_2 s1 b300;
- law A: 21_0_3 s2 b300, 20_0_3 s8 b600, 21_0_3 s0 b600, 20_0_3 s6 b300, 20_4_5 s0 b300, 20_9_10 s0 b300.

**Results.** All 12 agree with the study in every respect:
- the launch offers and every pattern write are admitted by the archived reader on the whole stage;
- every write pays a held pair, and every old third has its route;
- no exterior pair breaks the incidence condition at (y, z);
- my own scan finds the final stage faithful;
- my hull finds exactly one forced exclusive-or, on the images of names 0 to 3 (for example 127, 128, 133, 134 on walk seed 1 at 300 births);
- the knots written are identical to the study's records.

**Controls for my tools.**
- On 402 random stages with 5 to 10 names, my SAT faithfulness, the archived reader and full enumeration agree on every stage.
- My SAT hull equals the enumerated forced space on all 402 (269 have a forced exclusive-or).
- On 40 old offers to a 150-birth walk-law exterior, my large-stage scan and the archived reader agree on all 40 (30 refused).

**The chance arithmetic.**
- My draw chances equal the study's to a relative 10⁻¹⁴ on every write of all 12 plants, and the log10 products agree (for example −78.0425 on walk seed 1 at 300 births, −98.0719 on law-A seed 0 at 600 births).
- By hand on that walk-law plant: the first write is fresh with 466 held pairs, so 0.1/466 = 2.146 × 10⁻⁴, as recorded.
- The bound is valid. The next accepted birth is t with chance P(draw t)/P(draw admitted), which is at least P(draw t), and the chain rule multiplies these along the pattern.
- It bounds the stricter event that no exterior birth intervenes, given the launch, so it is also a lower bound for the theorem's success event.
- The stored records of all 152 plants tally as reported: 76 per law, all launches admitted, all pass, and the log10 ranges are those in `analysis.json`.

## 3. The corollary

It follows, on E.
- **Recurrence.** The 21-knot stage in the study's order on (0, 3) is attachable, which I checked exactly. By the refereed Theorem 2 of SELF-LAYER-LAW, on E (the fifth name is born; chance 1 − 486/1175 = 689/1175 at 9/10) the pattern is written at infinitely many finite times, almost surely. Each copy is launched at fresh names y and z, with nothing else touching its names. Successive attempts are sequential and use disjoint fresh names.
- **The parity at success, without the two-name lemma.** At each success the pattern's knots are all in the stage. The whole stage's states, restricted to pattern names, are states of the pattern. So the parity on the four images is fixed on the whole stage, which has states because it is faithful.
- **Persistence.** Knots are never removed, so every later stage's states are a subset, and a fixed parity stays fixed. The copies lie on disjoint name sets, so the forced space grows without bound on E.
- **The launch.** It matches section 3 of the proof, and the exterior incidence at (y, z) holds at the launch by the proof's argument. My replay finds no breaking pair on all 12 exteriors.
- **The whole class persists, not only the parity** (the finding may add this).
  - At success no knot lies inside the four images: the exterior's knot (a, y, z) holds a, which is not an image.
  - Faithfulness then makes every triple of the four admit all eight words, so the four have exactly the even words with every part free.
  - Adding a knot on three of the four, say (p, q, r), removes the two words where p = q = r. The triple (p, q, s), still unwritten, then loses 000 and 111, so the gate refuses every first knot inside the four.
  - Under the law the four images therefore keep the full class for ever. I checked this on the stage alone (all four offers refused, by enumeration) and on two planted whole stages (all four refused by the archived reader).
- **Off E.** A stalled history fixes the trivial parity of the four triples on names 0 to 3. The headline's "almost surely" should carry the E qualifier, as the body's first bullet does.

## 4. The sample

- **The split.** My own enumeration of the first writes gives the exact stall chances:
  - walk law, b = 9/10, s = 1/2: 486/1175;
  - walk law, b = s = 1/2: 2/69;
  - law A at 9/10: 81/182 = 0.4451.

  In each case the only dead stage is the four triples on 0 to 3. The study's counts, 165,739 and 177,810 of 400,000, are +0.94 and −0.67 standard deviations from these. Every stored hit (343,549 in all) is exactly that stage with forced x0 ⊕ x1 ⊕ x2 ⊕ x3, and the stalled count equals the hit count per law. The 16 chunks cover seeds 0 to 399,999 for each law at 150 births.
- **My regrowth.** I re-implemented both laws' draws from the definitions and the archived draw's order of random calls, on `growth.Held` and `growth.ModelBank` (`ref_sample.py`). It reproduces the first 150 births and the stall verdict of all 24 stored histories I compared (12 walk-law, 12 law-A). I then regrew 4,000 seeds per law: seeds 0 to 1,999 and 2,000 random seeds below 400,000 (seed 17). For each I read the final stage's forced exclusive-ors with my own hull:
  - law A: 1,812 stalled and 2,188 growing; walk law: 1,629 stalled and 2,371 growing;
  - every stalled history fixes exactly x0 ⊕ x1 ⊕ x2 ⊕ x3;
  - no growing history fixes any exclusive-or of any size;
  - seed by seed, my verdict agrees with the study's list on all 8,000 seeds.

  "No growing history fixes a parity" is right on what I could check. Reading only the final stage is enough, since a fixed parity persists.
- **The rate bound.** Three over the count gives 1.35 × 10⁻⁵ for law A (222,190 growing) and 1.28 × 10⁻⁵ for the walk law (234,261 growing). That is "about 1.3 × 10⁻⁵" per law, as a one-sided 95% bound.

## 5. Overclaims and the predictions

- **The stall remark is wrong** (Part 3, "A stalled history ... allow exactly the even words"). The four triples on 0 to 3 allow only the six words of weight two, because 0000 and 1111 are excluded by every knot. The parity is fixed, but the class is not the full even class.
- **"Every one of 16 gate-passing stages"** reads as more variety than there is: 6 stages up to relabelling, from capped enumerations, not all such stages.
- **"So attachability is about the model (the gate and the pair law), not about these choices"** overreaches.
  - Attachability is a property of the stage and the entrance pair alone, so varying exteriors and births does not test it. The plants test the theorem's admission step, which the two-name lemma already gives.
  - The symmetry variation added no new stage; the size variation added one genuinely new stage.
  - What the evidence shows is that every held pair of all 6 stages is attachable, with no backtracking.
- **"Not shown: ... the sample shows it is far below 10⁻⁵ per history"** is not shown. The sample bounds it below about 1.3 × 10⁻⁵ at 95%. Also, the theorem's share is per name, while the sample's rate is per history.
- **The "Mean names" column** averages over all histories, including the stalled ones with 4 names. The growing histories average about 56 names under law A and 66 under the walk law: 55.9 and 65.7 from the study's totals, and 55.7 to 56.3 and 65.5 to 65.7 in my regrowth.
- **The predictions are scored fairly.**
  - Prediction 4 was frozen for 10⁶ histories and run on 8 × 10⁵; the instrument records that change. "Did not occur" means outside the stalled histories, which do fix a parity.
  - Prediction 5 is rightly "undecided", since lower bounds cannot show a chance is small. The plants' bounds, at least 10⁻⁹⁸, are consistent with it.
  - Predictions 1 to 3 hold; I verified 1 and 3 by enumeration and 2 on 12 replays.

## Fixes

1. In Part 3, replace "which allow exactly the even words" with "which allow the six words of weight two (0000 and 1111 are excluded): a fixed parity with every triple written, not the full even class and not an implied knot."
2. Say the 16 stages are 6 up to relabelling. Seven are relabellings of the 21-knot stage and two of the 20-knot form. The lex run adds three new stages, the lexout run none, and the 13-name run one. Say they come from capped enumerations, so "every one of 16" is "all 16 found". Restate the symmetry-clause scaffold: the second choice produced no new stage, so it was not varied in effect.
3. State the attachable pairs exactly: they are the pairs held by some knot of the stage (30 to 39). Every failing pair lies in no knot, so it cannot be an entrance pair, because the first write must pay it. No held pair fails, so "or have no order meeting the conditions" never occurs. Also note that the route condition is implied by "pays", because the pattern stays connected through partners. The route columns of Part 2 therefore carry no separate evidence, and under law A the route is not a hypothesis of anything.
4. Replace "So attachability is about the model ..., not about these choices" with an accurate account:
   - attachability depends on the stage and the entrance pair only, and is exact;
   - the plants on 16 exteriors confirm the theorem's admission step and the class on the whole stage;
   - the symmetry choice added no stage;
   - the 13-name stage is genuinely new, since it contains no 12-name parity stage.
5. Put the E qualifier in the headline: "the walk law fixes four-name parities almost surely once the fifth name is born (chance 689/1175 at 9/10)". Optionally strengthen "a parity once fixed stays fixed" to "the full class stays", with the argument in section 3 above: a first knot inside the four is always refused.
6. Under "Not shown", replace "far below 10⁻⁵ per history" with "below about 1.3 × 10⁻⁵ per growing history by 150 births (one-sided 95%, per law)". Note that the theorem's share is per name.
7. Label the "Mean names" column as all histories, or add the growing histories' means (about 56 and 66).
8. Reword the chance line: "the chance per launch, given the launch, is at least the product of the draw chances along the plant: 10⁻⁸⁴ to 10⁻⁷³ (walk law), 10⁻⁹⁸ to 10⁻⁸³ (law A); lower bounds for the stricter event that no exterior birth intervenes."
9. (Minor) "They attach inside real growing histories" is clearer as "They can be planted inside stored growing histories", since the law did not grow them there. In the predictions table, note that prediction 4 ran on 8 × 10⁵ histories, not the frozen 10⁶.

## What I could not check

- **The stage enumerations.** I did not rerun them (the PARITY-STAGE referee's `ref.py` under the two symmetry clauses and at 13 names). I took the 16 stages from `out/stages.json`, checked each of them, and grouped them up to relabelling. I did not check whether other stages exist, and the finding does not claim it.
- **Most plants.** I replayed 12 of the 152 plants with my own checks. The other 140 rest on the study's records, which I only tallied.
- **Most of the sample.** I regrew 8,000 of the 800,000 sampled histories with my own law implementation. The other 792,000 rest on two pieces of the study's code, both of which agree with mine on every seed I checked and find the planted parity in the plants:
  - the growth code, from the refereed SELF-LAYER-LAW and ONE-LAW-CHANCE studies;
  - the forced-space code, from PINNED-PARITY.
- **The theorems themselves.** I did not re-prove Theorem 2 of SELF-LAYER-LAW, the two-name lemma or PATTERN-RATE's share theorem. I checked their hypotheses as applied here.
- **Prediction 5.** I did not compute an upper bound on the chance of the stage as the first writes, so it stays undecided.

## Files

All in this folder:
- `ref_core.py`: enumeration, SAT faithfulness, SAT affine hull and the walk's end by linear solve.
- `ref_attach.py`: the attachability search, with outputs `attach_21.json` and `attach_all_ref.json`.
- `ref_plant.py`: the plant replays, with output `plants_ref.json`.
- `ref_sample.py`: the exact stall chances, the law re-implementation and the regrowth, with outputs `stall_ref.json`, `replaycheck_ref.json` and `sample_*.json` / `.log`.
- `validate_core.py` and `validate_large.py`: the controls for my tools.
- `permanence.py`: the offers inside the four parity names.
