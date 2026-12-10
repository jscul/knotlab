# Referee report R1: EMERGENT-RATE-20261210-001

My write of `research/EMERGENT-RATE-20261210-001/referee-R1/report.md` was refused, so the full report is below. The scripts and outputs it cites are in `/home/jscul/p-vs-np-contact-first/research/EMERGENT-RATE-20261210-001/referee-R1/`.

## Verdict: confirmed with fixes

Every number the study computes reproduces exactly with my own code:
- Part 1, all 72 histories at all four sizes, from the stored reads;
- the forced-parity and kind counts behind Part 1, re-read pin by pin by my own exact reader on 7 history-size pairs;
- Part 2, all 72 histories, 720 fixed-set reads, read by a different enumeration with my own closures.

The derivations in "What the whole can be" hold, and two of them hold more broadly than stated. The lemma that a fixed set's words only shrink is proved and holds on every comparison in the data.

The headline still overclaims in three ways, and the Part 2 reading has the trend of where the bits sit backwards in share:
1. **Count versus information.** It calls a count of five-name facts "emergent information". In bits, what the whole stage hides from its pairs is capped at n − 1, and every counted fact follows from the knots.
2. **"It is bounded".** The bound is conditional, and its premise is already slipping. At the last doubling's ratios it bites only after about five to seven more doublings, not "a few".
3. **Where the facts sit.** The counted facts are not spread over the stage. Every one holds a name in the oldest quarter, and 57% under law A hold one of the first ten names.

There are also labelling errors: the tree start's "150-name" read is a 203-name stage, and "all written by 150 names" is not true of every history.

## What I ran

All scripts are in `referee-R1/`. Each ran under `prlimit --as=8589934592` on one core, for under 20 minutes. None imports `windows.py`, `analyze_er.py` or the late-kinds study's modules.

- **`ref_kind.py`.** Works out the kind's 24 words for each signed class, its three- and four-name parts, its support bits, and the maximum-entropy weight with the same four-name marginals (along the five-name parity line).
- **`ref_part1.py` → `part1.json`.** Recounts Part 1 from `read_big_*.json` and the histories with its own code:
  - the relations, their rank per pin (my own GF(2) elimination), kind sets and forced pinned parities;
  - kind events from the tally, least-name witnesses, old writes (from the histories), and new relations;
  - kind events against forced-parity events on every stored pin row;
  - pooled ratios, a bootstrap with my own seed (7, 4,000 draws), medians and leave-k-out.
- **`ref_pins.py` → `pins_*.json`.** My own exact held-pin reader:
  - It uses Minisat22 and samples under the pin.
  - Every apparent forced name, tie and forced class triple is proved by SAT.
  - A kind is a five-name set whose missing words are exactly "pin relation holds and x ⊕ y ⊕ z = g(a)" for one g.
  - It read every held pin under both relations, on A_0 at 150, 300 and 600 names, A_7000004 at 600, W_8000000 at 600, T_14000000 at 600 and D_15000000 at 600.
- **`ref_part2.py` → `part2_a.json`, `part2_b.json`.** My own fixed-set reader:
  - R_W comes from a depth-first projected enumeration with Glucose4 under assumptions. Each model witnesses one child, so only the other child costs a call.
  - C_2 to C_5 come from filtering the survivors against the patterns R_W misses on each part.
  - It records knots inside, whether each knot inside shows six words, and whether R_W at a larger size is a subset of R_W at the smaller.
- **`ref_part2_summary.py` → `part2_summary.txt`; `ref_compare.py`.** Field-by-field comparison with `out/win_*.json`, and the per-history rises, medians and shares.
- **`ref_twostep.py`, `ref_where.py`.** What held pins leave out, and where the counted relations sit.

## Findings

### 1. What "the whole" is: confirmed, and true more generally than stated

