# Does the knot law reappear one level up, on pair-choices?

**Question.** A four-name parity stage, laid on a held pair (p, q), copies the pair's distinction (p equal to q, or not) onto two fresh names, and the gate accepts it write by write. A knot (u1, u2, u3) says its three names are not all equal. Seen from a name r, that is the same as saying the three distinctions u1 ⊕ r, u2 ⊕ r and u3 ⊕ r are not all equal.

So lay three copies, on (u1, r), (u2, r) and (u3, r). Do the six fresh names then hold the knot law on their three pair-choices: exactly the 16 words whose three copied distinctions are all equal missing, every five-name part free? That would be the knot law reappearing one level up, every part free, gate-passing and growable. [Attaches](../PARITY-ATTACH-20261209-001/decision.md) · [Closures](../STOCK-CLOSURE-20261209-001/decision.md)

**Bases.** [Bases](bases.py) Grown stages holding a knot K and a name r with every (ui, r) held and r free of K: the four names miss exactly K's four words.
- **(a)** The earliest such prefix of four stored histories (law A seeds 0 and 2; walk law seeds 1 and 3). These are grown by the law, every prefix through the gate.
- **(b)** Three such (K, r) drawn with seed 1 from all valid ones on each history's stage at 300 births, with their count recorded.
- **(c)** The control base, described below.

**The lift.** [Lift](lift.py)
- **The copies.** For each of the 16 parity stages and each of its two held pairs of the four names as entrance, three copies are laid on (u1, r), (u2, r) and (u3, r). Every write passes the archived gate on the whole stage and pays a held pair, with at most one fresh name.
- **Recorded:**
  - the far names' missing words;
  - whether they are exactly the 16 with all three distinctions equal;
  - the five-name parts;
  - the whole stage's forced parities.
- **Expected:** exactly the 16 words, every part free, three forced parities (one per copy).
- **The first step ("own" mode).** Copies on K's own three pairs. Expected: 24 allowed words (the copied distinctions of weight two) and three forced parities.

**Scaffolds, varied.**
- **Which stage** (16, which are 6 up to relabelling).
- **Which entrance** (both held pairs of the four names).
- **Which base:** four histories, two laws, earliest prefix or 300 births, and up to three (K, r) per stage.
- **Which pairs:** seen from r, or K's own.

**Seen before the freeze.** On law A seed 0's first 59 knots (30 names), with K = (9, 14, 16) and r = 8, both entrances of the 21-knot stage give exactly the 16 words with every part free and three forced parities.

**Decision.** Counts per mode over every (base, stage, entrance): grown write by write, faithful, the expected result. Any run that is not grown or not as expected is reported with its base and stage; a "cannot" is unverified until refereed.

**The reading, before the run (the advisor's).** This is a dictionary, not a second law. By the flip, a knot on (u1, u2, u3) is already the knot law on the pair-choices (ui, r), for every r; the copies carry those three choices onto disjoint fresh pairs. What the run tests is that legal writes do this, write by write, with every five-name part free. With K deleted, the six names should be full. A copy should be refused at its first write exactly when a pair of other names is knotted with both names of its entrance pair (recorded per pair).

**Control.** Three names that are not a knot, each tied to r, with the four names free (law A seed 0 at 300 births): the six far names should miss nothing.

**Frozen predictions (the advisor's).**

| Prediction | Credence |
|---|---:|
| Every grown seen run is exact: 16 words, all-equal distinctions, parts free, three forced parities | 0.97 |
| A run grows exactly when the incidence test passes on its three pairs; failures come at a copy's first write | 0.97 |
| Every base grows, seen mode | 0.80 |
| Every base grows, own mode | 0.70 |
| Own mode on every grown run: 24 allowed words, weight two, three forced parities | 0.95 |
| K deleted leaves the six names full wherever the stage stays faithful | 0.90 |
| An earliest base is found on all four histories | 0.85 (held in the timing check) |

**Compute.** Seconds per run; about 32 runs per base, 16 or so bases, two modes.
