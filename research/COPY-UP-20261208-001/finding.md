# B394's example test passes on 16 native rows at 10 writes: native growth supplies the six-name relation, and the reading passes through two new names

**On 10 native writes (16 rows), the stage grows B394's six-name relation by itself. A four-name reading of B394's class then passes through two newly born names, and its four missing words are owed to a four-name one-pair reading Q alone, as in B394's worked example.** B394's own stop rule is not met: true signed lower deletions and matched fresh controls, on its named lower rosters. And the history differs from the example's (below).

An *implied knot* is a set the stage constrains as a whole with every part free. A row is a native four-name reading of class (0, 2), made at one write (a, b, t): the set (a, b, c, d) misses a = b with c = d.
- **The six-name relation grows.** On the stage before the write, "a = b and c = d force x = y = 1 − a" holds for a knot (x, y, t), for both values of c = d. It still holds with that carrier knot removed (the referee's check), so other grown knots supply it. B394's example supplied it by hand.
- **The four conditions of the example's test hold.** Three legal writes, (c, u, h), (c, h, k) and (d, h, k), take the target (a, b, h, k) from 16 words to 12. Then:
  - deleting the write (a, b, t) restores all four missing words;
  - deleting the carrier (x, y, t), separately, restores all four;
  - reimposing Q = (a, b, x, y)'s 14 words alone removes them, in each cut and with both deleted;
  - deleting the closing restores them.
- **Where.** 15 rows are on four one-law histories at 9/10 and 1 on open 94. One write, (136, 192, 513) on one-law seed 10, makes 6 of them.

All of this is computed, refereed (confirmed with fixes; the referee recomputed all 771 rows with its own code and found no difference). [Instrument](instrument.md) · [Analysis](analysis.json) · [Plant](copyup.py) · [Controls](controls.json) · [Referee](referee-R1/report.md)

**The copy is forced; the result is a property of the lower stage.** The referee's derivation, checked on every row:
- **The planted writes restrict no old name.** If the stage after the write is faithful and (c, d) is in no knot, any old state extends with h = 1 − c and k = c.
- **The target copies the row.** When h = k = s, the second write forces c = 1 − s and the closing forces d = 1 − s. So the target misses (α, α, s, s) exactly when the old stage has no state with a = b = α and c = d = 1 − s.

It follows that:
- every legal copy copies the row's a = b, c = d words, with the sign of c = d reversed;
- every test depends only on the old stage, not on u or on which of c and d is copied through.

So the evidence is counted in rows and writes, not copies. The plants (4,287 on unheld rows, 3,996 legal) are checks of the code.

| Rows | Count | Result |
|---|---:|---|
| (0, 2), tied pair in no knot | 111 | Every row has a legal copy (291 plants refused at the first write). Every legal copy goes 16 to 12, class (0, 2), every part free, and passes the first test, as it must. |
| (0, 2), tied pair in a knot | 278 | The closing is refused every time it is reached (12,974 of 12,974), by the gate's three-knot rule. The archived reader refused all 18 checked. |
| (1, 1) | 382 | 331 rows have a legal copy; every one keeps 16 words, as it must. |
| Pass the example's four conditions | 16 rows at 10 writes | All carried by one knot for both values. |

- **The first test.** Deleting the row's write restores the target's words; reimposing the row's reading alone removes them.
- **Half reimposition.** Reimposing only the row's all-equal pair removes exactly the target's matching (0011 and 1100).
- **The deletion table.** On the final stage of each copy, each knot was removed alone. On average 7 knots restore both of the target's pairs and 31 restore one.

**Part A: one knot carries the premise.** A carrier is a knot (x, y, t) whose x and y are both forced to 1 under a = b = 0 and c = d = v, so it carries "a = b and c = d force t = a" through one knot.

| Carried by one knot | Rows of 389 | Distinct writes |
|---|---:|---:|
| For both values of c = d | 132 | 78 |
| For one value only | 236 | 129 |
| By no single knot | 21 | 16 |

A write can fall in more than one class.

**Why the other rows fail the second test.** 82 failing unheld rows have a one-pair Q; judged by each row's best Q, rows weighted equally:
- 53 fail both "deleting the carrier restores" and "reimposing Q alone removes";
- 18 fail only the first of these;
- 11 fail only the second.

13 rows have no one-pair Q of this shape. The test reads only a Q made by the write and a single knot on t, so those rows are not shown to be negative.

**How this matches B394's example, and how it does not.**
- **It matches in the end state.** The write (a, b, t) and the carrier (x, y, t) make the one-pair reading Q = (a, b, x, y), as (r, s, m) and the mark M = (z, w, m) make Q = (r, s, z, w).
- **The history differs.**
  - Here the old reading (a, b, c, d) changes at the write (a, b, t), a knot holding two of its names: the example's closing-step form. In the example, (r, s, c, y) changes at M, a knot holding none of its names. That lower-step form is still unread (A479).
  - Q is made at the row's own write; it is older than the target, not older than the row.
  - The carrier is the older of Q's two knots, where M is the newer. The six-name relation is in place before the carrier on 2 of the 10 writes; on the other 8 it is completed between the carrier and the write.
- **B394's stricter terms are not met.**
  - The deletions were not read as signed original-input cohorts. On the one-law histories the lower is the single start knot, so the deleted knots are grown births. Only the open 94 row's carrier is a lower knot.
  - The matched fresh controls were not run as B394 defines them. The referee's substitution form (a fresh third in place of the write or the carrier) restores all four words on all 16 rows, but that is automatic: a knot with a fresh name restricts nothing.
  - B394's named lower rosters, and its two independent payers, were not addressed.
- **Draws.** The three writes are planted by hand (A481). Each has a positive chance under law A, but no rate was estimated.

**The advisor's frozen predictions.**

| Prediction | Credence | Outcome |
|---|---:|---|
| A legal copy on all 111 rows | 0.85 | holds |
| Every legal copy goes 16 to 12, class (0, 2), and passes the first test | 0.95 | holds (forced, as derived above) |
| Third write refused on every gate-control row | 0.95 | holds (forced by the rule) |
| (1, 1) control rows keep 16 words | 0.90 | holds (forced) |
| One knot carries the premise for one value on at least 30% of the 389 | 0.60 | holds (236 for one value only; 368 counting both) |
| One knot carries both values on at least one of the 389 | 0.25 | holds (132) |
| The example's test passes on at least one of the 111 | 0.15 | holds (16 rows, 10 writes) |

**Controls run before the freeze.**
- **B394's own example** passes every test through the same reading code. The referee confirmed it with its own encoding: without the supplied relation, the target keeps 16 words.
- **The advisor's one-value stage** reads "one value". It is not faithful after its write, so it is a reader control only.

**Not shown.**
- **The example's history:** a (0, 2) change at a knot holding none of the set's names, with the relation in place before both of Q's knots.
- **B394's own stop rule** (signed original-input deletions, matched fresh controls, its named rosters).
- **Whether the copies would be drawn,** and at what rate.

**Cost.** 32 stages, four at a time, about 3.8 hours of one core in all. One-law 9/10 seed 0, with 148 rows, took 73 minutes alone, against the instrument's estimate of minutes; it ran and is included.
