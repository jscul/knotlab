# Does one law form joins of every depth by itself? Contract for the run

Epic `SELF-LAYER-LAW-20261208-001` (goal G18), 2026-12-08. Written before any history of the run was grown or read (the
pilots grew seeds 0 to 3 to 300 births, and seeds 1 at 9/10 and 0 at 1/2 to 3,000 births, for timing only; none was
read). The canonical K1–K3 test is unchanged.

## The run

- **Law.** The walk law (A477): from the single knot, a uniform held pair; with chance b an old third at the end of a walk
  from a uniform name of the pair, stopping after each step with chance 1/2; otherwise a fresh name; the archived
  whole-stage gate. Grower `grow_walk.py`.
- **Arms.** b = 9/10 (registered) and b = 1/2 (the second choice of the weighting). Seeds taken in order from 0 until 16
  histories grow past name 500 in each arm; stalls recorded (about half of law A's seeds stall at birth 3 at 9/10).
- **Reading.** As ONE-LAW-CHANCE-20261208-001: each history read against its first 100 names (A466), every later knot an
  upper birth, up to the birth that would bring name 500 (`mk_tape.py` there); the frozen reader through the window-saving
  driver, cut at 45 minutes; the pairing ladder's rerun (full panel first) and the separate recheck (`read_cells.py`);
  any join passing them is then checked part by part by READER-GUARD's guard. A join counts only through these exact
  part-by-part checks, never through the reader's own depth credit.
- **Decision.** An arm *joins* when at least 2 of its 16 histories have a join passing the six tests, the recheck and
  the guard.

## What the run can and cannot say

The study's theorem (in preparation) is about infinitely many joins on one history; the chance per attempt in its proof
is astronomically small, so a window of 400 names is not expected to show one, and a zero does not test the theorem. The
run asks whether the walk law shows joins early, against law A's zero over the same reading (48 histories).

## Predictions

| # | Prediction | Credence | Fails when |
| --- | --- | --- | --- |
| W1 | At 9/10, joins on 0 of 16 histories | 0.85 | any |
| W2 | At 1/2, joins on 0 of 16 histories | 0.7 | any |
| W3 | At 9/10, at least 0.85 of the ladder's rows fail at the full-panel rung or earlier | 0.75 | fewer |
| W4 | At 9/10, between 5 and 13 of the first 18 seeds stall | 0.8 | outside |

The advisor's predictions in this study were made for the near-third law L_4 (0 of 16 at 9/10, 0.9; 0 of 16 at 1/2,
0.75), not for the walk law; these are mine, written from them and from law A's record.

## Scaffolds

The walk law and its weighting (A477; b swapped between the arms, the stopping chance not swapped), the reading against
the first 100 names (A466), the reader's stored readings as the ladder's parts (A464).