- **The whole stage hides nothing from its three-name parts, faithful or not.** Every constraint is a three-name knot. A state whose every three-name pattern appears among the allowed states satisfies every knot, so C_3 = R for any stage of knots. Faithfulness is not needed for this step. It is needed only for "pairs see nothing" (C_2 full).
  - **C_2 is full on every read.** On all 720 fixed-set reads C_2 = 2^16. Every knot inside a fixed set shows exactly its six words.
- **It holds in statistics too.** Any weight with the same three-name marginals as the uniform weight on R puts no weight on a state that breaks a knot. So its support lies in R, and the uniform weight on R has the most entropy. The whole stage hides 0 from its three-name parts under both weightings. Counterexample: none exists.
- **The kind: confirmed.** All three signed classes have 24 flip-closed words, every three- and four-name part full, and 5 − log₂24 = 0.415 support bits.
  - **Why the statistical bit is 0.** The 8 missing words have both parities, 4 even and 4 odd. So the only direction that keeps the four-name marginals, the five-name parity, is blocked both ways.
  - **Stronger than stated.** Any weight on exactly those 24 words is the only weight with its four-name marginals. So the kind hides 0 statistically under every weighting with that support, not only under equal weight. This includes the stage's own projected weighting.
- **The caveat (see 6).** The conclusion "a whole hiding more than its knots is a set of names with the rest hidden" is right. But it passes over the whole stage's own E from its pairs, n − log₂|states|. That is G6's most direct quantity, and it was not measured.

### 2. Part 1 counts: reproduced exactly; the bound in the code is right

**Means at 150 / 300 / 600 / 1,200 names (law A).** All four rules match `analysis.json` on every field, with zero differences:

| Quantity | 150 | 300 | 600 | 1,200 |
|---|---:|---:|---:|---:|
| Relations | 2.125 | 9.125 | 34.59 | 101.69 |
| Rank | 2.125 | 9.0 | 33.84 | 96.53 |
| Kind sets | 6.69 | 40.78 | 305.5 | 1,569.2 |
| Forced pinned parities | 60.84 | 146.97 | 323.72 | 693.66 |
| Least-name witnesses | 1.875 | 8.28 | 31.91 | 95.41 |
| Old writes | 252.75 | 504.81 | 993.28 | 1,963.5 |

**Pooled ratios.** All match exactly:
- relations, law A: 4.294, 3.791, 2.939;
- per-history median 2.914; leave-out 2.987, 3.013 and 2.999;
- walk law 4.062, arm D 2.812, tree start 3.973.

My bootstrap intervals with another seed agree with the study's to Monte Carlo error. For law A they are 3.31–5.69, 3.28–4.44 and 2.69–3.28; at the last doubling they are 3.05–5.88 (walk law), 2.50–3.29 (arm D) and 3.29–4.90 (tree start).

The local exponents in names are 2.10, 1.92 and 1.56 (law A).

**The bound in code is right.** In `pin_reader.read_pin` a kind is tested only after the member's pinned parity is found forced, so kind events ≤ forced-parity events on every pin. On the stored data:
- no held-pin row, at any history or size, has more kind events than forced-parity events;
- the stored pin rows sum exactly to the tally;
- the relations equal the tally's kind events everywhere.

**My own pin reader agrees exactly.** Forced-parity events, kind events, forced names, pin reads and kind sets match, with zero pin mismatches:

| Read | Forced events | Kind events | Kind sets |
|---|---:|---:|---:|
| A_0, 150 names | 89 | 6 | 12 |
| A_0, 300 | 237 | 26 | 87 |
| A_0, 600 | 608 | 107 | 293 |
| A_7000004, 600 | 289 | 31 | 1,897 |
| W_8000000, 600 | 85 | 0 | 0 |
| T_14000000, 600 | 257 | 32 | 129 |
| D_15000000, 600 | 217 | 14 | 41 |

This independently confirms the bound's denominator, the forced pinned parities, which the late-kinds referee did not recount.

### 3. Part 2: exact; the split is exact; the total only grows

