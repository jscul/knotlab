# What makes a native reading pass up, read with no plant, and how deep do its sources go?

**Question.** The copy study found B394's example test passing on 16 native rows at 10 writes. Its referee showed the planted copy only copies the row's reading: two of the test's four conditions hold for every row with a legal copy, and the other two are statements about the native stage. So the mark of those rows can be read on every row with no plant, including the 278 rows whose tied pair is in a knot.

What makes the six-name relation "a = b and c = d force x = y = 1 − a" on those rows: how many older facts deep do its sources go? [Copy study](../COPY-UP-20261208-001/decision.md)

**Part 1: the mark with no plant.** [Script](rowmark.py)
- **Rows.** All 389 native (0, 2) rows (the 16-to-12 census's exact rerun).
- **Each knot.** For each knot (x, y, t) on the write's third, other than the write, three statements:
  - Q = (a, b, x, y) is a one-pair implied knot just after the write;
  - S1: without the carrier, the row's four missing words have states;
  - S2: without the write and the carrier, with Q's words forbidden, they have none.
- **A row passes** when some knot gives all three. The six-name relation is also read with and without the carrier.
- **Asserted against a known answer:** the unheld rows that pass are exactly the copy study's 16. The new count is the held rows.

**Part 2: the depth.** [Script](depth.py) Per row and per value v of c = d, on the stage before the write, under the pins a = b = 0 and c = d = v. This is the advisor's recursion, with one change noted below.
- **Facts.** Φ(z) holds when the pins force z. Its fall is the least prefix that forces it, found by binary search with both sides asserted.
- **Joint.** Φ(z) is joint when it holds, and neither pin set with c unpinned nor with d unpinned forces z. The third t must be joint for both values on every row (asserted).
- **Carriers.** A carrier of Φ(z) is a knot (p, q, z) whose p and q the pins force, both opposite to z.
- **The change.** The carrier must be present when Φ(z) first holds, and its parents' facts must hold no later. The advisor's design ordered carriers by knots from the pins. But one-knot propagation from the pins does not reach the third on the pilot rows (the pins force it only by case analysis), so the order by fall is used, with cycles cut by the recursion stack. Knots from the pins are still reported, as propagation rounds and as graph steps.
- **The recursion.** From t, follow each carrier into its joint parents.
  - **Joined:** a carrier with no joint parent is a joining knot, where one parent reads c and the other d. The two four-name facts there are recorded: their words, whether every part is free, and their falls.
  - **Open:** no admissible carrier; the depth is a floor.
  - **Lower:** a fall inside the 94 lower.
- **Depth.** ρ_v is 1 plus the largest depth of the joint parents of a carrier, least over carriers (the greatest is also recorded). Reported by rows and by writes.

**Seen before the freeze.** Pilots on open 94 seed 14:
- Part 1: 2 of its 5 rows pass, one unheld (the copy study's) and one held.
- Part 2 (after the change): depths 1 to 9, mostly open.

**Checks.**
- Part 1 reproduces the copy study's 16 on the unheld rows (asserted in the analysis).
- t is joint on every row.
- Passing rows have ρ ≥ 2 for some value (the advisor's lemma).
- Knots from the pins for t, by v and by held or unheld (the advisor's bounds, reported, not asserted, since the distance is redefined).
- The falls of "the pins force t" on the 10 passing writes, beside the referee's first-prefix values (expected, not forced).

**Scaffolds.**
- **The pins' sign** (a = b = 0, by the flip).
- **The order by fall.**
- **The single-knot carriers.**

**Frozen predictions (the advisor's).**

| Prediction | Credence |
|---|---:|
| Unheld rows: exactly the 16 at 10 writes | 0.97 |
| At least one held row passes | 0.93 (seen in the pilot) |
| 15 to 55 held rows pass | 0.65 |
| No row has two passing knots | 0.85 |
| t joint on all 389 rows | 0.97 |
| Every passing row has ρ ≥ 2 for some value | 0.90 |
| Largest ρ is exactly 2 on at least 5 of the 10 writes | 0.55 |
| ρ ≥ 4 on some write | 0.15 |
| The three knot-count bounds hold | 0.90 (distance redefined: reported only) |
| Chain complete (joined) for both values on at least 6 of 10 writes | 0.60 |
| Falls equal the referee's values on all 10 writes | 0.80 |

**Compute.** Seconds per 94 tape in the pilot; the one-law histories carry most rows. Eight at a time, under an hour.
