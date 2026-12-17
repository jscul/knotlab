[advisor · models used: claude-fable-5-2 · refused edits: 0 · cost $7.43 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

**Status.** By hand from the files cited; I ran nothing. Items marked (record) I checked in the record. Everything else, and every "never" or "always", is `unverified`.

## A. Ranking

| Rank | Direction | Payoff | Concreteness | First step → stop | Goal |
|---|---|---|---|---|---|
| 1 | **The order a junction carries** (merges your 2 and 4) | 2 | 3 | Rerun `cutrank.py` with the all-ones matrix at blocks, then witness ranks at the three pairings of the five block-of-four states with the cap raised → stop if all three pairings stay at block rank two (my algebra is wrong), or if witness ranks single out no pairing in the ring states | G1, G2, A97 |
| 2 | **Ticket A as a theorem for the family** (your 3) | 2 | 3 | Division census on the referee's 3,000 random systems (`genfam.py`) and on one system with a one-zero site of four branches, then the proof → a rank-two division outside the list, or four names with exactly two pairings | G1, G3 |
| 3 | **A reader's version**: is a table fixed by its words within six changes of one missing word? | 1–2 | 2 | Search `BEYOND-EIGHT/inverse.md` and ARITY-TEST's recovery first, then rebuild the 45 classes from those words → two tables agreeing within six changes | G16 |
| 4 | **Junctions of another law** (your 1) | 1 | 2 | Exhaust the 65,536 tables on four letters for exactly two pairings at two rectangles → none: park | G1, G18 |
| 5 | Referee of BEYOND-EIGHT `proof.md` 14–35 (your 5) | 1 | 3 | A side job beside any of the above | all that rest on it |

On rank 5: I read lines 14–35 step by step and found no gap. That is not a referee.

**Why rank 1.** The cut-rank paragraph of `decision.md` describes the bench's random entries, not the proof's own matrix.

- (record) `bench/fflib.py` 307–310 gives a block random entries; `freefermion.md` 50–52 uses the all-ones matrix.
- Put p = a12·a34, q = a13·a24, r = a14·a23. The Pfaffian is p − q + r. The blocks at 12|34, 13|24, 14|23 have rank one exactly when q = r, p = −r, p = q.
- All three conditions force the Pfaffian to zero. Any two do not.
- The all-ones matrix has p = q = r, so 12|34 and 14|23 are at rank one and 13|24 at two.
- Gluing keeps this: the block between branches i and j is r_i·J_ij·r_jᵀ.
- So under block rank the four groups of a block of four are divided exactly six ways, and the two rank-one pairings cross.
- The pairing left out is set by the order in which the block's places are listed. That order is supplied: three choices, one table.

Intuition, not evidence: a free-fermion form can make the pattern's hub only a ring. The lost pairing is the one whose sides interleave, which is the sign as the cost of reordering, counted as one more bit.

The payoff lies in whether the history picks the order. (record) `referee-R1/countread.log` line 3 gives witness ranks 6, 6 and ≥10. The ≥10 is {1,2}|{0,3}, the non-neighbours of the ring of rules 0–1–3–2 (`countread.py` 33). So in the one logged state the history's ring and a ring order agree.

Payoff is 2, not 3, because every single name is a one-bit separation. Six of seven on every four names is then the literature's points in convex position, a cyclic order, and cannot show a plane.

## B. Predictions to freeze (rank 1)

1. With the all-ones matrix at blocks, in each of the five 20-name block-of-four states the key "2,2" falls from 6 to 2 and "2,1" rises by 4. The pairing left at rank two joins the first and third incidences in `T.inc_of_block` order.
2. On four places with the parity pattern, exactly three matrices up to scaling have two pairings at rank one; none has three.
3. At a block of five (24 names), 5 of the 10 two-against-three groupings are at block rank one.
4. A one-zero junction of four branches is a star matrix: all three pairings at block rank one.
5. Witness ranks: in the two states whose block is a ring, the neighbours' pairings are at most 6 and the non-neighbours' pairing is higher. In the three with a chord that pattern is absent. Draws 3 and 4 get different triples.

What a referee presses first:

- **Which rank.** The table of Pfaffian values at 13|24 has rank two exactly when p = q = r; block rank one needs p = −r. For the all-ones matrix the table of values is the 0/1 pattern, seven of seven. The ring exists only in the block-rank reading.
- **The order is supplied.** It is a new scaffold.
- **Ring against plane.** As above.
- **Known mathematics.** Matchgates need a cyclic order of places. Splits of directed graphs have a ring-ordered kind (Cunningham; recalled, not opened).
- **Witness counts read the history.** The law never reads them.

## C. Checks against the notes

1. `decision.md` 40–41, "the crossings live in the pattern only": fails for the all-ones matrix. It holds for the bench's entries.
2. `decision.md` 41–43 is right on four places with nonzero Pfaffian, with two gaps.
   - For four groups it needs a step: one block between groups vanishes per pairing, leaving an isolated group or a star, and neither has sets odd on exactly two outer groups.
   - It fails at a one-zero junction. Read from 0111, the matrix with only a12, a13, a14 nonzero has all three pairings at rank one. Say "parity junction".
3. `decision.md` 38: "block rank one gives one bit in the pattern" is a theorem for any skew matrix, since the coupling's exponential has two terms of opposite parity. (record) No key in `cutrank.log` ends in ",1" except "2,1".
4. (record) Your 330 and 34 count each division from both sides (`cutrank.py` 29–35): 165 and 17. The 17 are 5×3 pairings plus {7,8} and {13,14}. The log covers 23 of 30 states.
5. `fourgroups.md` 43, "exactly when … a parity table": the one-zero table on four places also has all three pairings as two rectangles. `proof.md` 65 allows such sites at any degree, and your A6 names them. Whether the law reaches one is unverified.
6. `fourgroups.md` 12–15: add that with every single present, six of seven certifies a cyclic order only.
7. `freefermion.md` steps 1–5: no hole found.

## D. Three

Your check is right, and it extends. In a table with exchange, no bit is a function of each of three disjoint groups of names with both values occurring. A path of exchanges between two words changes names in at most two groups per step, so it cannot move all three copies.

My objection stands under one reading only: a relation that three groups hold and no two of them hold. The parity site of old-fresh is that; any two groups are free. `freefermion.md` 127 can state the stronger form.

Nothing here bears on SAT, factoring or cryptography. I added one consultation entry and one standing fact to the hivemind, both `unverified`.
