# Predictions frozen before the main runs (2026-12-17, about 19:50 UTC)

Frozen after the advisor's ranking (ticket 20261217T192215Z-rank-sharing-directions) and before any run below.
Already run before this freeze and disclosed: the 12-name and three 16-name division surveys by distinct rows
(sep16.log; predictions_16.md written before them; no crossing; every one-bit division made by one knot).

## Definitions frozen

- A division is a split (D, rest) of the living names, both sides nonempty. Its rank is the rank over the rationals of
  the 0/1 table of missing words with rows the D-part and columns the rest-part. A division passes one bit when its
  rank is at most two. (Distinct rows at most two implies rank at most two; the converse can fail.)
- Two divisions cross when all four intersections of their sides are nonempty.
- For four names a, b, c, d: the pairings ab|cd, ac|bd, ad|bc that are induced by some rank-two division. The plane
  criterion taken from the literature: lines divide four points in general position in exactly six of the seven
  nontrivial ways; singles are always induced (each single name is a rank-two division), so six of seven means
  exactly two pairings.
- States: every history of at most three payments from the seed, one representative per choice of the issuing rules
  of the two spent names (all names issued by one rule are interchangeable), plus the bench's eight free draws.

## Direction A (four groups: six ways or seven)

A1. 16 names: rank-two divisions are exactly the 16 single names and the tree links (2, 3, 2 in old-old, old-fresh,
    fresh-fresh); no crossing (advisor B1; agrees with the distinct-row survey already run).
A2. 20 names, draws 3 and 4: the four rules lie in one block, a parity site on four groups of 4, 5, 5, 6 names;
    rank-two divisions are the 20 names, 4 links and the three pairings of the groups; the pairings cross and no
    single rule's removal makes them. Draws without a block of four rules: no crossing (advisor B2).
A3. Every four names in every state: 0, 1 or 3 pairings of rank two, never 2 (advisor B3). Same at rank <= 3 and
    rank <= 4 with less confidence.
A4. Draws 3 and 4 have equal tables under a renaming (advisor B4).
A5. Triple double (1,2),(3,4),(5,6): 411,120 missing words, a T site on four groups; its pairings have rank three
    (advisor B5).
A6 (mine). Every rank-two division is a single name, a tree link of the reduced tree, or a grouping of the branches
    of a parity or one-zero site; none other in any state surveyed.

## Direction B (free-fermion form)

B1. The local tables of BEYOND-EIGHT (rule: even rows except zero and the exception mask; block: parity |B|-1)
    reproduce the missing table of words.py exactly in every state surveyed (12, 16, 20 names).
B2. Every local table, twisted by one of its rows, is exactly the support of the principal Pfaffians of an integer
    skew matrix (one zero entry or one solved entry per excluded row).
B3. Gluing those matrices along the tree (one Schur complement per incidence) gives one skew matrix per state whose
    principal Pfaffians, twisted by the base word, vanish exactly off the missing table: exact over all even sets, in
    every state surveyed. Failure of B3 in any state stops the theorem as stated.
