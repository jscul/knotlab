# Counted once, most coherent structures from 24 names on are three-part: the names split into three near-equal parts and every knot holds one name of each

**The question.** Counting each faithful stage once (the counting-once study), the largest family from 12 to 30 names has no common name. What is it ([counting once](../COUNT-ONCE-20261210-001/decision.md), direction #1)?

**The answer.**
- **From 24 names on, most of the family is three-part stages.** The names split into three near-equal parts and every knot holds exactly one name from each part. The literature calls them 3-partite 3-uniform hypergraphs.
- **How many.**
  - Exactly three-part: about two thirds of the drawn members at 24 names, nine in ten at 27, and 73 of 75 at 30.
  - The rest miss a split by only one to a few knots.
  - At 21 names about half are three-part.
- **What they look like.** Each crossing triple (one name from each part) is a knot with share about 4/n, so there are about 0.14 n² knots. A pair from different parts lies in 1.3 knots on average.

## Members drawn under the count-once weighting

The counting-once Metropolis chain ran 400,000 steps from several starts, and 25 members were drawn from each run's second half. A member is three-part when some split works; the referee rechecked every member with its own code.

| Names | Chain (start) | Share exactly three-part | Changes of split among its three-part members |
|---:|---|---|---|
| 18 | 1 (sparse) | 0.04 (the rest miss 1 to 7 of about 41 knots) | – |
| 21 | 3 (sparse) | 0.56, 0.56, 0.48 | 3, 3, 2 |
| 21 | 1 (three-part on a (5,7,9) split) | 0.64 | 3 |
| 24 | 3 (sparse) | 0.52, 0.72, 0.76 | 1, 0, 1 |
| 27 | 3 (sparse) | 0.96, 0.76, 0.96 | 0, 0, 0 |
| 27 | 1 (three-part on a (7,9,11) split) | 0.88, on (8,9,10) | 1 |
| 30 | 3 (sparse) | 0.96, 0.96, 1.00, all (9,10,11) | 0, 0, 0 |

- **Every three-part member has exactly one split:** 269 of 269 (SAT enumeration, rechecked by the referee).
- **The members that miss a split miss few knots:** 1 to 9 at 24 names, 1 to 3 at 27, and 1 at 30.
- **A chain started on a split of another type moves to near-equal parts** and stays three-part.
- **Read the shares per chain, not per member.** At 27 and 30 names a chain keeps one split through its second half, so its 25 members are close to one sample. At 21 names chains change split two or three times.
- **The one-name starts stayed one-name** at 21 and 27 names (0 of 25 three-part). That family's size is known exactly and is far smaller: 26 bits below the family at 21 names, about 40 at 27. At these run lengths the chain does not leave it, so the draws show what the chain reaches from sparse and three-part starts. The guard against a heavy family that no start reaches is the count below.

## The three-part count against the family

A ladder confined to the triples of one split counts the stages that are three-part for that split ([ladder_tri.py](ladder_tri.py)). It uses the counting-once identity inside X × Y × Z, from an exact base.
- **Checks.** The referee checked the identity and the base exactly. The ladder matches exact counts at 6 names (every level) and at 9 names (within 0.3 bits). The referee's own ladder at 21 names reproduces two types within 0.15 bits.
- **The total.** Multiplied by the number of splits of each size type and summed over types within two of equal parts, the ladder counts the three-part stages. There is little double counting, since every drawn member has one split.

| Names | Three-part stages, log2 | The whole family, log2 (counting-once records; their referee) | One-name stages |
|---:|---:|---|---:|
| 12 | 64.0 (equal parts only) | 66.5–67.1; 67.4 | 58.6 |
| 18 | 157.6 (equal parts only) | 160.4–161.6; 160.4–161.3 | 140.2 |
| 21 | 219.4 (five types) | 220.0–221.0 | 194.4 |
| 24 | 289.3 (equal parts only) | 282.7–288.7; 287–288 | 257.6 |
| 27 | 367.7 (five types) | 353.8–370.3; about 369 | 329.8 |
| 30 | 454.0 ((9,10,11) alone) | 442.4–449.2; 455.7 | 410.9 |

- **At 21 names the comparison is a real cross-check,** since the family is known there to about a bit. Three-part stages are 1/3 to 2/3 of it, and the draws give 56 of 100. The two are independent and agree.
- **At 24 to 30 names the family values are good only to about 5 to 10 bits.** The three-part count equals or exceeds them, which is consistent with "most of the family", but the share there rests on the draws.
- **At 12 and 18 names** the equal-parts count is 3 to 4 bits below the family. Other types would add 1 to 2 bits, so three-part stages are roughly a sixth or less there.

## Why three-part: two exact facts and a resemblance

- **Every three-part stage keeps rich states.** Whatever its knots, setting one part all 0, another all 1 and leaving the third free satisfies every knot. So a three-part stage is faithful exactly when every crossing triple that is not a knot is one-colour in some state (proved; the referee checked it exhaustively at 6 and 9 names).
- **Every faithful stage is free of {abc, abd, cde}.** If a = b, then c = d ≠ a, so e = a, and (a, b, e) loses two words. This is the archived gate's `bad_fan` refusal, the literature's F5. The referee also checked it on every set of triples at 4 to 6 names and on all 425 drawn stages.
- **A resemblance, not a mechanism (an intuition).** Counting each labelled system of triples once, almost all F5-free systems are three-part (Balogh and Mubayi, "Almost all triangle-free triple systems are tripartite", Combinatorica 32 (2012) 143–169, cited from its bibliographic record). Two cautions, from the referee:
  - **Their count is ruled by dense systems,** about half of a split's crossing triples (about n³/54). The stages here write about 4/n of them. At that sparsity a statement of this kind can switch off. The analogous statement for pairs holds only above about n^{3/2} pairs (Osthus, Prömel and Taraz, cited from memory).
  - **F5-freeness alone does not pick the shape at small sizes.** At 6 names, 7,903 sets of triples are F5-free and 7,453 are faithful, and only about half of either are three-part.

  So the three-part shape here is a property of the count at larger sizes. The gate's refusal pattern plays the role of the theorem's forbidden pattern, but the theorem does not cover this regime.

## The frozen predictions

| # | Prediction | Outcome |
|---|---|---|
| V1 | 27 names: ≥ 80% exactly three-part | Fails as written (71% pooled over all five chains). Holds for the chains that left their start (89%). |
| V2 | 27 names: each chain keeps one split | Fails: the chain started on (7,9,11) moves one name once. |
| V3 | 27 names: ≥ 2 of 3 sparse chains on (8,9,10) | Fails: 1 of 3. |
| V4 | 21 names: 15% to 55% | Holds: 44.8%. |
| V5 | 27 names: one split per member | Holds: 89 of 89. |
| V6 | 27 names: (8,9,10) per split 0.5 to 3 bits below (9,9,9) | Holds: 2.72 bits. |
| F1 | 27 names: ≥ 4 of 5 chains ≥ 80% three-part, the one-name start among them | Fails: three chains, and the one-name start is not among them. |
| F2 | 21 names: pooled 20% to 70% | Holds: 44.8%. |
| F3 | 27 names: the three-part count within 5 bits of the family | Holds, weakly: the family is known only to 5 to 10 bits. |
| F4 | 27 and 30 names: (k−1, k, k+1) the largest type | Fails at 27 (equal parts larger by 0.28 bits); not tested at 30. |

## Nonclaims

- **Sizes.** Up to 30 names. On the stand-in advisor's fits, one-name stages could lead again somewhere between 130 and 200 names. Nothing here decides that.
- **What is counted.** Single-write stages, labelled.
- **Reach.** The draws show what the chain reaches from sparse and three-part starts; a heavy family no start reaches is guarded against only by the count, which is tight only at 21 names.
- **Not run.** The advisor's one-step identity on the draws, the share identity at 18 names, and the states beyond 2^a + 2^b + 2^c − 3 at 27 names.
- **The frozen instrument's pilot line.** "73 of 73 at 24 and 30 names" is 73 at 30 alone; with 24 names it is 123 of 123.
- **The job's switch count** compared only successive members that are both three-part, so it missed changes of split across members that are not. This table uses the referee's recount, also in [switches_recount.json](switches_recount.json).

Computed; refereed (confirmed with fixes, which are made here). [Instrument](instrument.md) · [Analysis](analysis.json) · [Draws and counts](runs/files/) · [Pilots](pilot/) · [Referee](referee-R1/report.md)
