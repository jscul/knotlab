# Is every missing table the pattern of one free-fermion amplitude?

**Standard statement.** For every state of the eight-name law (and every connected system of BEYOND-EIGHT's family of O and
E rules with a nonempty missing table), is there a skew matrix over the rationals and a missing word \(w_0\) such that a
word \(w\) is missing exactly when the principal Pfaffian on the set where \(w\) and \(w_0\) differ is nonzero? The canonical
knot test is not at issue.

**Nearest known result.** BEYOND-EIGHT's first section describes every missing table by even or odd local tables on the
block-and-rule tree ([reduction](../../../research/BEYOND-EIGHT-20261215-001/reduction/proof.md#which-exterior-words-are-missing)).
Exchange was proved only for the missing words with the fewest ones ([PRICE-THE-SWITCH](../../../research/PRICE-THE-SWITCH-20261215-001/exchange/proof.md)).
Gluing Pfaffian tensors is standard (fermionic Gaussian states, matchgates); Bouchet proved that nonsingular principal
submatrices of a skew matrix form a delta-matroid.

**Proof.** [Free-fermion form](../../../research/SHARING-LINKS-20261217-001/freefermion.md). Twist every local table by the row a fixed missing word and its bits give
it; every twisted table is all even sets minus at most two nonempty ones. Each such family is the Pfaffian pattern of a
rational skew matrix (all-ones above the diagonal for all even sets; one zero entry or one solved entry per excluded set,
checked in all 94 cases up to eight places, and in general by the referee's pivot argument). Glue along each incidence of
the tree: coupling plus one and a Schur complement on the pair; since the two groups are not yet joined, the Pfaffian is
one product, never a sum, so the pattern composes exactly. The final pattern is the table read from \(w_0\). Corollary:
every missing table is an even delta-matroid, so exchange holds for all missing words.

**Validation.** Exact on every word at 12, 16 and all 26 states at 20 names; 66,000 sampled words of the 80-payment
history under two primes ([checks](../../../research/SHARING-LINKS-20261217-001/freefermion.md#computed-checks)). [Independent referee](../../../research/SHARING-LINKS-20261217-001/referee-R1/report.md):
upheld, no Block; its own code matched every word in all 35 kinds of state at 24 names and 7,308 words of the long history,
found no exchange violation without the tree, and found the pattern exact on 3,000 random systems of the family. The one
input not refereed line by line is BEYOND-EIGHT's first section.
