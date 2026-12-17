# Independent referee report R1: JUNCTION-ORDER-20261217-001

**Verdict: upheld with narrowings. No Block.**

I reproduced every computed claim exactly with code of my own (`referee-R1/*.py`). The law enters only through
`COMBINE-AGAIN-20261215-001/words.py`. My own engine (`rlaw.py`) computes the witness counts, ranks, rings, blocks,
renamings and table automorphisms; it imports nothing from the study's bench.

The glued matrix is built two ways, both with new seeds for the rule-node matrices:

- with the study's `fflib.glued_matrix`;
- with the previous referee's independent construction (`SHARING-LINKS-20261217-001/referee-R1/rlib.py`, modulo a
  prime).

Summary of findings:

- **Claim 1 upheld.** The block rank is (1, 1, 2) in all 7 states, for all 6 cyclic orders, in both constructions (84
  matrices). The rank-two pairing is always the one interleaved in the listing order.
  - Every one of these matrices still has the missing table as its Pfaffian support. The study did not check this after
    substituting the all-ones matrix.
  - It extends to 24 names. In all 103 histories and under every cyclic order, the block rank is one exactly at the
    groupings that are intervals of the order (6,255 groupings).
- **Claim 2 upheld and strengthened.** The renamings hold on all 2^20 words. The witness counts are not equal under any
  bijection of words, renamings included, because their histograms differ. Further, six of the seven 20-name states
  share one missing table up to renaming, and their rings fall on different pairings of it.
- **Claim 3 upheld (all 21 values).** I found the rule behind the numbers: an exact identity, set out below. It gives
  the exact law of the exception. At a block of four, the ring pairing has the strictly highest witness rank when the
  block's doubled link lies on the ring, and the strictly lowest when the doubled link is the chord. This holds at every
  block of four at 20, 24 and 28 names (7, 55 and 630 blocks).
- **Claim 4 upheld as data.** `bench/order24.jsonl` (24 class representatives) agrees with my independent survey of all
  103 histories at every number it records. `order.md` had no 24-name section when the survey finished (file dated
  13:56), so I refereed the file; any wording added later must respect the counts in the section "24 names".
- **Claim 5 upheld** (symbolic check), with a uniform form and its classical source.
- **"The history's ring" is well defined at every block of four, at every size.** A short proof is below, checked
  through 28 names; K4 never occurs. At blocks of five it is not well defined: at 24 names 7 of 48 blocks of five have
  no ring through all five rules, and 3 have two.
- **"The table forgets the order" is right for the ring and overstated for the pairings** (fix 1). In every state, a
  function of the missing table alone (the numbers of names on the two sides) singles out a pairing.
- **Publication hold:** nothing here bears on SAT, factoring or cryptography.

## The rule behind the witness ranks (6, 8, 10, 12)

**Identity.** A rule with eight places allows weight w exactly when w is odd, 0 or 8. As a function of its places this
is a sum of four product terms:

acc(s₁…s₈) = ½·**1**^⊗8 − ½·**χ**^⊗8 + **δ0**^⊗8 + **δ1**^⊗8,

where **1** = (1,1), **χ** = (1,−1), **δ0** = (1,0) and **δ1** = (0,1) are functions of one place. Check: ½ − ½(−1)^w +
[w=0] + [w=8] = [w odd] + [w=0] + [w=8]. `gmodel.py` verifies it on all 256 settings.

Each spent name lies in exactly two rules, and summing it out gives the inner product of the two rules' chosen vectors.
So the witness count of a living word is

Σ over a term e_v for every rule v of Π_v c(e_v)·f_{e_v}(w_v) · Π over links (a,b) of G[e_a, e_b],

where w_v is the word's weight at rule v and G is the Gram matrix of the four vectors, of rank two:

G = [[2,0,1,1],[0,2,1,−1],[1,1,1,0],[1,−1,0,1]].

**What follows.** When every rule has at least three living names, each rule's four f-vectors are independent. The
witness rank across a division into whole rules is then exactly the rank of the four-state matrix
K[e_L, e_R] = Π_links G[e_a,e_b]. This matrix depends only on two things: the rule multigraph with its link
multiplicities, and the division. It does not depend on the numbers of living names, nor on branches hanging off the
block.

Checks (`gmodel.py`, `law28.py`): the K-rank equals the brute-force witness rank at all 21 pairings at 20 names, all 645
groupings at 24 names, and all 1,890 pairings at 28 names. The 28-name cases include states where some rule has fewer
than three living names.

