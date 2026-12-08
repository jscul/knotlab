# Is there a faithful stage with a full parity class on four names? (DRAFT, parked)

**Question.** A four-name implied knot missing four pairs must be a full parity class: every three-name part free and 8 words allowed force the allowed words to be all the odd words or all the even words. Four real parity checks are on record on five or six names, but no four-name full parity class. Can a stage the gate accepts hold one? The gate is faithfulness: every unwritten three-name set free, every written knot exactly not-all-equal (`growth.faithful`). [Age or layer](../AGE-LAYER-20261208-001/decision.md)

**Exact search by size.** [Encoding](parity_sat.py)
- One variable per three-name set (written or not). No knot inside S = {0, 1, 2, 3}.
- For every three-name set and every word on it with first letter 0 (the complement follows by the global flip), a witness state that satisfies every written knot; for the all-equal word the witness is required only when the set is unwritten.
- For every word on S that must be missing, every state with that word on S violates some written knot (one clause per completion on the other names).
- For every allowed word on S, a witness.
- Names in no knot are free names; n counts all names.
- Solved with CaDiCaL for n = 6, 7, 8, ... for the odd class and the even class, until a run passes an hour.

**Controls.** The encoding must find classes known to be faithful: B394's (0, 2) table (found at n = 8 in the timing check, verified by `growth.faithful`), and the three-pair class missing the three matchings (14 native sets on record).

**If a stage is found.** Verify with `growth.faithful` and the kinds tool; then search for an order of its knots grown under the pair law: start from one knot; each next knot holds a pair already held (two names in one earlier knot) and at most one new name... (to be fixed with the advisor); each prefix faithful.

**If none on at most N names.** "None on at most N names" is exact for the encoding; a DRAT certificate if the checker is available. It is not a proof for larger stages.

**Scaffolds.** The size bound N; S fixed as the first four names (no loss by symmetry).

**Parked.** On 2026-12-08 the coordinator put the stock census (FOLLOW-FOUR) and B394 end to end first. The encoding is built and matches the archived reader on B394's table at 8 names (found, `growth.faithful` true). The order search is built but has no control yet. Nothing was run on the parity classes themselves.

**The advisor's review before parking (unverified).**
- **The encoding.** It matches `growth.faithful`.
- **Orders.** An order is grown, one write at a time, when each knot holds a held pair and is not implied by the knots before it.
- **Three necessary pair rules, by hand:** no odd class on 7 names or fewer, and no even class on 6 or fewer. They are to be used as checks, not as clauses.
- **Its credences:** a full class on at most 12 names 0.17; a faithful full class at some size 0.80.
