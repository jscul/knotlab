# Can a native (0, 2) reading be passed through two newly born names (B394 end to end)?

**Question (B394).** In B394's worked example an older reading is passed through two newly born names, h and k: births (c, u, h) and (c, h, k), then the closing (h, k, y). The target four-name set then misses a = b with h = k, and the change is owed to one older one-pair reading alone. The example supplied its lower relation by hand.

The 16-to-12 study found 389 native four-name readings of B394's class (0, 2), each made at one write (a, b, t). In 111 of them the tied pair (c, d) is in no knot, so the copy's closing is not refused for that reason. Does a native reading pass up end to end? [16 to 12](../SIXTEEN-TWELVE-20261208-001/finding.md) · [B394's example](../../proofs/CHANGING-READINGS-20261206-001P/CHANGING-READINGS-20261206-001P-P001_one_replacement/proof.md)

**Rows.** The 16-to-12 study's exact rerun on its 32 stages (`exactness/`): every set going from none to two pairs at one write. [Plant](copyup.py)
- **Unheld:** class (0, 2) with the tied pair in no knot, 111 rows.
- **Held:** class (0, 2) with the tied pair in a knot, 278 rows (the gate control).
- **One-one:** class (1, 1), 382 rows (the class control).

**Part A (every (0, 2) row, no plant).** On the stage before the write, for each value v of c = d, it lists the knots (x, y, t) on the write's third whose x and y are both forced to 1 under a = b = 0 and c = d = v. Such a knot carries the premise "a = b and c = d force t = a" through one knot. Each row is classed: one knot carries both values, one value only, or none.

**Part B (every row, plant).** On the stage just after the write, with fresh names h and k, for each role (the copy through c, closing on d, or the reverse) and each u held with the copied name:
1. (c, u, h);
2. (c, h, k);
3. (d, h, k).

- **The gate.** Each write is judged by the archived gate, one write at a time. A write is refused when its laws form a bad fan. A write with a fresh name is otherwise accepted. An old write is accepted when the whole stage stays faithful.
- **The target.** (a, b, h, k) is read after writes 2 and 3.
- **The tests, for each legal copy whose target goes to class (0, 2) with every part free:**
  - *The deletion table:* each knot of the final stage removed alone, and which of the target's pairs return.
  - *The first test:* deleting the row's write restores the target's words, and reimposing the row's 12 allowed words alone removes them again. *Half reimposition* (only the row's all-equal pair) is recorded.
  - *The second test (B394's own):* for each carrier (x, y, t) whose Q = (a, b, x, y) is a one-pair implied knot before the plant, four conditions:
    - deleting the write restores all four words;
    - deleting the carrier, separately, restores all four;
    - reimposing Q's 14 words alone, with both deleted, removes them;
    - deleting the closing restores them.
    
    A copy passing all four is B394 end to end.

**Controls.** [Controls](control.py), run before the freeze ([controls.json](controls.json)).
- **Positive.** B394's supplied example through the same reading code. It goes 16 to 12 at the closing, class (0, 2). Deleting M, or (r, s, m), restores all four words; reimposing Q = (r, s, z, w) alone removes them; deleting the closing restores them. All held.
- **One value only.** The advisor's seven-knot stage reads "one value" in Part A. Its write makes the stage unfaithful, so it is a reader control only.
- **Gate.** On held rows the closing must be refused.
- **Class.** One-one rows must keep 16 words on every legal copy. The timing pilot on the one closed 94 row (class (1, 1)) kept 16.
- **Counts.** The job list must reproduce 389 and 111.

**Scaffolds.**
- **The plant's shape** (B394's three writes; every role and u tried).
- **Cadence one.**
- **The 16-to-12 census's two-name rows** (A479).

**Frozen predictions (the advisor's).**

| Prediction | Credence |
|---|---:|
| A legal copy on all 111 rows | 0.85 |
| Every legal copy goes 16 to 12, class (0, 2), and passes the first test | 0.95 |
| Third write refused on every gate-control row | 0.95 |
| (1, 1) control rows keep 16 words | 0.90 |
| One knot carries the premise for one value on at least 30% of the 389 | 0.60 |
| One knot carries both values on at least one of the 389 | 0.25 |
| B394 end to end on at least one of the 111 | 0.15 |

**Compute.** About 2 seconds for the closed 94 stage in the pilot. The 32 stages, four at a time, should take minutes; the deletion tables dominate.