- **All 720 reads match.** Across the 72 histories, the words, C_2 to C_5 and the knots inside all equal `out/win_*.json`, with zero mismatches.
- **The split is exact.** It telescopes, and each term is ≥ 0 because C_2 ⊇ C_3 ⊇ C_4 ⊇ C_5 ⊇ R_W.
- **The lemma is proved.** A knot with a fresh name is satisfiable under every state of the older names. Under not-all-equal, two equal old names fix the fresh one, and two unequal old names leave it free. So a birth leaves the older names' words unchanged, and an old write only removes states. On the data, R_W at each larger size is a subset of R_W at the smaller one in 504 of 504 comparisons.
- **The total only grows.** So 16 − log₂|R_W| never falls, and it stays at most 15 because the words are flip-closed.
  - **Caveat.** "The bits hidden from pairs only grow" needs C_2 to stay full. It did on every read, but that rests on the growers' faithful gate. The finding should say it is the total that is monotone.
  - **The terms are not monotone.** For names 100 to 115 under law A, the term for facts needing six or more names falls from 2.30 to 2.14 at the last doubling. The tree start's five-name term for the first 16 names goes 0.84, 0.83, 0.80.
- **The rise counts reproduce:**
  - names 100 to 115: 32 of 32 rise at every doubling (law A), 16 of 16 (walk law), 12 of 12 (arm D), 12 of 12 (tree start);
  - first 16 names, 600 → 1,200: 29 of 32 rise, 3 are equal, none falls;
  - median gains for names 100 to 115 under law A: 2.152, 1.080 and 0.621 bits.

### 4. The rate: supported only as a local count, and the bound is weaker than written

- **The count's rate is measured, locally.** Law A's relations grow ×4.29, ×3.79 and ×2.94 per doubling against knots ×2.0. Every interval excludes 2, and the exponent falls (2.10, 1.92, 1.56).
  - **The other rules agree only at the last doubling.** Arm D's first doubling is ×2.12 (1.55–3.33), which does not exclude 2. Its exponents go 1.08, 1.76, 1.49. The walk law's go 3.46, 2.13, 2.02 and are not falling at the end.
- **"It is bounded" is conditional, and the premise is slipping.** The premise is that forced parities per held pin stay flat. They do not:
  - law A: 0.085, 0.099, 0.107, 0.113, so they are rising now, not "if they start rising";
  - tree start: 0, 0.030, 0.092, 0.133, with forced parities ×3.01 at the last doubling;
  - arm D alone is flat.

  There is no proved ceiling on forced pinned parities per pin. A pin's forced class triples can number far more than its classes. At the last doubling's ratios, the kinds' share of forced parities reaches 1 after:

  | Rule | Further doublings | Names (about) |
  |---|---:|---:|
  | Law A | 6.1 | 81,000 |
  | Walk law | 5.0 | 38,000 |
  | Arm D | 7.0 | 150,000 |
  | Tree start | 5.5 | 55,000 |

  This needs the premise to hold that long. "Must end within a few more doublings" is not supported.
- **Where the counted facts sit** (`ref_where.py`; pin plus least-name class representatives).
  - Under every rule and at every size, no relation has its oldest name at or past N/4.
  - Under law A at 1,200 names, 57% hold a name below 10, 42% have their oldest name in 10 to 74, and 0.6% in 75 to 299.
  - 75% have all five representative names below 300, and only 2.8% have a representative at or past N/2.

  The superlinear count is accumulation among the oldest names. This matches the late-kinds study and the lemma: old writes on old names make new old-name facts. It is not facts forming across the stage.
