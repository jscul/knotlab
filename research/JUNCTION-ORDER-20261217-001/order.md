# The order a junction carries: the history gives a ring, the table does not

**Question (John, relayed by the coordinator).** Does the law's own data, and not the order in which the code lists the
knots, fix the order a junction of four knots carries, so that rings grow out of junctions and the sign is the cost of
reordering? Test under more than one listing order.

**Background.** In SHARING-LINKS the missing table of a state is the nonzero pattern of one free-fermion matrix
([proof](../SHARING-LINKS-20261217-001/freefermion.md)). Where four rules form one block, the table has a parity junction
with four branches, and its one-bit separations give all three pairings of the four branches, a complete junction
([four groups](../SHARING-LINKS-20261217-001/fourgroups.md)). The advisor noticed that the proof's own matrix for a parity
table (every entry above the diagonal equal to one) turns the junction into a ring under the rank of the matrix's block
across a division: two pairings at rank one, the third at rank two. Which pairing is left out depends on an order of the
places, supplied by the construction.

**Words.** A *junction* here is the parity table of BEYOND-EIGHT's block-and-rule tree where the branches of the rules of
one block meet; a junction of four knots is one where four rules (knots) form a block.

**Predictions.** Frozen before the runs ([preregistration](preregistration.md)): the advisor's five, then four more
written before the listing-order and witness runs.

## Results at 20 names (every state with a block of four rules: five histories and two bench draws)

| History | Block links | History's ring | Witness ranks at the three pairings | Pairing the matrix leaves out, under three listing orders |
| --- | --- | --- | --- | --- |
| (1,2),(3,4),(9,15) | 01 01 02 02 13 23 | 0–1–3–2 (a ring) | 01∣23: 6, 02∣13: 6, **03∣12: 10** | 02∣13, 01∣23, 03∣12 |
| (1,2),(9,10),(3,15) and draw 4 | 01 01 03 12 12 23 | 0–1–2–3 (a ring) | 01∣23: 6, **02∣13: 10**, 03∣12: 6 | 02∣13, 01∣23, 03∣12 |
| (1,2),(3,9),(4,15) and draw 3 | 01 01 02 03 12 23 | 0–1–2–3 (chord 02) | 01∣23: 6, **02∣13: 12**, 03∣12: 8 | 02∣13, 01∣23, 03∣12 |
| (1,2),(3,9),(10,15) | 01 01 02 12 13 23 | 0–1–3–2 (chord 12) | 01∣23: 6, 02∣13: 8, **03∣12: 12** | 02∣13, 01∣23, 03∣12 |
| (1,2),(3,9),(4,10) | 01 01 02 03 12 13 | 0–2–1–3 (chord 01, doubled) | *01∣23: 6*, 02∣13: 8, 03∣12: 8 | 02∣13, 01∣23, 03∣12 |

In bold, the pairing with the strictly highest witness rank; it is the pairing of non-neighbours in the history's ring
in six of the seven states. In italics, the exception. Full records: [`bench/order20.jsonl`](bench/order20.jsonl);
first step: [`bench/ring.log`](bench/ring.log).

1. **The matrix's ring is the listing's, not the law's.** In every state, the three essentially different listing orders
   of the block's places leave out three different pairings, one each (prediction 6 held). Whatever order the code lists
   the knots in, the matrix makes that order a ring. The all-ones matrix at blocks still has the missing table as its
   Pfaffian pattern (the referee checked 84 such matrices at 20 names and 5 at 24).
2. **The table does not give the history's ring.** The missing table has rank two at all three pairings and the allowed
   table rank three at all three (prediction 9 held). A history whose block is a ring and a history whose block is a ring
   with a chord have **the same missing table** under a renaming of names (draws 3 and 4, and the enumerated pair, both
   checked exactly; [`bench/same_table.log`](bench/same_table.log)). The referee found more: six of the seven states share
   one missing table up to renaming, and their rings fall on two different pairings of it, so no function of the table
   gives the ring. *Narrowed after the referee:* the table is not blind. It keeps how many links each rule has, which
   singles out one pairing by the number of names on its sides; that is the ring's pairing in four of the seven states.
3. **The history gives exactly one ring at every junction of four knots (proved by the referee).** Each payment's two
   links lie in one block, so a block of k rules has 2(k − 1) links, and its two earliest rules are joined twice. A block of
   four therefore has at most five of the six possible adjacencies, so its rules are joined in a ring or a ring with one
   chord, never all six ways, and it has exactly one cyclic order along its links. Listing the matrix's places in that order
   makes the matrix's ring the history's ring. The law itself reads neither this order nor the witness counts below.