**What the numbers are.** One spent name passes rank two between its rules (G has rank two: one bit). Two parallel spent
names pass rank three (G∘G has rank three: how many of them are one, 0, 1 or 2). For a pairing {a,b}|{c,d} of a block's
rules, the rank depends on the links that cross it (`gpatterns.py`, every multiplicity 0 to 2):

| Links crossing the pairing | Witness rank | Where it occurs in the law |
| --- | --- | --- |
| a doubled link and a single link, disjoint | 6 = 3·2 | neighbour pairings of a ring block |
| three single links forming a path | 6 | a neighbour pairing of a ring-with-chord block |
| four single links forming a ring (the doubled link inside one side) | 6 | the ring pairing when the chord is doubled |
| three links forming a path, one of them doubled | 8 | the third pairing of a ring-with-chord block |
| four links forming a ring, two adjacent ones doubled | 10 | the ring pairing of a ring block |
| four links forming a ring, one doubled | 12 | the ring pairing of a ring-with-chord block, doubled link on the ring |

Links inside a side change these ranks only when the crossing links form a ring with two or more doubled links. For
example, (1,1,2,2) gives 10 or 8 depending on the inside links. In the law this occurs only at the ring pairing of a ring
block, which has no inside links (10).

**Simpler predictors fail.**

- **Spent names cut.** In (1,2),(3,9),(4,10) every pairing cuts four spent names, yet the ranks are 6, 8 and 8.
  Elsewhere a cut of six gives 10 while a cut of five gives 12.
- **Rule pairs crossing.** In (1,2),(3,9),(4,15), 3 and 3 give 6 and 8.
- **Product of (multiplicity+1) over crossing pairs.** In (1,2),(3,9),(4,10), 16 gives the lowest rank.

**The exact law at blocks of four.** By the structure theorem below, every block of four is one of three link patterns,
up to relabelling:

- **(A)** a ring with two adjacent doubled links: ranks 6, 6, 10;
- **(B)** a ring with a chord, the doubled link on the ring: ranks 6, 8, 12;
- **(C)** a ring with a chord, the chord doubled: ranks 6, 8, 8.

In each pattern the ring pairing is the only pairing that crosses all four links of the ring. It is strictly highest in
A and B and strictly lowest in C.

Counts per history representative:

| Names | A | B | C |
| --- | --- | --- | --- |
| 20 | 3 | 3 | 1 |
| 24 | 22 | 22 | 11 |
| 28 | 252 | 252 | 126 |

So witness ranks read the multigraph's crossing links with their multiplicities. They read the ring only through where
the doubled link sits.

Multigraphs the law never makes show this plainly (`algebra.py`):

- a ring with a chord and all links single gives 6, 6, 6: the ring pairing is not singled out;
- K4 with single links gives 6, 6, 6, as the study's prediction 8 expects for three rings;
- K4 with one doubled link gives 6, 12, 12;
- a plain ring of single links gives 4, 6, 4.

**Is witness rank the law-native reading?** It is a reading of the history's record of which rule paid which names. The
law does not read it; the law reads only the missing table, as the study says. The missing table is the support
(count > 0) of the same four-state model. Taking the support forgets the multiplicities, and, as the next section shows,
which rules are linked.

## "The table forgets the order"

**Same table, different rings (upheld, and stronger than stated).** Under renaming (`rename.py`, `sameclass.py`), the
seven 20-name states fall into two missing-table classes:

- **Patterns A and B share one table:** (1,2),(3,4),(9,15); (1,2),(9,10),(3,15); (1,2),(3,9),(4,15); (1,2),(3,9),(10,15);
  and draws 3 and 4.
- **Pattern C has its own:** (1,2),(3,9),(4,10).

In the shared class, the ring pairing lands on two different pairings of the common table. For example, both renamings
from draw 3 to draw 4 send draw 3's ring pairing 02|13 to a neighbour pairing of draw 4 (03|12 or 01|23). So no function
of the missing table gives the history's ring. At 24 names the 55 block-of-four histories fall into 5 table classes, and
3 of them hold more than one ring pairing.

**Mechanism.** In BEYOND-EIGHT's tree a block is a parity table on its incidences, symmetric under every permutation of
them. So the table depends on the block only through each rule's own data: its living names (8 minus its links) and the
parity of its links in the block. Patterns A and B both have link counts 4, 3, 3, 2; pattern C has 4, 4, 2, 2.

**Overstatement (fix 1).** The table does single out pairings.

