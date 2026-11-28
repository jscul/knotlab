# The closing knot's pairs as the selection: when does growth's record pick an odd product?

Epic `CLOCK-SELECT-20261128-001` (the label predates the choice of words; see "Words"), under G18 Comparing growth laws,
at the owner's go-ahead ("Yes, let's do 1") on direction 1 of the whole-choice study (`NATIVE-CARRY-20261128-001#1`).
Design and predictions frozen before the run, after a review (section "Review before the freeze"). The fixtures named
here, single closures checked by hand, had been seen. Results follow in sections of their own; nothing above them
changes except by a dated notice. The canonical K1–K3 test, the growth law and the birth rule (A314) are unchanged.

## The question

At 986 of the 1,177 census-start closures where birth choices attain odd, no set of knots has an odd whole choice (the
whole-choice study, as refereed). There an odd product of commuting checks exists only for a selection of failing pairs:
the birth rule permits failing pairs, and only a choice among birth choices supplies one. This study asks whether a
selection read off growth's own record picks one there.

- **The selection, K:** the eligible pairs that include a distinction completed in the closing round. These are the
  **closing knot's pairs**, since at a round-1 closure the closing knot holds exactly the distinctions completed in the
  closing round, and every other pair commutes.
- **Words.** The draft called K a "clock". The guide uses "clock" for other things ("rounds are not a clock"; lesson
  9.4's recurring pattern), so the word is set aside. The epic's label keeps the draft name.

## Argued by hand (each checked in the run)

1. **The decision-round reading adds nothing.** The closing round's births add no fresh distinctions, or the stage would
   not be closed, so no pair is decided in the closing round. A distinction stays loose only until the next funded
   round, so at a closure of round R ≥ 2 a distinction is completed in round R exactly when it was born in round R − 1.
   - So the eligible pairs decided in the last round in which a distinction was born are exactly K at every later
     closure.
   - At a round-1 closure they are every unheld pair: the commutation-at-birth study's natural rule, which commutes at
     145 of the 1,713 round-1 closures and closes odd at 53.

   This reading is kept only as identity checks.
2. **At round 1, K is the whole closure's choice minus the start knots'.** Every round-1 closure has one birth (A3).
   Its unheld pairs split into K and the start knots' whole choice, the pairs of disjoint start meetings.
   - Counts and signs add, so where the natural rule and the start knots' whole choice both commute, K commutes with
     their summed sign.
   - At the 986 both are then even (or empty), so K can close odd there only where neither commutes.
   - K is the whole choice of a set of knots exactly when no two start meetings are disjoint, as at census start 17
     (the referee's correction of the draft).
3. **K's counts at a round-1 closure.** Let the birth h have parents P, one distinction from each. Write m_u for the
   number of start meetings of a start knot u, and m_uw for those shared with w. K is the pairs (h–p, u–v) of a closing
   distinction with a start meeting that avoids p. Its counts are:
   - at {h, u}: the sum over parents p ≠ u of (m_u − m_up);
   - at {p, u}, for p a parent and u ≠ p: (m_u − m_up), plus (m_p − m_pu) when u is also a parent;
   - zero elsewhere.

   K commutes exactly when all of these are even.
4. **When the newborn meets every start knot** (P is every start knot, n of them):
   - The counts are (n − 2)·m_u at {h, u} and m_u + m_p − 2·m_up at {p, u} (the reviewer's reduction).
   - So K commutes exactly when every m_u has one parity, with n even if that parity is odd.
   - Placing h first, K's sign is the number of start meetings E mod 2 when every m_u is even, and E + n(n − 1)/2 mod 2
     when every m_u is odd.
   - A ring of n start knots closed by one knot meeting all n therefore gives K commuting, closing odd exactly when n is
     odd (the reviewer's construction). For n = 5 that closed pattern, a knot meeting every knot of a ring of five, has
     no whole-choice set at all. If growth makes it with the newborn as that knot, K closes odd at one of the 986.
5. **Fixtures by hand.**
   - **Census start 17:** a ring of three, one loose distinction each, closed by one birth. K is the three-reader game,
     closing odd.
   - **Census start 5088:** a knot meeting four knots that form a chain, with loose distinctions at it and at the
     chain's ends; one birth closes the chain into a ring of five. K has 13 pairs and odd counts at six pairs of knots:
     the newborn with each chain end, the newborn with each inner knot, and each inner knot with the far end.
   - **Rings of three to seven closed by a knot meeting all**, hand-built (not grown): K as item 4 says.

So K follows the birth order, not the finished pattern. The same closed pattern, a knot meeting every knot of a ring
of five, gives K odd when the newborn is that knot, and gives a K that does not commute when the newborn is on the ring
(census start 5088).

## Population and weighting

- **The 1,819 census-start closures** (four rounds, forty knots), one vote per census start. Each is classified from
  the whole-choice referee's recount: odd-attaining with an odd minimal whole-choice set (152), with only nonminimal odd
  ones (39), or with none (986: 912 at round 1, 74 later); or not odd-attaining (642).
- **The extension's 115 and the second sample's 1,168 closures**, one vote per labelled draw, measured.
- **Census start 2408**, a ring of five with one loose distinction at each knot, is reported apart. Item 4 predicts K
  odd if one birth meeting all five closes it. Whether growth does so is not known before the run.

## Prior work in the program

`python3 -B scripts/track.py objects "selection by growth's record completion round decision round failing pairs closing birth" --until 2026-11-28 --exclude CLOCK-SELECT-20261128-001`

- `NATIVE-CARRY-20261128-001` and its referee — the 986, and the split this study starts from.
- `LOCAL-COMMUTE-20261127-001` — A314's decision rounds, the eligibility rule, A3 (one birth closes the whole), and the
  natural rule (145/53).
- `MOST-FAILING-20261127-001` — a selection by a score; here the selection is read off the record, with no score.
- `BIRTH-SIGN-WEIGHT-20261127-001` — a sign at birth, read from the changes each parent leaves invisible; a relative,
  with a sign rule supplied there.
- `READER-SPLIT-20261127-001` and `CELL-SIGN-20261127-001` — the readers and the order count.
- `TWO-COUNTINGS-20261125-001` and `LOCAL-ROUND-20261123-001` — unrelated objects matched on the words "record" and
  "birth" (two countings of allowed states; births made one at a time from a written record of parents).

## Predictions (frozen)

| # | Prediction | Fails when |
| --- | --- | --- |
| G | Gates:<br>(i) the whole-choice referee's split, 152, 39 and 986 of 1,177, read back; 1,819, 115 and 1,168 closures;<br>(ii) item 1: nothing born in the closing round at any closure; K equals the decision-round pairs at every later closure;<br>(iii) item 2: one birth at every round-1 census closure; the unheld pairs are K plus the start knots' whole choice; the natural rule commutes at 145 and closes odd at 53; where it and the start knots' whole choice both commute, K's sign is their sum;<br>(iv) item 3's counts equal a direct count at every round-1 closure with K nonempty;<br>(v) item 4's condition and sign wherever the newborn meets every start knot;<br>(vi) the fixtures of item 5;<br>(vii) every commuting K has the same sign in three orders of its knots. | any gate fails |
| P1 | At every one of the 986 closures where K commutes and closes odd, the closure is of round 1 and the newborn meets every start knot. | K commutes and closes odd at a later closure, or at a round-1 closure where some start knot does not meet the newborn |
| P2 | Measured, not predicted: for K, how many closures have it nonempty, commuting and odd, in each category of the census closures by round, in the two samples, and among closures whose newborn meets every start knot; and census start 2408's outcome. | — |

**Why P1.**
- It is a judgment.
- **Where a start knot does not meet the newborn,** item 3 asks that every parent meet it with the parity of its own
  meeting count. Within the 986 I expect that to fail, or to close even.
- **At later closures,** K's pairs reach back through earlier newborns. I expect their counts to break.
- **A failure would be informative:** it would show K closing odd at closures where the newborn does not meet every
  start knot.
- **Scope.** A result about K is a result about this reading of the rounds (A320) until it is tested under another one.

## Scaffolds

K is a chosen reading of growth's record (A320, entered with the freeze). Within the record of rounds, nothing else
varies it. The decision-round reading equals K at later closures and is the known natural rule at round 1. The start
knots' whole choice was read by the whole-choice study. The challenge to A320 lies outside the rounds: the births'
parents, or the order of births.

## Compute

Timed on a prefix: about four minutes in all, mostly growth of the 33,000 sampled starts, under a 4 GiB cap with one
thread.

## Review before the freeze

The advisor was unavailable (a usage limit; logged). An independent reviewer read the design and code, reasoned by
hand, and checked only the two named census fixtures and hand-built rings. Its findings and what changed:

1. **Blocking.**
   - **Item 4 (the draft's) was false.** K at census start 17 is the whole closure's whole choice. The item is replaced
     by item 2's split.
   - **The two selections were one.** The decision-round reading equals K at every later closure and is the natural
     rule at round 1, so it is now identity checks.
   - **A ring of five closed by a knot meeting all five contradicts the draft's reasoning for P1.** In that case K
     commutes and closes odd, and the closed pattern has no whole-choice set. The construction is now item 4 and a
     fixture. P1 is now the structural claim above.
2. **Should fix.**
   - Part of the old P1 was already settled by additivity (item 2, now a gate).
   - Items 1 and the split are now asserted in the run.
   - The item 3 gate requires the round-1 closures to be checked.
   - The samples' closure counts are now gated.
   - "Clock" and "growth's own record ... the positive answer" are replaced, and "the birth rule supplies" is
     corrected.
   - Census start 5088 is described exactly.
   - A320 is entered with the freeze.
   - P2 is split by round, with K's commuting counts at the 986.
3. **Notes adopted.**
   - Item 1's proof and the reading of A314.
   - Item 3's formula, including doubled meetings.
   - The code's correctness otherwise.
   - The intuition that K follows the birth order, not the finished pattern.

## Results (28 November)

> **Refereed (R1, confirmed with fixes, two Blocks; [report](referee-R1/report.md)).** Corrections in full at the top of
> [the decision](decision.md). The two Blocks:
> - other readings of the record exist, and one using each round's eligible pairs closes odd at 4 of the 986;
> - ordinary growth from a 14-distinction five-knot start makes K odd where no set of knots does, so the pair
>   condition bars only the bare ring.
>
> Also corrected: "what it says" below, the sign statement, and the missing counts (24 census closures with the newborn
> meeting every start knot: K commutes at 10, odd at 4).

The run took 173 seconds under a 4 GiB cap with one thread (unit `clock-select-run`, no cut, peak 123 MiB). Outputs:
[summary](summary.json), [gates](gates.json) and [rows](rows.jsonl.gz). One vote per closure.

| # | Verdict | Count |
| --- | --- | --- |
| G | holds | Every gate holds. The referee's split is read back (152, 39, 986), and the closures number 1,819, 115 and 1,168. Nothing is born in the closing round, and K equals the decision-round pairs at all 106 later closures. Every round-1 closure has one birth, and its unheld pairs are K plus the start knots' whole choice. The natural rule commutes at 145 and closes odd at 53. Additivity holds wherever both parts commute. Item 3's counts and item 4's condition and sign agree. The fixtures are as item 5 says: rings of three to seven closed by a knot meeting all give K odd exactly for odd rings. Every commuting K is order-free. |
| P1 | holds, without a case | K commutes and closes odd at none of the 986 closures, so there is no closure for the structural claim to fail at. |

**P2, measured** (census-start closures, one vote per census start):

| Category | Closures | K commutes | K commutes, odd | Newborn meets every start knot |
| --- | --- | --- | --- | --- |
| Odd minimal whole-choice set, round 1 | 141 | 21 | 6 | 12 (3 of them odd) |
| Odd minimal set, later rounds | 11 | 0 | 0 | 0 |
| Only nonminimal odd sets, round 1 | 38 | 6 | 1 | 1 (odd) |
| Only nonminimal odd sets, later | 1 | 0 | 0 | 0 |
| **No odd whole-choice set, round 1** | **912** | **74** | **0** | 11 |
| **No odd whole-choice set, later** | **74** | **0** | **0** | 0 |
| Not attaining odd | 642 | 59 | 0 | 0 |

- **Where K closes odd.** It closes odd at 7 census closures, all of them closures where some set of knots already closes
  odd. At the 986 it commutes 74 times, always even. It never commutes at a later closure.
- **The samples.** In the extension K never commutes. In the second sample it commutes at 3 of 1,168 closures, none odd.
- **Census start 2408**, a ring of five with one loose distinction at each knot, does not close: it stalls before any
  birth. Read from the engine after the run: neighbouring ring knots meet no common knot, so the join rule cannot make
  the five one group. It forms the five pairs of knots two steps apart, and each knot, with one loose distinction for
  two groups, is short by one. So the configuration that item 4 shows would give K odd at such a closure, one birth
  meeting every knot of an odd ring, is the one the join rule's pair condition keeps growth from making.

**What it says.**
- The closing knot's pairs close odd at none of the 986 odd-attaining census closures with no odd whole-choice set (as
  narrowed by R1; other readings of the record exist).
- At the 986 the closing knot's pairs commute 74 times and always close even, and A320 has no other reading within the
  rounds by this reading. So there, by this reading, the odd product of commuting checks remains a choice among birth
  choices.
- The pair condition prevents one birth from closing the unmodified five-knot ring. At a five-knot start with two
  additional doubled meetings, ordinary growth closes with an odd K and no odd whole-choice set (R1).
