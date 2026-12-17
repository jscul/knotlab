# Four groups: divided six ways or seven?

**Question.** The link reply of 17 December proposed reading extended distance as the price of sharing an answer: in
arithmetic tensor geometry the price of a label shared by points is half the perimeter around them, which counts the
lines that separate them (the literature's Crofton formula). In our law the natural separations are divisions of the
living names across which one bit passes. Do those separations ever look like lines in a plane?

**The test (the advisor's sharpening of "separations that cross").** Lines divide four points of a plane in general
position in exactly six of the seven possible ways (the literature: Radon's theorem; four points in convex position lose
one of the three pairings, a point inside a triangle loses its own single). A branching structure gives at most five, and
one complete junction of four gives all seven. Every single name passes one bit, so the four singles are always present,
and **six of seven means exactly two of the three pairings** ab|cd, ac|bd, ad|bc. (A point inside a triangle loses a
single instead, but among any five points in general position some four are in convex position, the literature's
Erdős–Szekeres theorem, and those four get exactly two pairings; so "never two" excludes line separations on five or more
names. The referee closed this gap. Six of seven on every four names would still certify only a cyclic order, the
literature's points in convex position, not a plane; it is necessary for line separations, not sufficient.)

**Definitions (frozen before the runs, [predictions](bench/predictions_main.md)).** A division is a split of the living
names into two nonempty sides. Its rank is the rank over the rationals of the table of missing words, rows the words on
one side and columns the words on the other. One bit passes when the rank is at most two.

## Result (computed, every state of at most three payments; upheld by the independent referee and extended to four)

| States | Rank-two divisions (beyond single names) | Crossing pairs | Four names with 0 / 1 / 2 / 3 pairings at rank ≤ 2 |
| --- | --- | --- | --- |
| 12 names (one payment) | 1: old six against fresh six | 0 | 270 / 225 / **0** / 0 |
| 16 names: old-old and fresh-fresh (equal tables) | 2, each made by removing one rule | 0 | 695 / 1125 / **0** / 0 |
| 16 names: old-fresh | 3, each made by removing one rule | 0 | 445 / 1375 / **0** / 0 |
| 20 names: the 13 states with no block of four rules, and six of the bench's draws | 3 or 4 | 0 | e.g. 960 / 3885 / **0** / 0 |
| 20 names: the 5 states with a block of four rules, and draws 3 and 4 | 7: the four links and the **three pairings** of the four rules' groups (4, 5, 5 and 6 names) | **3** | e.g. 670 / 3575 / **0** / 600 |

All 26 states at 20 names are in [`bench/div20.jsonl`](bench/div20.jsonl), the 12- and 16-name states in
[`bench/div16.jsonl`](bench/div16.jsonl). At rank at most three no four names have two pairings either (part of that
count reflects the symmetry of names issued by one rule, whose pair rows 01 and 10 are equal). At rank at most four every
four names have all three, as in any table: a division with two names on one side has at most four rows. **No state
gives six of seven at rank two or three.** The referee reproduced every count with code of its own and no symmetry
shortcut, and extended the survey to all 35 kinds of state of four payments (24 names): still never two pairings
([report](referee-R1/report.md)).

So separations that cross do occur, first at 20 names: when four rules form one block (each joined to the others by
spent names so that no single rule's removal disconnects them), the three pairings of their groups all pass one bit.
They cross each other, and no single rule's removal makes them, as the link reply's hand argument required. But they
come as all three pairings at once, the "seven of seven" of a complete junction, never the two of a plane. **Narrowed
after the referee:** crossings occur exactly when the reduced tree has a parity table (or a one-zero table, which
also gives all three pairings; whether the law reaches one with four branches is not known) with four or more branches.
Through 20 names that means four rules in one block; at 24 names the state (1,2),(3,4),(5,6),(7,9) has crossings with no
block of four, because a block of three rules merges with the seed's own parity table (the seed keeps one living name
and has exactly two changing places) into a parity table with four branches.

**Why.** BEYOND-EIGHT's reduction turns every missing table into a tree of local tables joined by one-bit links
([proof](../BEYOND-EIGHT-20261215-001/reduction/proof.md)). Each link of the tree is a one-bit separation. A block of
several rules becomes one parity table, which accepts every row of one parity, so every grouping of its branches also
passes one bit. A rule's own table excludes two rows, and grouping its branches passes three row classes, not two. The
only extra one-bit divisions found, {7, 8} and {13, 14} in the states with three doubled payments, are links that the
reduction creates when it splits a rule with exactly two changing places into a parity table and a table excluding zero
(`reduction/proof.md`, "Unbounded invariant places"); my first predictor, read from the unreduced tree, missed them and
the advisor's did not. With only tree links and complete parity junctions, four names get one pairing when the tree
separates them, three when they hang from four branches of one parity junction, and none at a rule's own table. Two is
impossible. This argument is a sketch: it needs the lemma that no other division has rank two, which the computation
supports through 20 names and which is not proved.

## What it means for extended distance (G1), and the reading it depends on

At one bit per separation, the distance this reading gives between two names, the number of one-bit separations
between them, is a tree's distance in which each block of rules is a complete junction where all its branches are equally
far apart. That is the shape of the hubs of earlier studies, not of a plane. The advisor's reading: a plane would need
either a rule whose blocks do not collapse to one parity table, or a reading of more than the missing table. The price of
sharing stays a candidate for distance, but under this law and this reading it builds trees of junctions, not planes.

**The reading matters (referee).** "One bit passes" is a property of the 0/1 table of missing words. The table of allowed
words carries exactly the same information, yet at rank two it has no divisions beyond single names (except {7, 8} in
one state), and the table of witness counts (how many settings of the spent names satisfy every rule) has rank at least
3 or 4 across the links and at least 6, 6 and 10 across the three pairings of a block. So the conclusion "a tree with
complete parity junctions, not a plane" is about the missing-word reading. All 401 rank-two divisions found are two
rectangles of the table with disjoint rows and columns, which is ARITY-TEST's "permitted split" (below).

## Scaffolds and controls

- **Missing table only** (A679). Divisions are read from the missing words alone. Rank is not invariant under
  complement: the allowed table gives no separations beyond single names, and witness counts separate the pairings of a
  block (rank at least 6) from links (rank at least 3).
- **Rank over the rationals, threshold two.** Distinct rows at most two would give the same lists here (the earlier
  distinct-row survey, [`bench/sep16.log`](bench/sep16.log), found the same divisions at 16 names). The thresholds three
  and four were also run.
- **Names of one rule taken as interchangeable** to reduce divisions to their counts per issuing rule. This is an exact
  symmetry of the law (a rule is symmetric in its places), and each table was checked invariant under every exchange of two
  names of one rule before it was used; at 16 names the unreduced survey of all 32,767 divisions agrees.
- **States.** Every state of at most three payments, one per choice of the issuing rules of the two spent names
  ([`bench/histories.py`](bench/histories.py); no payment was refused), plus the eight free draws of the link reply's bench.
  These are existence and exhaustion claims over a finite list, with no weighting.
- **The plane criterion** (six of seven, A680) is taken from the literature, not derived in the law.

## Prior work this note missed at first

The referee found that `ARITY-TEST-20261211-001` already studied the same object: its "permitted splits" of the missing
table are these one-bit divisions, at most one bit crosses each link of its tree, the tree of permitted splits recovers the
realization, and it notes that a parity on four letters can be obtained as one knot or with any of its three two-and-two
arrangements, which are the three crossing pairings here. What this note adds is the census of every division of every
state through 20 names (24 with the referee), the comparison with the plane's six of seven, and the reading as extended
distance. Also related: `ODD-EXCEPTIONS-20261211-001` (the certificate tree that became BEYOND-EIGHT's local tables),
`CHOICE-FROM-CHOICE-20261212-001` (ranks over the rationals of divisions of missing-word tables), and
`NAE-METRIC-20261118-001`, `FREE-READ-20261118-001`, `DISTANCE-ORDER-20261117-001` (distances read from states that add
across joints and equal steps apart on trees of knots). They were named before anything was recorded or reported, so
under the log's rules this is not a correction.
