# Independent referee report R1: SHARING-LINKS-20261217-001 (tickets A and B)

**Verdict: upheld with fixes. No Block.**

Every computed claim reproduces exactly with code of my own (`referee-R1/*.py`). The law is used only through
`COMBINE-AGAIN-20261215-001/words.py`; the bench's `fflib.py`, `divisions.py` and `histories.py` are not imported.
I extended every check one size up, to all 35 classes of four-payment states (24 names).

- **A-i upheld.** It holds exactly at 12 and 16 names over every division, with no symmetry reduction.
- **A-ii upheld within its scope (at most 20 names); narrowed as a general rule.** At 24 names one state has
  crossing rank-two divisions but no block of four rules (fix 1).
- **A-iii upheld at rank ≤ 2 and ≤ 3 in all 45 classes up to 24 names.** No four names ever get exactly two
  pairings. The rank ≤ 4 part holds for every 0/1 table and says nothing about the law (fix 2).
- **Interchangeable-names reduction: exact.** It is an exact symmetry, checked on every table. At 20 names the
  unreduced survey of all seven classes gives the same counts.
- **B-i upheld** in all 26 cases at 20 names (the coordinator's corrected count). Extended: exact over every word in
  all 35 classes at 24 names.
- **B-ii upheld.** My independent construction on the same 80-payment history gets 7,308 words right under two
  primes.
- **B-iii upheld.** A tree-free exchange check finds no violation at 12, 16 and 20 names, nor in 2,110 random
  systems of the wider family.
- **The proof of B is sound,** given the first section of BEYOND-EIGHT. That section is the only input that has no
  hand referee; I tested it by computation (exhaustively through 24 names, and on 3,000 brute-forced systems with O
  and E rules). The one step the study leaves open, the node lemma beyond eight places, has a short general proof
  (fix 5).
- **Definitions (fix 3).** "One bit passes" depends on reading the missing words as the 0/1 table. The complement
  (allowed) table carries the same information, yet at threshold two it gives no division beyond single names.
- **Prior work (fix 7).** `ARITY-TEST-20261211-001` already defined one-bit ("permitted") splits of the missing
  table, built their tree, and noted that parity on four letters has all three two-and-two arrangements. The
  preregistration does not name it.
- **Publication hold:** nothing here bears on SAT, factoring or cryptography.

## Fixes

**1. Narrowing (A-ii as a general rule).** File `fourgroups.md`: the paragraph "So separations that cross do occur…"
and the section "Why".

At 24 names the state (1,2),(3,4),(5,6),(7,9) has blocks of 3, 2 and 2 rules and no block of four. It still has
three crossing rank-two divisions (`merged_p.py`, `merged_p.log`, `runs/sym24_0.jsonl`):

- {8} ∪ rule 1 | rest;
- {8} ∪ rule 4 | rest;
- {8} ∪ rules 2, 3 | rules 1, 4.

The seed keeps one living name (8). Its incidence to the block {seed, rule 1, rule 4} has m = 3, which is odd, so
the seed has exactly two changing places. BEYOND-EIGHT's split of such a rule makes a new parity table, and merging
it with the block's parity table gives a parity site with four branches: {8}, rule 1, rule 4, and rules 2 and 3.
The three divisions are that site's groupings, all of rank two.

The study's own prediction A6 (groupings of the branches of a parity site of the reduced tree) covers this case and
survives at 24 names. The bench's predictor and the multigraph statement do not. "Crossing exactly when four rules
form a block" holds for all 26 cases at 20 names and fails at 24.

Proposed wording: "Separations that cross occur exactly when the reduced tree has a parity site of degree four or
more: through 20 names this means four rules in one block; at 24 names a block of three rules merged with a rule
that has two changing places also gives one."

**2. Narrowing (A-iii at rank ≤ 4, and partly at rank ≤ 3).** File `fourgroups.md`: "at rank at most four every four
names have all three".

Any division whose smaller side has two names has at most four rows, so its rank is at most four. For four names
a, b, c, d, the divisions {a,b}, {a,c} and {a,d} therefore give all three pairings in every table on five or more
names.

At rank ≤ 3: two names issued by one rule have equal rows 01 and 10, by interchangeability. Such a pair is
therefore a division of rank ≤ 3, and part of the threshold-three counts reflects this symmetry rather than the law.

Proposed wording: "At rank at most four every four names have all three pairings, as in any table (a division with
two names on one side has at most four rows)."

**3. Narrowing (the reading; it bears on the G1 conclusion).** File `fourgroups.md`: "What it means for extended
distance" and the scaffold "Missing table only" (`divs_sym.py … allowed`, `countread.py`).

