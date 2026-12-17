# Preregistration and its limits

**What was registered, and when.** This epic began from a chat reply, not a design. The predictions were written in
the thread's scratch folder before each run and copied here unchanged afterwards:
[`bench/predictions_16.md`](bench/predictions_16.md) (written 19:24 UTC, before the distinct-row survey of the 16-name
states) and [`bench/predictions_main.md`](bench/predictions_main.md) (written 19:40 UTC, after the advisor's ranking and
before every other run: the free-fermion checks, the rank survey at 12, 16 and 20 names, and the long history). The
tickets were activated after the runs. So this is exploratory evidence with predictions written first, not a
prospective preregistration in the record. The source of the question is the [link reply](link_reply.md) John
forwarded, and the ranking is the [advisor's](advisor_ranking_answer.md) ([question](advisor_ranking_question.md)).

**Definitions, predictions and stop rules.** As in `bench/predictions_main.md`: rank over the rationals of the table of
missing words across a division, threshold two; pairings of four names; plane criterion six of seven (exactly two
pairings); states of at most three payments, one per choice of issuing rules, and the bench's eight draws. Stop A at a
rank-two division outside names, tree links and parity groupings, or at four names with exactly two pairings. Stop B at
a state whose glued matrix misses its table.

**Supplied by the investigator.** The base missing word and the random entries of each local matrix (any choice works;
the code uses seed 20261217); the order of gluing (immaterial); the primes of the long-history check; the sample of words
of the long history (a random descent of the decision diagram, each branch with probability one half). None of these
enters the law.

## Prior work in the program

`python3 -B scripts/track.py objects "one-bit separations of the missing table divisions rank" --until 2026-12-17 --exclude SHARING-LINKS-20261217-001`

- `SAME-LAW-ODDS-20261215-001`: "anonymous separation" of laws by their readings, a different object (whether two laws
  can be told apart), not divisions of one table.
- `READ-THE-NEXT-SIX-20261212-001`: the maximum-rank divisions of paired conditional tables recover supplied trial pairs.
  The same kind of measurement (rank of a table across a division), at the other end: it asks which divisions have the
  most rank, this study which have the least. Its tables are conditional tables of pending trials, not whole missing
  tables.
- `LEIBNIZ-BOARDS-20261110-001`: one-bit laws under an identity rule; unrelated object.

`python3 -B scripts/track.py objects "Pfaffian skew matrix support missing words even delta-matroid" --until 2026-12-17 --exclude SHARING-LINKS-20261217-001`

- `TREE-STEPS-20261118-001`: the cumulant distance on knot trees, with matroid circuits; a distance read from states on
  trees of knots, which this study's Ticket A meets from another side (one-bit separations give a tree with complete
  junctions). No Pfaffian form.
- `READ-THE-NEXT-SIX-20261212-001`: one count recognizes a renewing six; exchange matrices of missing words, not their
  algebraic form.
- `WHOLE-CHOICES-20261216-001`: the least-weight missing words determine whole threshold-seed relations; the least-weight
  words are the ones for which exchange was known before.

`python3 -B scripts/track.py objects "crossing splits four names pairings plane" --until 2026-12-17 --exclude SHARING-LINKS-20261217-001`

- `CELL-SIGN-20261127-001`, `ENCODED-READERS-20261127-001`, `GUARD-CHOICE-SEPARATION-20261115-001`: "splits" there are
  strict splits of grown closures and safe splits of a crossing middle; different objects under the same word.

`python3 -B scripts/track.py objects "exchange property missing words delta-matroid" --until 2026-12-17 --exclude SHARING-LINKS-20261217-001`

- `TREE-STEPS-20261118-001` and `CUMULANT-DIST-20261118-001`: matroid circuits in the cumulant distance; no exchange
  claim for missing tables.
- `READ-THE-NEXT-SIX-20261212-001`: the exchange comparison recovers every legal pair at one threshold; it uses exchange
  between missing words without proving it for all of them.

Also read, not in the first three rows: `PRICE-THE-SWITCH-20261215-001` (exchange for the missing words with the fewest
ones: a matroid), `NATIVE-HARDNESS-20261024-001` (delta-matroid census of the 34 three-place knots; all-equal is not a
delta-matroid), `BEYOND-EIGHT-20261215-001` (the block-and-rule tree this study builds on; no independent referee yet).

**Known mathematics used.** Pfaffians and their Schur complement; Bouchet's theorem that the nonsingular principal
submatrices of a skew matrix form a delta-matroid; fermionic Gaussian states and Valiant's matchgates as the literature's
names for Pfaffian amplitudes; Radon's theorem for the six of seven; split decomposition (Bandelt and Dress) for the
reading of crossing splits.

## Added after the referee (2026-12-17)

The referee's own searches found earlier studies this section did not name. They are added here, below the section as it
was first written:

- `ARITY-TEST-20261211-001`: **the same object as Ticket A.** Its "permitted splits" of the missing table (at most two
  rectangles with disjoint supports) are the one-bit divisions; at most one bit crosses each link of its tree; the tree
  of permitted splits recovers the realization; a parity on four letters can be one knot or any of its three two-and-two
  arrangements.
- `ODD-EXCEPTIONS-20261211-001`: the certificate tree with bits on links joining rules to blocks, the precursor of
  BEYOND-EIGHT's local tables used by Ticket B.
- `CHOICE-FROM-CHOICE-20261212-001` (its third object): ranks over the rationals of divisions of missing-word tables.
- The October matchgate line (`TWIST-COUNT-20261030-001`, `SEYMOUR-COUNT-20261030-001`, `KNOT-COUPLING-20261031-001`,
  `NEXT-DIRECTION-SCAN-20261031-001`): the same Pfaffian gluing for counting on not-all-equal knots.
- `NAE-METRIC-20261118-001`, `FREE-READ-20261118-001`, `DISTANCE-ORDER-20261117-001`: distances read from states that add
  across joints and equal steps apart on trees of knots.