- At 20 names, in each of the 7 states exactly one pairing is fixed by every renaming that keeps the missing table. It
  is the one whose sides hold a different number of names: 10|10 against 9|11 twice, or 8|12 against 10|10 twice. It is
  the ring pairing in patterns A and C, but not in B.
- At 24 names, in 24 of the 55 block-of-four histories the three pairings have three different side sizes. In the other
  31 one pairing is singled out by its side sizes.
- In no state does the table treat the three pairings alike.

What it forgets is which rules a block's links join; it keeps how many links each rule has.

## The ring is well defined at blocks of four (proof)

**Payments lie in one block.** Rule k is made by paying two living names. Their issuers i and j are earlier rules, and
k adds the links k–i and k–j. The rules before k form a connected multigraph. So the two links lie on one cycle, or are
parallel, and hence lie in one block B_k.

**Each block holds its members' payments.** Let B be any block and v ∈ B any rule other than B's earliest rule, r₁. The
rules before v are connected and contain r₁ and v's targets. So a path joins a target to r₁ without passing through v.
Two blocks meet in at most one rule, and every path between their other rules passes through that rule. Hence B_v = B.

**Consequences.** Every rule of B except r₁ has both its payment links in B. Every link inside B is the payment link of
its later end, and r₁'s payment links go to rules outside B. Therefore:

- B has exactly 2(|B|−1) links;
- its two earliest rules are joined by two links, since r₂'s two targets lie in B and are earlier than r₂, so both are r₁.

**Blocks of four.** For |B| = 4 this leaves at most five distinct linked pairs. So the simple graph is a ring of four,
or a ring of four with one chord. Each has exactly one Hamiltonian cycle (the literature's name). K4 needs six distinct
pairs, so it never occurs. In a ring of four the second doubled link is always next to the first: r₃ must double to r₁
or r₂, since otherwise r₁, r₂ and r₃ would close a cycle of three.

**Checks** (`blockshape.py`, `blockshape.log`). The theorem holds, with no violation, on every history representative of
3, 4 and 5 payments (18, 180 and 2,678 histories). Their blocks of four number 5, 55 and 630, each with exactly one ring.

Larger blocks:

| Block | Names | Representatives | No ring | One ring | Two rings | Three rings |
| --- | --- | --- | --- | --- | --- | --- |
| five rules | 24 | 48 | 7 | 38 | 3 | 0 |
| five rules | 28 | 768 | 112 | 608 | 48 | 0 |
| six rules | 28 | 729 | 204 | 464 | 49 | 12 |

## Claim 5 and the sign

`algebra.py` (sympy) confirms the three block determinants q − r, p + r and q − p. It also confirms that the three
rank-one conditions together force p = q = r = 0.

**A uniform form.** The block across a pairing has rank one exactly when the Pfaffian equals that pairing's own signed
term, that is, when the other two signed terms cancel. With the all-ones matrix, each signed term is −1 raised to the
number of crossings of its matching in the listing order. This is the classical crossing sign of Pfaffian terms
(literature, recalled: Kasteleyn's sign rule; Valiant's matchgates need a cyclic order of places for the same reason).
So the rank-two pairing is the one whose own matching crosses, which is the study's statement.

**Bits.** The "one bit, two bits" reading holds for the matrix's own table of Pfaffian values, not for the missing table.
In (1,2),(3,4),(9,15) the value table has ranks 2, 4 and 2 where the block ranks are 1, 2 and 1 (`pfvalues.py`). The 0/1
missing table has rank two at all three pairings.

## 24 names (claim 4)

The study's survey finished at 14:47 with 24 records and an empty error file. Every number it records agrees with my
survey of all 103 histories (`cmp24.py`, `cmp24.log`):

- rings: 24 of 24 agree;
- witness ranks: 177 of 177;
- missing ranks: 177 of 177 (all two);
- block ranks under its three listing orders: 531 of 531 are one exactly at the intervals of the listing order.

At blocks of five this is the advisor's prediction 3: 5 of 10 groupings are at block rank one. My own glued-matrix run
covers every cyclic order (`glue24.log`, 5,760 groupings at blocks of five), and its Pfaffian support equals the table at
two blocks of five (`glue24pf.log`).

What the 24-name data say, to be respected by the section still to be written:

| Count | Unit | Blocks of four: ring pairing highest | lowest | Blocks of five: no ring | two rings | one ring, ring's intervals all below the rest | one ring, not separated |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Study's file | class representative | 7 | 2 | 4 | 2 | 5 | 4 |
| My survey | history | 44 | 11 | 7 | 3 | 26 | 12 |

At blocks of four the exact law above holds in every case. At blocks of five the history's ring often does not exist or
is not unique. Where it is unique, witness ranks put all its intervals (neighbour pairs) below all other two-against-three
groupings in 26 of 38 histories. In 6 of the other 12 the top witness rank falls on an interval of the ring.

A statement such as "witness counts read the history's ring at blocks of five" would therefore be overturned. Its first
counterexample is (1,2),(3,9),(4,10),(5,15): ring 0–3–1–2–4, interval {1,2} at 12, non-interval {3,4} at 9.

The class counts and the history counts differ because the study's 24 representatives are one per class (multigraph up
to relabelling and living names). Name the unit when quoting either.