- **The allowed table.** It is the complement of the missing table and carries exactly the same information. At
  threshold two it has no rank-two division beyond single names in any class at 12, 16 or 20 names, apart from {7,8}
  in the state (1,2),(3,4),(5,6), and none in the two 24-name states tested. Every link and every block grouping has
  allowed rank 3. At threshold three it again never gives exactly two pairings.
- **Witness counts** (the number of settings of the spent names that satisfy every rule). Their table has rank at
  least 3 or 4 across the links and at least 6, 6 and 10 across the three block pairings, in the 20-name state
  (1,2),(3,4),(9,15). So under this reading the pairings are no longer equivalent to links.

Rank over the rationals with threshold two therefore measures the 0/1 coding of the missing words, not the
information in the relation.

The list itself is robust under readings defined on the missing words. All 401 rank-two divisions in the 45 classes
are two rectangles with disjoint row and column supports (`rect2.py`), which is ARITY-TEST's "permitted split". Each
has exactly two nonzero row classes and two nonzero column classes.

Proposed addition to the scaffold: "Rank is not invariant under complement: at the same threshold the allowed table
gives no separations beyond single names, and witness counts separate the block pairings (rank ≥ 6) from links
(rank ≥ 3). The conclusion 'a tree with complete parity sites, not a plane' is about the missing-word reading."

**4. Not a block (counts).** The brief's "15 states" and "23 states" should read 18 histories of three payments and
26 cases at 20 names (coordinator's correction). By my own isomorphism reduction (`states.py`), these 18 histories
fall into 7 classes, and the 180 four-payment histories into 35 classes. No payment up to four is refused.

**5. Not a block (improvement).** File `freefermion.md`, step 3 and "for more places … becomes a conjecture". The node
lemma holds at every number of places. Sketch for the authors to check:

*Lemma.* For any p and any set Z of at most two nonempty even subsets of [p], the family Even([p]) \ Z is the set of
S with Pf A[S] ≠ 0 for some rational skew matrix A.

*Sketch.*
- (i) **Pivot.** If A[X] is nonsingular, the principal pivot transform A*X is skew and has nonzero Pfaffian
  exactly on {S Δ X}. It therefore suffices to represent F' = F Δ X for one X ∈ F.
- (ii) **Choice of X.** If Z = {z}, take X = z Δ {i,j} with {i,j} ⊆ z.
  - If Z = {z1, z2}, let D = z1 Δ z2. Take i, j ∈ D when |D| ≥ 4, and i ∈ D, j ∉ D when |D| = 2. Then
    X = z1 Δ {i,j} lies in F.
  - Then F' = Even \ {{i,j}, z'} with z' = D Δ {i,j}, which is nonempty, differs from {i,j}, and does not contain
    both i and j.
