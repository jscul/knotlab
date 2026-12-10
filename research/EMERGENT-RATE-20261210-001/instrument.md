# How fast does emergent information grow under a uniform growth rule?

**Question (G6).** How much does a whole hide from its parts, and how does that grow as the system grows? G6's open item is a measured or proved rate under a uniform growth rule ([goals](../../docs/RESEARCH_GOALS.md), G6). This study measures it two ways, on the late-kinds study's stored histories:
- law A, 32 histories;
- the walk law, 16;
- arm D, 12;
- the tree start, 12.

All grow from these growers at 9/10, are not selected for holding the kind, and are read at 150, 300, 600 and 1,200 names.

**What "the whole" can be** (the stand-in advisor's derivation, checked against the records). On a faithful stage each written knot shows exactly its six words and each unwritten triple all eight. So the whole stage hides nothing from its three-name parts: what it hides from its pairs is its knots.
- A whole that hides more than its knots is therefore a set of names with the rest of the stage hidden: EMERGENCE-BITS's setting of hidden joints.
- The five-name kind is one such whole. It is a knot one size up, hiding log₂(32/24) ≈ 0.415 bits from its four-name parts in support, as a knot does from its pairs, and 0 in statistics.
- Bits do not add across facts that share names, so bits are given per fact with their weighting named, and counts carry the rate.

## Part 1: the count of emergent facts (stored reads, no new read)

The late-kinds study read every held pin at each size ([late_read.py](../LATE-KINDS-20261209-001/late_read.py)). Its events are the relation study's relations: a pin, its relation (= or ≠), and a triple of classes of tied names whose parity is forced, witnessed by a kind (A489). Per history and size ([analyze_er.py](analyze_er.py)):
- the relations;
- their rank under each pin (a dependency needs four relations under one pin);
- the kind sets;
- all forced pinned parities, with or without a kind;
- the relations whose least-name member is itself a kind;
- the relations not present at the size before (keys can drift as classes merge).

Each is normalised by names, held pins, old writes and knots. Every new parity on old names is first forced by an old write, and the tree start's 150-name read has no forced parity at all.

The rate per doubling of names is the pooled ratio, with a bootstrap over histories (4,000 draws, seed 20261210), the per-history median ratio, and the ratio without the 1, 3 and 5 histories with the most relations at 1,200 names.

**Bound (the advisor's).** In the code a kind event is always a forced-parity event, so relations ≤ forced pinned parities, pin by pin. If forced parities per held pin stay nearly flat, relations can outgrow the stage only while the kinds' share of forced parities rises, and that share cannot pass 1. The superlinear phase must then end, or forced parities per pin must rise. None of the EMERGENCE-BITS bounds limits a count of facts.

## Part 2: what a fixed set hides, split by part size (the run)

For a set W of 16 names on a stage, [windows.py](windows.py) reads:
- R_W, every word W takes on the allowed states (enumerated by SAT with blocking);
- C_k, the words on W that agree with every k-name part's words.

Then W hides log₂|C₂| − log₂|R_W| bits from its pairs (EMERGENCE-BITS' E). That splits exactly into terms for the facts first seen at each part size:
- three names: log₂|C₂| − log₂|C₃|, which includes W's own knots;
- four names: log₂|C₃| − log₂|C₄|;
- five names: log₂|C₄| − log₂|C₅|;
- wider: log₂|C₅| − log₂|R_W|.

What pairs see (forced names and ties) is 16 − log₂|C₂|.

A fresh birth leaves the old names' words unchanged and an old write only removes words, so for a fixed W the bits only grow, and never past 15. Windows: the first 16 names, names 100 to 115, and names 300 to 315 (read once all are born). Each is read at every size, on all 72 histories.

## Seen before the freeze

- **Part 1, all four rules, computed after the advisor's predictions were written.**
  - **Law A, per history:**

    | | 150 names | 300 | 600 | 1,200 |
    |---|---:|---:|---:|---:|
    | Relations | 2.1 | 9.1 | 34.6 | 101.7 |
    | Their rank | 2.1 | 9.0 | 33.8 | 96.5 |
    | Kind sets | 6.7 | 41 | 306 | 1,569 |
    | All forced pinned parities | 61 | 147 | 324 | 694 |
    | Knots | 401 | 803 | 1,591 | 3,162 |

  - **Per doubling (law A):**

    | | 150→300 | 300→600 | 600→1,200 |
    |---|---|---|---|
    | Relations | ×4.29 (3.30–5.78) | ×3.79 (3.29–4.44) | ×2.94 (2.69–3.26) |
    | All forced parities | ×2.42 | ×2.20 | ×2.14 |

    Knots grow ×2.0 per doubling.
  - **Relations per knot (law A):** 0.0053, 0.0114, 0.0217 and 0.0322. The kinds' share of forced parities is 3.5%, 6.2%, 10.7% and 14.7%. Forced parities per held pin are 0.085, 0.099, 0.107 and 0.113.
  - **Walk law:** relations 0.06, 0.7, 3.0 and 12.2; forced parities 20, 60, 129 and 279.
  - **Arm D** relations: 2.2, 4.6, 15.5 and 43.6.
  - **Tree start** relations: 0, 3.7, 43 and 172.
  - The relations equal the tally's kind events on every history and size.
- **Part 2, A_0:**
  - The first 16 names hold 31 knots, all written by 150 names. The bits they hide still rise: 8.22, 8.45, 8.48 and 8.54. The four-name term goes 0.99, 1.10, 1.12, 1.13, the five-name term 0.08 to 0.22, and the wider term 0 to 0.03.
  - Names 100 to 115, with no knot among them, hide 0.5, 2.99, 3.98 and 4.70 bits. The five-name term is 0, 0, 1.20, 2.38; the rest is wider.
  - Reading time: 22 seconds a history.

## Frozen predictions

The advisor's, written before any of the above was computed, under these growers at 9/10 on the big arms, held pins:

| # | Quantity | Prediction | Credence |
|---|---|---|---|
| S1 | Relation rank ÷ relations, every size and law | at least 0.95 | 0.8 |
| S2 | Law A, 600→1,200 relation ratio, 95% interval over histories | excludes 2.0 | 0.7 |
| S3 | Law A forced-parity events per held pin, each doubling | rises less than 1.25-fold | 0.75 |
| S4 | Walk law, 600→1,200 relation ratio interval | excludes 2.0 | 0.55 |
| R3 | Relations counted by the least-name member only, 600→1,200 | ratio at least 0.3 below the any-member ratio | 0.45 |
| F1 | Law A 1,200, the first 16 names (the advisor wrote 20; the thread runs 16 for cost): five-name-and-wider term > 0 | on at least 16 of 32 | 0.55 |
| F2 | Walk law 1,200, the same | on fewer than 8 of 16 | 0.7 |
| F3 | Law A, the first 16 names: total bits rise from 600 to 1,200 | on at least 24 of 32 | 0.7 |

Not run, and so not scored: the advisor's R1, R2 and R4–R6 (they need a rerun of the stored pins), and T1–T6 (2,400 names).

Added by the thread, written after the A_0 pilot (my credences):

| Prediction | Credence |
|---|---|
| Names 100 to 115 under law A: hidden bits rise at every doubling on at least 24 of 32 histories | 0.7 |
| Names 100 to 115 under law A at 1,200 names: mean five-name-and-wider term above the four-name term | 0.65 |
| The walk law's fixed sets hide less than law A's at 1,200 names, every window | 0.7 |

## Decision

Give G6's measured rate:
- the count of emergent facts per doubling, against knots, under each rule, with intervals;
- the fixed sets' bits by part size as the history grows.

Say plainly that the rate is local (150 to 1,200 names) and that the superlinear phase is bounded by the forced parities.

**Compute.** Part 1 reads stored files (seconds). Part 2 takes about 22 seconds a history: 72 histories on 8 processes, a few minutes.
