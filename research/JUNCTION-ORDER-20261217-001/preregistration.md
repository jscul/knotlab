# Predictions frozen before the first run (2026-12-17T21:43:06Z)

Source: the advisor's answer at the close of SHARING-LINKS-20261217-001
([answer](../SHARING-LINKS-20261217-001/advisor_close_answer.md), section B), adopted unchanged as this epic's
predictions. Nothing below has been run.

1. With the all-ones matrix (every entry above the diagonal equal to one) at every block of the block-and-rule tree, in
   each of the five 20-name states with a block of four rules, the count of division types with pattern rank two and
   block rank two falls from 6 to 2 and the count with pattern rank two and block rank one rises by 4. The pairing left at
   block rank two joins the first and third incidences of the block in the order the code lists them.
2. On four places with the parity pattern, exactly three matrices up to scaling have two pairings at rank one; none has
   three.
3. At a block of five rules (24 names), 5 of the 10 two-against-three groupings are at block rank one.
4. A one-zero junction of four branches is a star matrix: all three pairings at block rank one.
5. Witness ranks: in the two 20-name states whose block of four is a ring of rules, the pairings of neighbours have rank at
   most 6 and the pairing of non-neighbours is higher; in the three with a chord that pattern is absent; draws 3 and 4 get
   different triples.

Scaffold named before the run: the order of a block's places (A682's supplied matrix now includes an order). Stop rule
as in the epic's node.

## Added before the second run (2026-12-17T21:50:37Z): the listing-order test and the law's own data

The coordinator relayed John's aim: find whether the law's own data, not the order in which the code lists knots, fixes the
order a four-knot junction carries, testing under more than one listing order. The first run (bench/ring.log) confirmed
prediction 1 in all five 20-name states. Frozen now, before any run below:

6. Listing order. In each block-of-four state, the three essentially different orders of the block's places (which pair
   of places is interleaved) give three different dropped pairings under block rank with the all-ones matrix, one each.
   So the matrix's ring is set by the listing (a scaffold), never by the law.
7. Law-invariance. Witness ranks (rank over the rationals of the table of witness counts across a pairing) do not change
   under any relabelling of names or reordering of rules (a check of the code, since the counts are defined by the law).
8. The law's own order (advisor's prediction 5 refined). In each block of four rules whose block multigraph has exactly
   one cyclic order through all four rules (one Hamiltonian ring), the pairing of non-neighbours in that ring has the
   strictly highest witness rank and the two pairings of neighbours tie. In blocks with more than one such ring, no single
   pairing is strictly highest, or the highest is the one shared by the rings' non-neighbour pairings.
9. Missing and allowed tables never single out a pairing (rank two and three at all three pairings of every block).