- (iii) **The variety.** Let V = {a_ij = 0, Pf A[z'] = 0}. The second equation does not involve a_ij and is
  irreducible: a single entry when |z'| = 2, otherwise the generic Pfaffian (classical). So V is irreducible.
  Solving for one entry shows V is rational, so its rational points are dense.
- (iv) **Witnesses.** For each other even S ≠ ∅, the 0/±1 matrix of a perfect matching of S lies in V and has
  Pf A[S] = ±1. Choose the matching to avoid {i,j} and, when z' ⊊ S, to contain a pair joining z' to S \ z'.
- (v) **Conclusion.** Finitely many nonempty open sets of V meet in a rational point A'; pivot back with A = A'*X.
  The same holds over any large enough field.

*Check.* `node_check.py` builds all 264 types up to 12 places with this construction (`node_check.log`), which
differs from the study's construction.

**6. Not a block (presentation of step 4).** The hypothesis "every nonzero principal Pfaffian of M on G1 or G2 has
even size" holds for every skew matrix. Exactness comes from the incidence structure being a tree: each gluing joins
two groups not yet joined. On a cycle, the last gluing would put u and v in one group, both expansion terms would
have the same parity, and they could cancel.

The study's "claimed reason" (even supports) is the reason each twisted local table can be a Pfaffian support at
all. The single-product formula itself is automatic. Suggest saying so, since this is the exact point where the
tree of BEYOND-EIGHT is used.

**7. Not a block (prior work omitted from `preregistration.md`).**
- **`ARITY-TEST-20261211-001` (`decision.md`, `recovery/proof.md`): the same object.**
  - A "permitted split" of the missing table is at most two rectangles with disjoint supports. ARITY-TEST proves
    "at most one bit can be sent across" each link.
  - The tree of permitted splits recovers the realization.
  - "A parity on four letters can be obtained as one knot or with any of its three two-and-two arrangements": the
    three crossing pairings of ticket A at a parity site.
- **`ODD-EXCEPTIONS-20261211-001`:** the certificate tree (bits on links joining rules to blocks), the precursor of
  BEYOND-EIGHT's local tables.
- **`CHOICE-FROM-CHOICE-20261212-001`, object 3:** ranks over the rationals of divisions of missing-word indicators.
- **The October matchgate line** (`TWIST-COUNT-20261030-001`, `SEYMOUR-COUNT-20261030-001`,
  `KNOT-COUPLING-20261031-001`, `NEXT-DIRECTION-SCAN-20261031-001`; also `HANDLE-COUNT`, `PLAIN-COUNT`,
  `SOFT-CROSS`). It uses the same algebraic class, "branch tensors are even … pages are matchgates", for counting on
  not-all-equal knots: a different object, the same gluing mechanism.
- **`NAE-METRIC-20261118-001`, `FREE-READ-20261118-001`, `DISTANCE-ORDER-20261117-001`:** distances read from states
  that add across joints and blocks and equal steps apart on trees of knots. These bear on the G1 reading.

**8. Not a block (scope of "every connected system of the family").**
- The claim rests on BEYOND-EIGHT's first section. I read it and found no gap, but did not referee it line by line.
- `genfam.py` computes H by brute force on 3,000 random connected systems (2 to 5 rules, arities 4 to 12, O and E
  rules, 2,106 systems with an E rule, node tables up to 12 places), without using BEYOND-EIGHT. In all 3,000, the
  local tables equal H and the glued Pfaffian support equals H.

**9. Not a block (the plane criterion).** File `fourgroups.md`, "The test".
- "Six of seven" is right for line separations of four points in general position (Radon).
- The reading "singles always pass, so six of seven means exactly two pairings" is one-sided: a point inside a
  triangle loses a single instead. The gap closes by the Erdős–Szekeres theorem (literature): any five points in
  general position contain four in convex position, which have exactly two pairings. A line-separation pattern on
  five or more names therefore must show some four names with exactly two pairings, and "never two" excludes it.
- Two further points worth one line each:
  - Seven of seven is what planes in a space of three dimensions give for four points. The reading "a tree with
    complete parity sites" comes from counting separations as distance, under which every pair at a parity site is
    equally far apart.
  - All three pairings at once violate the weak compatibility of Bandelt and Dress (literature). The one-bit split
    system is therefore not a split decomposition of a metric.

## What I checked, and how

All runs were capped with `systemd-run --user --scope -p MemoryMax=8G`. No run took over 10 minutes except the
exhaustive 20-name division surveys (5 to 9 minutes each, run in parallel).

### States

`states.py` enumerates every sequence of issuing-rule choices and reduces it to isomorphism classes of the rule
multigraph. All rules are O rules of eight places, so the multigraph fixes the table up to renaming.

| Payments | Histories | Classes | Refused |
| --- | --- | --- | --- |
| 1 | 1 | 1 | 0 |
| 2 | 3 | 2 | 0 |
| 3 | 18 | 7 | 0 |
| 4 | 180 | 35 | 0 |

### Ticket A

**Unreduced survey (`divs.py`).** It covers every one of the 2^(n−1) − 1 divisions.
- Exact rank over Q, capped at 5. A random 24×24 submatrix of rank ≥ 5 mod 32749 certifies rank ≥ 5.
- Every other division gets its full table, deduplicated, with exact fraction-free elimination in integers.

The following agree exactly with `bench/div16.jsonl` and `bench/div20.jsonl` (`divs.log`, `runs/div20_*.json`):
- the rank histograms (e.g. at 20 names, (1,2),(3,4),(9,15): rank 2/3/4/≥5 = 27/51/334/523,875);
- the rank-two lists;
- the crossing counts (3 in each block-of-four class, 0 otherwise);
- the pairing histograms at thresholds 2, 3 and 4.

Coverage: the 12-name state, both 16-name classes and all seven 20-name classes.

*Bug note:* the second pair of numbers printed beside each rank-two division in those two logs is mislabelled (it
was the row count twice). This is fixed in `divs.py`. The correct row and column classes, (2, 2), come from
`runs/sym*.jsonl`.

**Reduced survey (`divs_sym.py`).** It reduces divisions to counts per issuing rule, after checking exactly that
each table is invariant under every exchange of two names of one rule. On (1,2),(3,4),(9,15) it reproduces the
unreduced counts.

At 24 names, across all 35 classes (`runs/sym24_*.jsonl`):
- 24 classes have a block of at least four rules, and all 24 have crossings (3, or 30 with a block of five, which
  is 10 groupings and their crossings).
- One further class, fix 1, has crossings without such a block.
- Every rank-two division is predicted, apart from that class's two merged-site groupings.
- No four names have exactly two pairings at rank ≤ 2 or ≤ 3.

**Definitions.** `rect2.py` checks that all 401 rank-two divisions are two disjoint rectangles. `divs_sym.py …
allowed` gives the complement reading, and `countread.py` the witness counts (rank mod two primes, a lower bound on
the rank over Q).

### Ticket B

**Construction (`rlib.py`).**
- Blocks: my own, from the closure of "two links meeting at a rule lie on a common cycle".
- Node matrices: twist and pivot (fix 5), over GF(2147483629).
- Gluing: one coupled matrix with +1 at each incidence, and a one-shot Schur complement onto the living names.
- Independent sampled check with no Schur complement at all: Pf of the coupled matrix on (twisted set ∪ every
  internal place).

| Check | Scope | Result |
| --- | --- | --- |
| Local tables of BEYOND-EIGHT vs `words.py`, every word | 12, 16 (2 classes), 20 (7), 24 (35 classes, 2^24 words each) | equal in all 45 (`ff_12_20.log`, `ff_24.log`) |
| Glued Pfaffian support vs `words.py`, every word | same 45 classes | equal in all 45 |
| Uncontracted Pfaffian, sampled | 300 words per class | all agree |
| Controls: base word not missing; no zeros imposed; one entry perturbed | (1,2),(3,9),(4,10) | each fails, as it should (`ffcontrols.log`) |
| Free draws of 5, 8, 12, 20 payments (28 to 88 names, a block of 20 rules) | 4,320 words, 3,136 missing | all correct (`ffbig.log`) |
| FOUR-RECEIVERS 80-payment history (328 names, 81 rules, largest block 18) | 504 + 6,300 words under GF(2147483629), 504 under GF(2147483587); 565 missing | all correct; 522 also by the uncontracted route (`ff80_*.log`) |
| Tree-free exchange on the law's tables | 12 names: all 3,686,400 pairs; 16 and 20: one word per orbit × every word (up to 72 million pairs per class) | 0 violations (`exch_law.log`) |
| Random systems of the family, brute force | 3,000 systems | tables 3,000/3,000, Pfaffian 3,000/3,000, exchange 2,110/2,110 (`genfam.log`) |

A free draw of 30 payments exceeded the 8 GB cap inside the law's own diagram. It was not run.

**Where the argument could fail, and what I found.**
- **BEYOND-EIGHT's first section** is the only nonelementary input. It survived every test above.
- **Node lemma beyond eight places:** settled by fix 5. A rule of the law has at most eight places, so the law needs
  only the checked small cases (the study's 94; my enumeration has 74 types up to eight places and 264 up to
  twelve).
- **Twisting:** both copies of each y must be twisted by the same base filling. My construction uses its own
  conventions and agrees.
- **Schur complement:** confirmed by the uncontracted route.
- **Two zero sets that nest, few places (p = 2, 3), a zero mask (one zero set):** all among the 264 node types.
- **E rules:** about 2,100 of the random systems.
- **Cycles:** cancellation is possible on a cycle and is excluded only by the tree (fix 6).
- **Small finite fields:** the lemma can fail, so "any field large enough" is right.

## Literature (recalled unless marked)

- Bouchet (1988, *Representability of Δ-matroids*): the nonsingular principal subsets of a skew matrix form a
  delta-matroid.
- Wenzel (1993, *Pfaffian forms and Δ-matroids*).
- Valiant's matchgates (2002, 2008), with closure under contraction (Cai and Choudhary 2009) and the parity
  condition of matchgate signatures (Cai and Gorenstein 2014).
- Fermionic Gaussian states (Bravyi 2005).

On a tree, the parity condition makes the support of a contraction the join of the supports. I know of no statement
that these missing tables, or complements of projections of odd-or-constant systems, are Pfaffian supports. The
ingredients are standard, and the new step is BEYOND-EIGHT's normal form.

Kazda, Kolmogorov and Rolínek ([arXiv:1602.03124](https://arxiv.org/abs/1602.03124), ACM TALG 2019; confirmed by a
web search) show that even delta-matroids of arity 6 exist that are not "matching realizable" (Dvořák and Kupec's
class). So B (representable) is strictly stronger than B-iii (even delta-matroid), as the study implies.

## Publication hold

Nothing here amounts to an efficient general method for SAT, factoring or cryptography:
- The systems are a narrow family: each name lies in at most two parity-type rules, which are edge problems that
  were already polynomial.
- Membership in a missing table was already decided in linear time by the tree.
- The Pfaffian form adds an algebraic certificate, not a new algorithmic reach.

## Files (all under `referee-R1/`)

- **Code:**
  - `rlib.py`: law access, bitmaps, blocks, local tables, node matrices, gluing, Pfaffians;
  - `states.py`;
  - `node_check.py`;
  - `ffcheck.py`, `ffcontrols.py`, `ffbig.py`, `genfam.py`, `exch_law.py`;
  - `divs.py`, `divs_sym.py`, `merged_p.py`, `rect2.py`, `countread.py`.
- **Logs:** `*.log` and `runs/`.
- **Note:** `rect2.log` ends in a print error after its last "done" line (401/401); the script is fixed.
