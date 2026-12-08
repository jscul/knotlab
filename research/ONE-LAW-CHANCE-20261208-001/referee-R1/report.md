# Referee report R1 · ONE-LAW-CHANCE-20261208-001

The referee was an independent Claude Opus subagent working from [the brief](brief.md) with its own code: CaDiCaL and Lingeling through pysat, and z3. It ran `grow_chance.grow` only as a black box (`r1_grow.py`). The harness did not let it write this file, so the thread saved its report here. Its scripts and outputs are in this folder; every run took one core, under 8 GiB, and at most a minute.

## Verdict: confirmed with fixes

The grower, the 48 tapes, `cells.json` and the frozen verdict (no arm pays) all reproduce. The reader-found write at 1/2, seed 5, birth 545 passes the six tests in the referee's own code, but one of its two parts is not a credited depth-one reading. The 135 part is valid at birth 172, though not as the stored reading. The 130 part reads its operand 39 directly on the panel, so that operand has no lower cause; it fails the reader's own rule at birth 205. It gets depth one only by inheriting the depth of the closing at 205, which was credited with a different panel. So it is a reader credit at depth two with one credited part, not a depth-two join. The frozen verdict does not change.

## 1. Grower and tapes: confirmed (`r1_grow.py`, `r1_tapes.py`)

**The grower.**
- `grow_chance.py` differs from the one-history grower only in four places: the chance argument passed in place of 0.9, the ROOT depth, the output path and a chance field. The docstring body still says "9/10", which is stale.
- Black-box reruns match the stored histories exactly, in both accepted knots and paying pairs: 9/10 seed 2 (against the stored history, first 1,400 births), 9/10 seed 17, 1/2 seed 5, and 3/10 seed 0. Seed 20 at 9/10 stalls at birth 3, as stored.

**The tapes.** All 48 were rebuilt from their histories and match: base, accepted knots and kinds.
- Names arrive in order.
- The base is exactly the knots before name 100.
- Each tape stops before name 500.
- Late writes wholly on names 0–99 count as upper births: 14–62 per tape.
- Bases hold 243–333 knots at 9/10, 138–162 at 1/2 and 114–132 at 3/10.

**The seed rule** holds as written. Seeds 28–34 were grown and not used, which should be recorded.

## 2. The credit at birth 545

**Its six tests all pass.**
- The panel is full before the write.
- Exactly 10011000 and its complement are lost after it, and the lost word is prime.
- Each of the causes 55, 61, 114 and 122 returns the word, and so does the omission of the closing at 172 or at 205.
- Four-to-three passes for both words.
- The pair was never held.

Exactly two upper knots and four lower knots matter, and z3 agrees.

**The sides.**

| | The 135 side | The 130 side |
|---|---|---|
| Originals | 21, 49, 86 | 17, 36, 39, 41 |
| Parent closing | 172 | 205 |
| Causes | 114, 122 | 55, 61 |
| How the operands are forced | 28 through 114, and 42 through 122 | 45 through 55 then 61; 39 is read directly |

**Are the parts valid depth-one readings?**
- **The 135 part at birth 172 is valid** (lost, prime, exact table, one cause per operand), but it is not the stored reading.
- **The 130 part at birth 205 is not valid under the reader's own rule.** No subset of the other panel originals forces 39, so its side has no lower cause, and the census would not credit this reading. It has depth one because `_derive` passes the closing's credited depth to every support built through it.

Joins paid through the ladder do not have this weakness, because their parts are stored credited readings.

## 3. Recount: confirmed (`r1_cells.py`)

`cells.json` reproduces exactly. The only depth-two credit is the one at 1/2, seed 5, birth 545. Three 9/10 censuses were cut at 45 minutes, so these arms were not all read over the same names: seed 0 to 1,000 of 1,076 births (472 names), seed 19 to 1,000 of 1,087 (471 names), and seed 27 to 950 of 1,053 (455 names).

## 4. Overclaims and the comparison (`r1_compare.py`)

- **The frozen verdict, "no arm pays, not separated", is correct.** It is underpowered: "about the weighting" needed at least 5 of 16 against 0. At the stopped-lower rates per tape, 2 of 16 would appear with probability 0.45 to 0.83. The zero must not become "one law makes no depth-two joins". Every zero is bounded by the reader's stored readings (A464).
- **The frozen prediction fails.**
- **The comparison with the stopped-lower arms of the spare-bits study.** The arms differ in their lower, their reach, the number of tapes, and whether the lower is stopped.
  - *Per tape it is not shown:* 0 of 16 against 6 of 32 gives one-sided p = 0.055 to 0.074.
  - *At the full-panel rung it is shown:* at 1/2, 0 of 57 one-law rows pass it, against 19 of 73 and 12 of 32 on the stopped lowers. But this is confounded with the lower's density (1.50 against 1.18 knots per name), with later births, and with a lower that is not stopped.
  - *Opportunity is not the cause:* the one-law arm had more writes on three upper-born names (552 on 16 tapes) than either stopped arm.
- **Reading to name 500** is a reading choice and belongs with the reading scaffold (A466, A467).
- **The freeze** is shown by file times and hashes, which verify.

## Fixes needed

1. State the 545 credit with the status of its parts, and do not count it as a join.
2. State the verdict as "no arm pays, not separated", with the design's power, the three cut censuses and the A464 bound.
3. Score the prediction: it fails.
4. Restate the comparison: not shown per tape, and shown at the full-panel rung but confounded.
5. Minor:
   - the stale docstring;
   - "read over the same names";
   - seeds 28–34 grown and unused;
   - name 500 as part of the reading scaffold.

## Not checked

- Joins the reader missed elsewhere.
- Reruns of the censuses, the ladder or the recheck.
- The archived gate beyond its stalls.
- The sibling for the 545 credit.
- Reruns of the spare-bits arms.
- Matched true/fresh comparisons.
