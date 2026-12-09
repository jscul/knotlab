# Which parities does a stage force once one pair is pinned?

**Question.** On the stored histories no stage forces any parity, so every four-name fact is a choice between two pair distinctions, not a full parity class. Pinning one pair, a = b or a ≠ b, makes some names forced (the thirds of the knots on the pair) and ties some pairs (the four-name facts). Does a pin ever force a parity wider than single names and tied pairs, and of what width? A width-w parity under a pin is a fact on w + 2 names. If every part of it is free, it is held by the whole only. [Four-name stock](../FOLLOW-FOUR-20261208-001/decision.md)

**The forced space, exactly.** [Census](pinned.py)
- **The space.** For a pin, the forced exclusive-ors form the space V of vectors orthogonal to every difference of two pinned states. States are drawn with the pin and six random assumptions each, until 40 draws in a row add no rank. Every vector orthogonal to the span is then checked by SAT with an exclusive-or chain: a state giving it the other value is added, until every remaining vector is proved forced.
- **Wider parities.** W is the part of V made of single names and pairs. Modulo W, each tied group counts as one name and forced names drop out. The nonzero vectors of V / W are the genuinely wider parities. Each least width is its number of groups, found by enumerating the cosets.
- **Checked before the freeze.** On 1,523 pins of random small stages, V equals the space computed from every state by brute force, with no mismatch.

**Stages.** [Run](run.sh)
- **Histories:** the 16 census histories at 9/10 (8 under law A, 8 under the walk law).
- **Name 200:** every pair of names 0 to 99, pinned equal (a = b = 0) and unequal (a = 0, b = 1): 9,900 pins per history.
- **Name 600:**
  - the pins found positive at name 200, read again (they stay forced, since later knots only remove states; whether they stay outside W is the result);
  - a seeded sample of 300 pairs of names 0 to 99.

**Recorded per positive pin.**
- dim V, dim W, the extra dimension and the least widths.
- Up to four least-width sets S = {a, b} ∪ T, each graded:
  - its missing words;
  - whether every part is free;
  - whether the join of its parts already gives its allowed words (implied by its parts).

**Assertions and checks.**
- **Forced names.** They are a, b and the thirds of the knots on (a, b) under a = b, and a, b only under a ≠ b; mismatches are counted.
- **Negative control.** For each positive pin, drop every knot holding no forced name. What is left is two-name conditions under the pin, which force only single names and pairs, so the extra dimension must be 0.
- **Positive control** (checked before the freeze): the advisor's stage (0,1,2), (0,1,3), (0,1,4), (0,2,5), (2,5,6), (5,6,7), (3,5,7), (4,6,7).
  - It is faithful and has a grown order.
  - Under 0 = 1 it reads extra 1, width 3, T = {5, 6, 7}, implied by its parts.
  - Its negative control reads 0.

**Decision.** Counts by law and read:
- pins with wider parities, by least width;
- distinct least-width sets by history;
- how many have every part free;
- how many are not implied by their parts.

A set of width 3 or more with every part free and not implied by its parts is the result asked for: a parity under a pin held by the whole only. The count is reported in sets and histories, not pins.

**Seen before the freeze.** A timing run of 100 pairs on law A seed 0 at name 200 found three positive pins, all of least width 3, one with extra 7.

**Scaffolds.**
- **The pinned window** (names 0 to 99) and the read points.
- **The 300-pair sample at name 600** (seed 2).

**Frozen predictions (the advisor's).**

| Prediction | Credence |
|---|---:|
| Control stage faithful and every write legal | 0.85 (held, checked before the freeze) |
| Control reads e = 1, width 3, T = {5, 6, 7} | 0.95 (held) |
| Some pin with e > 0 on at least 1 of 16 histories | 0.80 |
| Some pin with e > 0 on at least 8 of 16 histories | 0.50 |
| If any, the least width found is 3 | 0.85 |
| Some pin whose least width is exactly 4 | 0.25 |
| Every least-width set is implied by its parts | 0.93 |
| A set of width 3 or more with every part free | 0.04 |
| Largest e on any pin is at most 3 | 0.65 (already fails in the timing run: 7) |
| More positive pins under a = b than under a ≠ b | 0.65 |
| All assertions hold | 0.95 |

**Compute.** About 8 seconds per 100 pairs at name 200, so about 7 minutes per history and 16 histories in parallel. Name 600 costs about three times as much per pin.
