# The planted A454 join is legal but not paid

**The advisor's eight A454 births are legal on 26 stretches (every one in both orders; 52 of the 62 orders meeting the
counts, on 17 cuts of 12 stored samples), and no pairing at the last close can be paid at any of them (by hand, and
computed on all 52). Readiness was tested on the intended pair at 2 stretches, where the last close is not ready; it is
untested on the other 24.** The replay asserts every birth, so the law can make this shape. The two intended parts are
both credited by the reader on only 2 stretches (4 orders); there the parts' joined reading forbids x2 = x3 = s, so it
forces the centre before the last close, the close loses that reading itself and the joined word with the centre is not
prime. The complete-original sibling of the intended word fails at every legal planting: before the close x1..x4 cannot
hold two consecutive names at the word's value, after it not two at the other, so x1..x4 alternate and x4 contradicts the
word. The reader credits depth two on 2 other plantings, joining the part at x2 (output m) to the part at x4 (output b),
whose output was born on m: these pass the full panel, every cause, the sibling and each part's closing omitted (births 2
and 7), and fail four-to-three, because m and b share the knot (x4, m, b) and x4 is an original. Both failures come from
that knot. Computed; refereed, confirmed with fixes ([report](referee-R1/report.md)); the readiness test reads parts
through the reader (A464). [Planting](plant.py) · [Scan](scan_summary.json)

## What was run

- **Starts.** The 16 stored weight-one A454 samples, each cut where its roster first holds 100 or 200 names (the base,
  read as the originals). In each, the stretches of six consecutive selvage names x0..x5 (pairs held once) with x1, x4 at
  odd counts of three or more and x2, x3 at even counts, in a fixed enumeration order, at most six per cut (A473,
  the planted start).
- **Births.** m fresh on (x2, x3); closes at x2 and x3 bringing x1 and x4 beside m; a fresh on (x1, m) and b fresh on
  (m, x4); closes at x1 (part P, output a) and x4 (part Q, output b); the close at m joining them. Each must be in the A454
  menu at its stage.
- **Grading.** Direction 1's frozen reader along the eight births; READY-DEPTH-TWO's reader-free readiness test on birth 8
  with the A454 menu as the gate; when the reader credits depth two, the archived paid checks (full panel and table with
  each cause returning, the complete-original sibling, four-to-three, each part's closing omitted at a shared complete
  original).

## Results (computed)

| | Count |
|---|---:|
| Oriented stretches meeting the counts (32 cuts) | 62 (31 distinct) |
| Tried (at most six orders per cut) | 60 |
| All eight births legal | 50 of the 60 tried orders, on 26 distinct stretches (10 orders, 5 stretches, fail at birth 3, the common-neighbour guard); the 2 untried orders are legal (referee), so 52 of 62 |
| Reader at birth 8: depth two / depth one / nothing | 2 / 14 / 34 |
| Both intended parts (closes at x1 and x4) credited | 4 orders (2 stretches) |
| Intended pair compatible, joined word not prime | 4 of those 4; the joined reading forces the centre before the close in all 4 |
| Sibling of the intended word | fails in all 4; fails at all 52 legal orders, both signs (referee) |
| Readiness test on the intended pair | reached its logical steps on 4 orders (2 stretches); fewer than two live outputs on 15; stopped at the naming rules on 31 |
| Ready closes (reader-free test) | 0 of the 4 tested |
| Paid depth-two joins | 0; no pairing at the last close can be paid at any of the 52 legal orders (referee, by hand and computed) |

The reader's two depth-two credits (sample 10 at 200 names, sample 15 at 100; each in one of the two orders of the same
knots, the other order credited nothing or depth one, by the reader's retention rule) are described above. The first
version cut births 6 and 7 for the parts; the right cuts are births 2 and 7 (the closings whose free names are the
credit's operands), and both return the word (`checks_after_review.json`).

The closes at x2 and x3 are credited at depth one in 83 of 100 (33 of the 50 plantings have both), and the parts at x1 and
x4 in 39 of 100 (both in 4): the planted parts that the join needs are often not depth-one parts the reader can see. The
referee found why: a close at x1 (x4) is credited 0 of 57 times where x0 (x5) has count one, and 39 of 43 times otherwise,
the advisor's lead.

## What this does not show

- The parts are the reader's credited closings, one reading each; a part the reader does not credit is not tested, so
  "not ready" is partly "not read". A reader-free census of parts was not run (the referee of the A454-alone study ran a
  bounded one on the same constructions and found the same).
- The reader's own failure counts for the parts were not kept; the referee's tally above (x0 or x5 of count one) is the
  pattern, not the reader's stated reason.
- One construction, one order of births, at most six stretches per cut (2 stretches were tried in one order only because
  of the cap). Another order, another stretch rule or a search for the shortest legal continuation that makes any paid
  close may differ.
- The author's paid checks were run only where the reader credited depth two; the referee's sibling and four-to-three
  checks cover all 52 legal orders.
- The relay picture holds only with the originals between the partners fixed: in the referee's local model (a centre with
  k knots along a chain closed by one more), the sibling is impossible only when every name between the partners is
  shared by the two copies, and with a partner free four-to-three fails exactly when the third name of the operands'
  shared knot is shared. The archived closings are not A454 moves at all; what parity blocks is the A454 version of their
  shape with originals between the partners.

## Records

`plant.py`'s docstring and `grade` still cut births 6 and 7, and `plant_s10_n200.json` and `plant_s15_n100.json` store
those cuts and a `paid` computed from them; the corrected cuts (births 2 and 7) are in `checks_after_review.json`. The
verdict does not change. The referee's own scripts, results and logs are in this folder ([report](referee-R1/report.md)).

## Lead 2

The coordinator's instruction was to add the three further births only if the last close was ready and paid. It is not,
so lead 2 was not run.
