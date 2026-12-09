# B394's example test, read on the stage with no plant, marks 51 native rows at 31 writes; no passing row's sources close for both values

**Read on the stage with no plant, B394's example test marks 51 of the 389 native (0, 2) rows, at 31 writes.** It recovers exactly the copy study's 16 rows whose tied pair is in no knot, and marks 35 more whose tied pair is in a knot. On those 35 the archived gate refuses the copy's closing every time, so the mark there is a reading of the stage only. An *implied knot* is a set the stage constrains as a whole with every part free. A row is a native four-name reading of class (0, 2), made at one write (a, b, t).
- **What the mark is.** A row passes when the pins a = b and c = d force the third t only through one carrier knot (x, y, t). Without that carrier, they must still force x and y, and Q = (a, b, x, y) must be a one-pair implied knot.
- **What the two statements are** (the referee's check on all 4,205 one-pair candidates).
  - S2 is exactly B394's six-name relation "a = b and c = d force x = y = 1 − a", on the stage without the carrier.
  - S1 is exactly "without the carrier, the pins do not force t = a".
  - On all 51 passing knots the relation holds with and without the carrier.
- **One knot per row.** No row passes through two knots.
- **The sources do not close.** Trace them back from t through single-knot carriers present when each fact first holds. On no passing row does a chain close for both values of c = d at joining knots, where one parent reads c and the other d. On 41 or 42 of the 51 (by the reading), no chain closes for either value. The chains stop at facts the pins force, at the knot where they first hold, only by case analysis; what lies behind those facts is unread.

All of this is computed with no reader, refereed (confirmed with fixes; the referee recomputed every row with its own code and matched every value). [Instrument](instrument.md) · [Analysis](analysis.json) · [No-plant test](rowmark.py) · [Depth](depth.py) · [Referee](referee-R1/report.md)

**Part 1: the mark with no plant.**

| Rows | Count | Passing | Writes |
|---|---:|---:|---|
| (0, 2), tied pair in no knot | 111 | 16 (exactly the copy study's) | 10 |
| (0, 2), tied pair in a knot | 278 | 35 | 27 (6 shared with the unheld rows) |
| All | 389 | 51 | 31 |

- **Equivalence with the planted test.** The no-plant test is equivalent to the copy study's second test, held rows included, as a statement about the stage. The referee derived this and checked it on 16,820 plants with the gate set aside, 12,008 of them on held rows.
- **Forced, not tested:** "exactly the 16 unheld rows" and "t joint on all 389". The 35 held rows were first seen in the pilot.
- **Where.** On one-law histories at 9/10, seeds 0, 2, 6, 10, 15 and 16 hold 11, 2, 11, 14, 3 and 7 rows. One-law 1/2 seed 1 holds 1, and open 94 seed 14 holds 2.

**Part 2: how far back the sources go.** Per row and per value of c = d, on the stage before the write, under the pins a = b = 0 and c = d = v.
- **Facts.** A fact is a name the pins force. It is *joint* when neither c nor d alone suffices. A *carrier* is a knot (p, q, z) whose p and q the pins force opposite to z, present when z is first forced, with p and q forced no later.
- **One walk, not a measure.**
  - The frozen script walks the carriers in one order. It cuts circles (facts that fall at the same knot and carry one another) with its stack, and keeps one memo per fact, so its depth depends on the order. Reversed, it changes on 156 of 778 row-values.
  - It also prefers a closed chain to a shorter open one.
  - Its counts are reported for the record only: largest depth by write 2 to 12; closed for one value on 9 passing rows at 4 writes; closed for both on none.
- **Order-free counts** (the referee's least fixed points on the same graph of carriers).
  - **The least depth** to facts forced only by case analysis at their fall ranges from 1 to 19 by write, with 17 of 31 writes at 6 or more.
  - **The least chain closed by joining knots on every branch** exists for both values on no passing row, and for one value on 10.
- **What survives every reading:**
  - no passing row's sources close for both values;
  - on 41 or 42 of the 51, they close for neither.
- **On held rows a chain can close at the tied pair's own knot,** (c, d, z). There the two "parents" are c and d themselves. This applies to 3 of the 5 held passing row-values with a closed chain (order-free).
- **One-knot propagation** from the pins reaches t on only 30 of 778 row-values. So the advisor's order by knots from the pins could not be run, and its knot-count bounds hold on the 18 row-values where they apply and t is reached, which is nearly vacuous.

**The advisor's frozen predictions** (as rescored by the referee).

| Prediction | Credence | Outcome |
|---|---:|---|
| Unheld rows: exactly the 16 at 10 writes | 0.97 | holds (forced) |
| At least one held row passes | 0.93 | holds (35; seen in the pilot) |
| 15 to 55 held rows pass | 0.65 | holds |
| No row has two passing knots | 0.85 | holds |
| t joint on all 389 rows | 0.97 | holds (forced) |
| Every passing row has ρ ≥ 2 for some value | 0.90 | holds in the walk and directly (51 of 51); 49 of 51 order-free |
| Largest ρ exactly 2 on at least 5 of the 10 writes | 0.55 | fails (1 of 10) |
| ρ ≥ 4 on some write | 0.15 | holds (8 of the 10 writes in the walk, 7 order-free) |
| The three knot-count bounds hold | 0.90 | holds where testable (18 row-values), nearly vacuous |
| Chain complete for both values on at least 6 of 10 writes | 0.60 | fails (none, in every reading) |
| Falls equal the referee's values on all 10 writes | 0.80 | fails (8 of 10) |

**The falls.** On 8 of the copy study's 10 writes, the later of the two values' falls of t equals the copy referee's first prefix for the six-name relation without the carrier. On (136, 192, 513) and (79, 221, 276) the relation already holds before the carrier. There the referee's scan began at the carrier, and t first falls at the carrier itself, one knot later. The two values fall at different knots on 4 writes.

**Not shown.**
- **The sources of facts forced only by case analysis.**
- **The four-name facts at the joining knots.** They are recorded in the outputs but not reported here.
- **B394's own stop rule,** as in the copy study.

**Cost.** 32 stages, eight at a time. Part 1 took minutes and Part 2 under an hour.