- **What held-pins-only misses** (`ref_twostep.py`). Pins at two steps with both names ≥ N/16 carry almost no kinds:
  - At 150 names, all of them read: 0.125 kind events per law-A history against 2.12 held.
  - At 600 and 1,200 names: 0 in 48,000 sampled law-A two-step pin reads each. By the rule of three that is below about 3.5 per history at 1,200, under 3.4% of 101.7. The walk law and arm D show 0 as well; the tree start shows 1 at 1,200.

  Two kinds of pin are never read:
  - two-step pins with a name below N/16;
  - pins three or more steps apart.

  Those old names are exactly where the counted relations sit. So the miss is unbounded where it matters and could bias the rate either way. The late-kinds referee found that 10% of the rate study's sets at 150 names have no held pin.
- **The fixed sets' rate.** For names 100 to 115 the gains per doubling roughly halve:
  - law A medians: 2.15, 1.08, 0.62;
  - walk law: 1.16, 1.08, 0.77;
  - arm D: 1.79, 0.99, 0.74;
  - tree start: 2.67, 1.36, 0.63.

  *Intuition, not evidence:* a halving series would level off near 5 to 5.5 bits under law A, far below 15. The finding's open question is fair.

### 5. The reading: fair in substance, but the headline overclaims

- **Count is not information.** By the study's own derivation, bits do not add across facts that share names. What the whole stage hides from its pairs is n − log₂|states| ≤ n − 1 bits: emergent information in bits cannot outgrow the names. Every relation also follows from the knots (R = C_3). The measured rate is a rate of derived five-name facts. "Emergent information grows faster than the stage" should be "the count of five-name emergent facts grows faster than the stage".
- **The trend in where the bits sit runs the other way in share.**

  | Law A, names 100 to 115, share of total | 150 | 300 | 600 | 1,200 |
  |---|---:|---:|---:|---:|
  | Facts needing six or more names | 0.93 | 0.77 | 0.60 | 0.48 |
  | Five-name facts | 0.03 | 0.19 | 0.34 | 0.44 |
  | Four-name facts | 0.04 | 0.04 | 0.06 | 0.08 |
  | Five names and wider, together | 0.96 | 0.96 | 0.94 | 0.92 |

  In absolute bits the five-and-wider facts grow (0.56 → 4.13). As a share, the hidden bits move toward smaller parts as a set ages: walk law 0.76 → 0.64 for six or more names, arm D 0.75 → 0.64, tree start 0.77 (at 300 names) → 0.48. Names 300 to 315 sit at 0.95 to 0.97 for six or more names while young. "It lives more and more in facts wider than four names" and "Where it lives: more and more of it is in facts no part smaller than five names shows" are true only in absolute bits. They should say that the share in the widest facts halves while five-name facts take it over.
- **Labels.**
  - **The tree start's "150" read** is the bare 203-name tree with no birth after the start (births 0 in both readers). So its "150-name" values are at 203 names: 0 relations, 0 forced parities, 4.21 bits for the first 16 names and 0.04 for names 100 to 115. Its first "doubling" is 203 → 300.
  - **"About 41 knots inside, all written by 150 names"** fails on A_6 and A_7000018, each of which gains a knot inside the first 16 names after 150 (mean 40.75 → 40.81). It also fails on 3 of 16 walk-law, 2 of 12 arm-D and 4 of 12 tree-start histories.
  - **"No knot among names 100 to 115"** holds on 32 of 32 under law A but fails on one history in each other rule. That is fine as written for law A, but the other-rules table should say so.
- **Prediction scoring is correct.** S1 (0.9493 < 0.95), R3 (2.99 against 2.94) and F2 (12 of 16) missed. S2, S3 (×1.156, ×1.081, ×1.059), S4, F1 (30 of 32) and F3 (29 of 32) held, as did the thread's three.

  Three caveats:
  - **Little information in the "rise" predictions.** F3 and the thread's first prediction carry little: the lemma makes a fall impossible, so only "equal" could fail them.
  - **The thread's three came after the pilot.** They were written after the A_0 pilot had shown each of them on one history. The finding should say so, as the instrument does.
  - **Part 1 is descriptive.** Its values were computed before the freeze.