## Fixes

1. **Narrowing.** File `order.md`, result 2: "Nothing in the table of what is possible can tell which knots the history
   joined to which." The table tells each rule's number of links and singles out a pairing in every state; what it
   cannot give is the ring.

   Proposed wording: "The table does not give the history's ring: six of the seven states share one missing table up to
   renaming, and their rings fall on two different pairings of it. It keeps only how many links each rule has. That
   singles out one pairing by the number of names on its sides, which is the ring pairing in four of the seven states."
2. **Narrowing.** File `order.md`, result 4: "Witness counts read it, mostly". The exception has an exact law, given by
   the four-state identity above.

   Proposed wording: "At every block of four, the ring pairing is the only pairing crossing all four ring links. Its
   witness rank is strictly highest when the block's doubled link (between its two earliest rules) lies on the ring, and
   strictly lowest when the doubled link is the chord (all blocks of four at 20, 24 and 28 names). Witness ranks read
   the links crossing a pairing with their multiplicities. With no doubled link, which the law never makes, a ring with
   a chord gives equal ranks at all three pairings."
3. **Narrowing (for any extension past four rules).** File `order.md`, result 3 and "The sign as the cost of
   reordering": "the history, not the table, is what gives it." At blocks of four the history supplies exactly one ring,
   proved above, which a reader may adopt as the listing order. The law reads neither that order nor the witness counts.
   At blocks of five the history supplies no ring in 7 of 48 histories and two rings in 3 of 48 (24 names).

   Proposed: add "at blocks of four", and state the larger-block counts.
4. **Not a block (code check).** Result 5, the relabelling control (prediction 7), holds by construction: witness counts
   depend on a word only through its weight at each rule. Say that it checks the code, as the preregistration does.
5. **Not a block (scope of claim 1).** Add one line saying that the all-ones matrix at blocks still gives the missing
   table as Pfaffian support (checked here on 84 matrices at 20 names and 5 at 24 names). Without it, the block ranks
   describe a matrix whose tie to the table is untested.
6. **Not a block (words).**
   - "A junction of four knots" uses junction and knot as if they named different things. The standing words rule asks
     for a definition at first use, for example "junction: the parity site of the block-and-rule tree where the branches
     of four rules meet", or another word.
   - "The allowed table three at all three" should read "rank three".

## What I checked, and how

| Check | Scope | Result | Files |
| --- | --- | --- | --- |
| Witness counts are zero exactly on the missing words of `words.py` | all 2^20 words in all 7 states; 4,000 sampled words in each of 103 states at 24 names | equal | `survey.py`, `survey20.jsonl`, `survey24.jsonl` |
| Witness, missing and allowed ranks at every block grouping | 7 states at 20 names; 55 blocks of four and 48 of five at 24 | all 21 values of `order.md`; missing 2 and allowed 3 everywhere | same, `analyze24*.py` |
| Four-term identity; K-rank = witness rank | 256 settings; 21 + 645 + 1,890 groupings | exact | `gmodel.py`, `gpatterns.py`, `gpatterns.json`, `law28.py`, `law28.log` |
| Glued matrix, all-ones at the block, 6 cyclic orders | 7 states; the study's construction (seed 1) and the independent one (seed 2) | ranks (1,1,2), interleaved pairing, Pfaffian support = table in 84/84 | `glue.py`, `glueA1.jsonl`, `glueB2.jsonl` |
| Same at 24 names, every cyclic order | 103 histories, 6,255 groupings; Pfaffian support on 5 matrices (2^24 subsets each) | rank one exactly at intervals; support equal | `glue24.py`, `glue24.log`, `glue24pf.py`, `glue24pf.log` |
| Renamings, histograms, table automorphisms | the claim-2 pairs; all block-of-four states at 20 and 24 names | see above | `rename.py`, `rename.log`, `sameclass.py`, `sameclass.log` |
| Block structure and rings | 3, 4 and 5 payments | theorem holds; see table | `blockshape.py`, `blockshape.log` |
| Claim 5 algebra; multigraphs the law never makes | symbolic | as stated | `algebra.py`, `algebra.log` |
| Pfaffian value-table ranks | (1,2),(3,4),(9,15) | 2, 4, 2 | `pfvalues.py`, `pfvalues.log` |
| The study's 24-name file | 24 records | all agree | `cmp24.py`, `cmp24.log` |

