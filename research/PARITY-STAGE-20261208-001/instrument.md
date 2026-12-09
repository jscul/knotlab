# Is there a faithful stage with a full parity class on four names?

**Question.** A four-name implied knot (a set the stage constrains as a whole with every part free) that misses four pairs is a full parity class: its allowed words are all the odd words, or all the even words. On 24 stored histories no stage forces any parity, so no such class forms there. Can any stage the gate accepts hold one, and can the pair law grow it?

The gate is faithfulness: every unwritten three-name set free, every written knot exactly not-all-equal (`growth.faithful`). The advisor's 22-name construction holds the odd class but fails the gate: three unwritten triples each lose a pair. [Four-name stock](../FOLLOW-FOUR-20261208-001/decision.md)

**Exact search by size.** [Encoding](parity_sat.py) · [Cell](search.py) · [Series](run.sh)
- **Variables.** One per three-name set (written or not). No knot inside S = {0, 1, 2, 3}.
- **Faithfulness.** For every three-name set and every word on it with first letter 0 (the complement follows by the global flip), a witness state satisfying every written knot. For the all-equal word the witness is required only when the set is unwritten.
- **The class.** For every word on S that must be missing, every state with that word violates some written knot (one clause per completion on the other names). For every allowed word on S, a witness.
- **Symmetry.** The names outside S are interchangeable, so a used outside name comes before an unused one. This keeps a solution whenever one exists.
- **The series.** One series per class (odd, even), for n = 5, 6, ... up to 14. Each cell is capped at an hour, and a series stops at its first cell over the cap. "None on at most N names" is exact for the encoding (no certificate is kept); it says nothing beyond N.

**If a stage is found.**
- **Checks.** It is checked by the archived reader and the kinds tool, and against the advisor's three pair rules: no class may break them, and this is a check, not a clause.
- **Orders.** It is searched for an order the pair law can grow one write at a time: each knot after the first holds a pair already held, and every prefix passes the gate ([orders](orders.py)). If it has none, up to 20 further stages at that n are found by blocking each and checked the same way.

**Controls** (run before the freeze).
- **Three-matchings class** (the odd words and all-equal): found at 5 names, faithful, with a grown order.
- **B394's (0, 2) table:** found at 8 names, faithful, with no grown order (its knots do not chain by held pairs).

**Scaffolds.**
- **The size bound** and the cap per cell.
- **S as the first four names** (no loss, by symmetry).
- **Cadence one for orders.**

**Frozen predictions (the advisor's, from its reviews).**

| Prediction | Credence |
|---|---:|
| Three-matchings control found at 5 names | 0.97 |
| No odd stage on 7 names or fewer, no even stage on 6 or fewer | 0.97 |
| This search finds an odd stage / an even stage | 0.05 / 0.06 |
| Either class exists on 12 names or fewer | 0.17 |
| The search decides 9 names for both within the hour / 10 names | 0.55 / 0.25 |
| A found stage breaks none of the three rules | 0.95 |
| A found stage has an order, one write at a time | 0.50 |
| A faithful full class exists at some size | 0.80 |
| A reachable full class within 30 names | 0.25 |

**Compute.** Two series in parallel, each at most ten cells of an hour; in practice a series stops at its first cell over the cap. Registered as a long run.