- **Words.** "The not-all-equal triangle's silence, one size up" names the program's three-name knot with a word from a two-dimensional space. It should read "the not-all-equal knot's silence"; the literature's name, if wanted, goes in once and marked. I found no other such word. "Window" is not on the list, but "fixed set" is plainer.
- **Weighting.** The headline's "comes to hide several bits" should name its weighting in place ("in support, equal weight on words"), not only in the nonclaims.

### 6. Does it answer G6's open item?

**Partly.** G6 asks how much a whole hides from its parts, and how that grows as the system grows. The study gives two local measurements:
- a rate for a count of five-name facts, concentrated on the oldest names;
- how a fixed set's support bits grow as the stage grows around it.

The second is a fixed whole in a growing system, not a growing whole. Neither measures the whole stage's own E from pairs, n − log₂|states|. That is the direct G6 quantity at the system level: all of it sits at three names, it is capped at n − 1 bits, and its rate under a uniform growth rule is open. The goal entry should record the open item as "locally measured in two senses; the whole stage's bits not measured", not "measured".

## Required fixes

1. **Retitle and reword the count claim.** "The count of five-name emergent facts grows faster than the stage" (by count, not information). Add that the whole stage's bits from its pairs are at most n − 1, and that every counted fact follows from the knots.
2. **Replace "It is bounded … within a few more doublings, unless forced parities per pin start rising".**
   - Say the bound is conditional on forced pinned parities per held pin. Those already rise under law A (×1.16, ×1.08, ×1.06) and the tree start (×1.46 at the last doubling).
   - At the last doubling's ratios the share reaches 1 after about 6 more doublings under law A (5 to 7 across rules, roughly 40,000 to 150,000 names).
   - Same for "bounded by the forced pinned parities, which grow in step with the stage".
3. **Say where the counted facts sit.** Every relation holds a name below N/4. Under law A at 1,200 names, 57% hold a name below 10 and 75% have all representative names below 300.
4. **Fix the Part 2 reading.** In absolute bits the five-and-wider facts grow. As a share, the bits in facts needing six or more names halve (0.93 → 0.48 under law A) while five-name facts rise (0.03 → 0.44).
5. **Fix the labels.**
   - The tree start's first read is 203 names with no birth, and its first step is 203 → 300.
   - The first 16 names' knots are "nearly all" written by 150 names: 2 of 32 law-A histories gain one later.
   - One history in each other rule has a knot among names 100 to 115.
6. **State that it is the total 16 − log₂|R_W| that only grows.** It equals the bits hidden from pairs because pairs saw nothing on every read; the individual terms can fall.
7. **Words:** "the not-all-equal triangle's silence" → "the not-all-equal knot's silence".
8. **In the predictions section, say the thread's three were written after the A_0 pilot.** Also note that rise predictions cannot fail by a fall (the lemma).
9. **In "Nonclaims", add the unread pins:** pins at two steps with a name below N/16, and pins three or more steps apart, which sit where the relations concentrate.
10. **G6 entry:** record the result as two local measurements, and keep the whole stage's bits (n − log₂|states| against n) as open.

## What I could not check

- **The whole stage's bits from its pairs.** No model counter is installed, so I could not estimate n − log₂|states| at 150 to 1,200 names.
- **Kinds under unread pins.** Pins at two steps with a name below N/16, and pins three or more steps apart, are absent from the stored reads.
- **Sizes past 1,200 names.** The 2,400-name predictions (T1 to T6) and the rerun predictions (R1, R2, R4 to R6) were not run by the study, and not by me.
- **The advisor's original predictions.** The hivemind entry does not store the advisor's prediction text, so I could not confirm the frozen table equals what the advisor wrote before Part 1 was computed.
- **Pin reads at 1,200 names.** My own pin reader covered 7 history-size pairs up to 600 names, not 1,200. At 1,200 I relied on the stored reads, whose kind sets the late-kinds referee reproduced on parts of two histories.
- **The histories themselves.** I took the stored histories as given.