**Methods.**

- Exact ranks use Bareiss elimination on integers (`rlaw.rank_exact`). I tested it against fraction elimination on 3,000
  random matrices (`t_rank.py`).
- Ranks in the modular construction are taken modulo 2147483629.
- Every run was capped at 8 GB and took under five minutes.
- Nothing touched the study's running survey. `cmp24.py` only reads `bench/order24.jsonl`.

## Intuition links (not evidence)

- **The four term types as four points.** The rule's four terms are four vectors with two entries: (1,1), (1,−1), (1,0)
  and (0,1). They form two orthogonal pairs, which in the literature's projective terms is a harmonic quadruple.
  - Writing a symmetric rule as a sum of product terms, then summing the shared names, turns the system into a pairwise
    four-state model on the rule multigraph. This is the literature's Holant-to-spin conversion (recalled).
  - The rank of that model's table across a division is the rank of a connection matrix (literature, recalled:
    Freedman, Lovász and Schrijver).
  - What it adds here is a bond picture: a spent name is a bond of one bit, and two parallel spent names carry three
    values.
  - Cheapest test: done (the identity at one rule, and the rank equality on 2,556 groupings).
- **Support forgets.** The missing table is the support of this model. The study's "the history keeps it, the table
  forgets it" is then the gap between a weighted relation and its support. The support keeps the link counts; it loses
  which rules are linked and with what multiplicity.
- **The sign.** The all-ones matrix gives every matching the sign −1 raised to its number of crossings, and the pairing at
  rank two is the crossing one. The value table's rank, 2 to the power of the block rank, is the literature's Schmidt
  rank of a fermionic Gaussian form across a division (recalled).

## Prior work

I ran `track.py objects --until 2026-12-17 --exclude JUNCTION-ORDER-20261217-001` with these queries: "cyclic order",
"ring of rules", "Pfaffian sign", "interleaving", "witness count rank", "junction order", "crossing matching sign",
"all-ones skew matrix", "Hamiltonian cycle block", "number of witnesses", "cost of reordering", "holant signature",
"spin model" and "connection matrix rank".

- No earlier record reads an order at a block of four, ranks witness counts, or uses the four-term form of the rule.
- The nearest is SHARING-LINKS-20261217-001, which the study cites: the free-fermion form and the all-ones matrix. Its
  referee's `countread.log` gives witness ranks 6, 6 and ≥10 in one state, which the advisor cites.
- ODD-RECOVERY-20261211-001 ("forgetting the cyclic order") and ROUND-FREE-20261119-001 ("junction order") use these
  words for unrelated objects.
- Holant transforms appear in older records (for example GEOMETRY-LAW-20261029-001), but not for this rule.

## Publication hold

Nothing here is a method for SAT, factoring or cryptography. The results are ranks of small tables of one fixed law, and
a symbolic identity.

## Files (all under `referee-R1/`)

- Engine and its test: `rlaw.py`, `t_rank.py`.
- Surveys: `survey.py`, `survey20.jsonl`, `survey24.jsonl`, `analyze24.py`, `analyze24b.py`, `analyze24c.py`.
- Four-state identity: `gmodel.py`, `gpatterns.py`, `gpatterns.json`, `law28.py`, `law28.log`.
- Glued matrix: `glue.py`, `glueA1.jsonl`, `glueB2.jsonl`, `glue24.py`, `glue24.log`, `glue24pf.py`, `glue24pf.log`,
  `pfvalues.py`, `pfvalues.log`.
- Tables: `rename.py`, `rename.log`, `sameclass.py`, `sameclass.log`.
- Structure and algebra: `blockshape.py`, `blockshape.log`, `algebra.py`, `algebra.log`.
- The study's 24-name file: `cmp24.py`, `cmp24.log`.