4. **Witness counts read the links, with an exact rule (the referee's).** The number of settings of the spent names that
   satisfy every rule depends on the history, not only on the table: the ring history and the chord history above have
   different witness counts under every renaming. A rule allows weight w exactly when w is odd, 0 or 8, which is a sum of
   four product terms (½·1⊗8 − ½·χ⊗8 + δ0⊗8 + δ1⊗8), so summing the spent names turns the witness counts into a four-state
   model on the rule multigraph, and the witness rank across a pairing is the rank of that model: a function of the
   multigraph, its link multiplicities and the division (checked on 2,556 groupings at 20, 24 and 28 names). The ring's pairing is
   the only one crossing all four ring links. Its witness rank is strictly highest when the block's doubled link lies on
   the ring and strictly lowest when the doubled link is the chord, in every block of four at 20, 24 and 28 names. The
   advisor's prediction 5 held in full: in the three ring states the neighbours' pairings
   are at 6 and the non-neighbours' at 10; in the four chord states that pattern is absent; draws 3 and 4 get different
   triples. My prediction 8 failed in the chord states: the neighbours never tie there (6 and 8), and in one the
   non-neighbours' pairing is lowest, not highest.
5. **Relabelling control.** Witness ranks recomputed with the names in reverse order are identical (prediction 7). This
   checks the code: witness counts depend on a word only through its weight at each rule.

## One size up: 24 names (four payments)

The 24 representative histories of four payments whose rule multigraph has a block of four or five rules
([`bench/pick24.jsonl`](bench/pick24.jsonl); one per rule multigraph and number of living names per rule, standing for
103 of the 180 histories of four payments), every grouping of each block's branches into two sides of at least two branches
([`bench/order24.jsonl`](bench/order24.jsonl), [`bench/order_m.py`](bench/order_m.py)):

- **The matrix's ring is the listing's, at five too.** Under each of three listing orders, the groupings at block rank one
  are exactly the intervals of the listing order: two of three pairings at a block of four, five of the ten two-against-
  three groupings at a block of five (the advisor's prediction 3), in every block.
- **Blocks of four** (9): each has exactly one ring of its history; no block of four with all six adjacencies (where three
  rings would compete) occurred. The witness ranks put the non-neighbours' pairing strictly highest in 7, and in the 2 whose
  doubled link is the chord it is strictly lowest, as at 20 names.
- **Blocks of five** (15): the history gives one ring in 9, two rings in 2, and **no ring at all in 4** (no cyclic order passes
  through all five rules along their links; in two of them, two rules are joined to every other and the remaining three
  only to those two). Where there is one ring, every interval of
  the ring has a lower witness rank than every non-interval in 5 of the 9; in the other 4 the two ranges meet (3) or
  overlap (1). Where there is no ring, the history supplies no order and the witness ranks show none.

So at every junction of four knots the history gives exactly one ring, and the witness counts read it with an exact rule
set by where the doubled link lies; at junctions of five the history gives one ring, two, or none. The referee's own survey
of all 103 histories agrees with every number above: at blocks of five, 7 of 48 histories have no ring and 3 have two,
and where the ring is unique the witness ranks separate its intervals from the other groupings in 26 of 38.

## The sign as the cost of reordering

On four places the Pfaffian is p − q + r with p = a12·a34, q = a13·a24, r = a14·a23. The matrix's block between two
pairs of places has rank one exactly when q = r (for 12∣34), p = −r (for 13∣24) or p = q (for 14∣23). The all-ones
matrix has p = q = r = 1, so the pairings 12∣34 and 14∣23 cost one bit and the interleaved pairing 13∣24 costs two: it
would need p = −r, and the Pfaffian's own sign gives p = r. The minus sign of the Pfaffian sits on the interleaved
pairing; reordering the places moves it. Read with the history's order, the pairing that costs the extra bit is the one
whose two sides interleave around the history's ring, the pairing of non-neighbours. That is the November intuition,
the sign as the cost of reordering, located at a junction: a ring grows out of a junction once an order is given, and at
a junction of four knots the history, not the table, is what gives it. The referee checked the algebra symbolically: a
pairing has rank one exactly when the Pfaffian's other two signed terms cancel, and with the all-ones matrix every
matching has the sign −1 raised to its number of crossings. **The second bit is the reordering sign itself** (the
advisor's check of the referee's value tables): with every name kept in one listing, the table of Pfaffian values has rank
two at all three pairings; the interleaved pairing reaches rank four only when its names are relisted so that each side
comes together, which multiplies the values by −1 to the product of the two interleaved sides' sizes. The missing table,
which carries no signs, passes one bit at all three.

**And the law cannot read the ring.** The law's legality, prices and next table are functions of the missing table alone
(`COMBINE-AGAIN-20261215-001/words.py`, `menu`, `pay` and `step`). Two histories with the same missing table up to
renaming, such as draws 3 and 4 whose rings fall on different pairings, therefore have the same futures under that
renaming: no later payment can separate the ring from the chord. The ring is real in the history and invisible to growth.

## Scaffolds

- **The order of a block's places** (part of A682's supplied matrix): varied over all three essentially different orders;
  the matrix's ring follows it in every state, so the matrix's ring is about this scaffold unless the order is taken from
  the history.
- **Witness counts as the law's data**: the law never reads them (advisor); they are multiplicities of the relation the
  history built, a reading added here.
- **States**: every history of three payments with a block of four rules, plus two draws; at 24 names one history per rule multigraph and number of living names per rule (24 standing for 103 of 180), with an existence reading only; the merged parity table of four branches without a block of four (found by the SHARING-LINKS referee) is not covered.

## Referee

[Report](referee-R1/report.md) ([brief](referee-R1/brief.md)): **upheld with narrowings, no Block.** With its own code
(the law used only through `words.py`; two constructions of the glued matrix, new seeds) it reproduced claims 1 to 5,
extended them to 28 names, proved that every block of four carries exactly one ring, and found the exact rule behind the
witness ranks. Its narrowings are folded in above: the table singles out a pairing by side sizes but cannot give the ring;
the witness rule replaces "mostly"; "the history gives the order" holds at blocks of four. Prior work: none found in 14
searches.
