# What is the family the structure favours when each stage counts once?

**Question.** The counting-once study found that, counting each faithful stage once, the largest family from 12 to 30 names has no common name, and it left the family undescribed (its direction #1, given the go-ahead). What is it?

**Reads** ([draw.py](draw.py), [read_shape.py](read_shape.py), [three_parts.py](three_parts.py), [splits_count.py](splits_count.py), [ladder_tri.py](ladder_tri.py)):
- **Members** are drawn by the counting-once Metropolis chain: 400,000 steps, 25 stages from the second half, one every 8,000 steps.
- **For each member:**
  - knots per name and per pair;
  - τ, exact by integer programming;
  - the fewest knots that miss a **three-part split** (MaxSAT). A three-part split divides the names into three parts so that every knot holds one name of each; the literature calls such stages 3-partite 3-uniform hypergraphs, named once.
  - the split itself and the number of splits that work (SAT enumeration);
  - the number of states (where n ≤ 26).
- **The three-part count.** A ladder confined to the triples of one split counts the stages that are three-part for that split, by the same acceptance-ratio identity inside X × Y × Z.
  - The base is exact: Σ_{i,j} (−1)^{i+j} C(a,i) C(b,j) ((a−i)(b−j))^c at c knots, where a ≤ b ≤ c are the part sizes.
  - Multiplied by the number of splits of each size type and summed over types, it counts the three-part stages, up to stages that work for several splits.

## Seen before the freeze (pilots)

- **Draws** (seed 1 at 18, 24 and 30 names; seeds 2 and 3 at 24 and 30). Members exactly three-part, by seed:

  | Names | Seed 1 | Seed 2 | Seed 3 |
  |---:|---:|---:|---:|
  | 30 | 24 of 25 | 24 of 25 | 25 of 25 |
  | 24 | 13 of 25 | 18 of 25 | 19 of 25 |
  | 18 | 1 of 25 | – | – |

  The other members at 18 names miss by 1 to 7 knots. The parts are near-equal: (9,10,11) at 30 names, and (8,8,8) or (7,8,9) at 24.
- **Splits per member.** Every three-part member in the pilot draws has exactly one split: 73 of 73 at 24 and 30 names.
- **Reads at 30 names:** about 130 knots; τ = 9; 8 to 22 knots per name; about half the pairs in no knot; about 4,300 states up to the flip.
- **The confined ladder, balanced splits only:** 64.0, 157.6, 289.3 and 451.5 bits at 12, 18, 24 and 30 names. The family is 67.4, 160.4 to 161.6, 287 to 288.7 and 442 to 456.
  - At 12 names the (3,4,5) type gives 63.5 against 64.2 balanced.
  - At 6 names the confined ladder matches an exact enumeration of all 2⁸ sets of crossing triples within 3% at every level (4, 32.2, 63.2, 49.6, 16.5 against 4, 32, 62, 48, 16).
- **Two exact facts.**
  - A three-part stage is faithful exactly when every unwritten crossing triple is one-colour in some state. The states with one part all 0, another all 1 and the third free already show everything else. (The stand-in advisor, checked by the thread.)
  - Every faithful stage is free of the pattern {abc, abd, cde}: if a = b, then c = d ≠ a, so e = a, and (a, b, e) loses a word. This is the archived gate's `bad_fan`, the literature's F5.

## The confirmation (frozen; fresh sizes 21 and 27 names, fresh seeds)

- **Draws** ([job.py](job.py)) at 21 and 27 names, five chains each:
  - seeds 4, 5 and 6 from sparse starts;
  - seed 7 from a one-name start;
  - seed 8 from a three-part start on a split of another type (k−2, k, k+2).

  Each is read for its three-part share, splits per member and split switches.
- **The confined ladder** at 21 and 27 names for every size type within two of equal parts, and at 30 names for (9,10,11).

### Predictions

The stand-in advisor's:

| # | Prediction | Credence |
|---|---|---:|
| V1 | 27 names: members exactly three-part ≥ 80% | 0.75 |
| V2 | 27 names: each seed keeps one split through the second half | 0.7 |
| V3 | 27 names: at least 2 of 3 sparse seeds on (8,9,10) | 0.55 |
| V4 | 21 names: members exactly three-part 15% to 55% | 0.6 |
| V5 | 27 names: splits per drawn three-part member exactly 1 | 0.85 |
| V6 | 27 names: (8,9,10) per split 0.5 to 3 bits below (9,9,9) | 0.6 |

The thread's:

| # | Prediction | Credence |
|---|---|---:|
| F1 | 27 names: at least 4 of the 5 chains are ≥ 80% exactly three-part in their draws, the one-name start among them | 0.7 |
| F2 | 21 names: pooled share exactly three-part 20% to 70% | 0.6 |
| F3 | 27 names: summed over the five types, the three-part count is within 5 bits of the family (the referee's ~369, the records' 353.8 to 370.3) | 0.6 |
| F4 | 27 and 30 names: the (k−1, k, k+1) type gives the largest count of the types read | 0.6 |

**Not run** (the advisor's checks):
- the one-step identity on the draws;
- the identity at 18 names over many seeds;
- states beyond the 2^a + 2^b + 2^c − 3 that every three-part stage has, at 27 names (n too large for brute force).

**Decision.** Name the family if three-part holds at 27 names and the summed count accounts for the family within the ladders' precision. Otherwise report the reads as the shape.

**Compute.** Draws about 2 to 3 minutes each; the confined ladders 1 to 5 minutes; 21 cases on 8 processes, about 15 minutes.
