# The price of sharing builds junctions, and every table is a free-fermion pattern

**Two results.** (B) Every missing table of the law is the nonzero pattern of the principal Pfaffians of one skew
matrix, read from one missing word: the pattern of one free-fermion amplitude. So every table is an even delta-matroid,
and exchange holds for all missing words of every state ([proof and checks](freefermion.md)). (A) The separations of a
state across which one bit passes do cross, first at 20 names when four rules form one block, but they never divide four
groups of names in the six ways lines divide four points of a plane: always five or fewer, or all seven at a complete
junction ([survey](fourgroups.md)). Read as a price of sharing, one-bit separations of the missing table build a tree of
junctions, not a plane. Both results were upheld by an independent referee, who extended them to 24 names.

[Link reply](link_reply.md) · [Advisor's ranking](advisor_ranking_answer.md) · [Preregistration and its limits](preregistration.md) ·
[Free-fermion form](freefermion.md) · [Four groups](fourgroups.md) · [Referee](referee-R1/report.md)

## How the study came about

John asked whether OpenAI's "arithmetic tensor geometry" links to the program. A sister session answered with three
links (extended distance as the price of sharing; Bose and Fermi statistics as hub and knot; tensors modulo primes) and a
four-row table. The sister session kept row 1 (combining two answers made separately). This epic took rows 2 to 4: the
advisor ranked them, tied a sharpened row 2 ("four groups: six ways or seven") with row 3 as a theorem ("free-fermion
form"), and parked row 4 ("forbidden modulo p": the law never reads witness counts). Both tied rows were run.

## What each ticket established

- **SHARING-LINKS-20261217-001A** (computed, exhaustive over the listed states; upheld and narrowed by the referee). In
  every state of at most three payments (one per choice of issuing rules) and the bench's eight draws, the divisions of
  rank two over the rationals are the single names, the links of BEYOND-EIGHT's reduced tree, and the three pairings at a
  parity table with four branches (through 20 names, a block of four rules; at 24 names also a block of three merged with
  a rule's own parity table). Four names get 0, 1 or 3 pairings, never 2, at rank at most two and at most three, through
  24 names in the referee's extension. The lemma that would make this hold in every state is not proved. It is a property
  of the missing-word reading (A679): the allowed table and the witness counts read differently. ARITY-TEST-20261211-001
  had the same one-bit splits and the three arrangements of a parity on four letters; the census and the plane comparison
  are new here.
- **SHARING-LINKS-20261217-001B** (proved; upheld by the referee). One matrix per local table of the block-and-rule
  tree, glued along the incidences, has the table as its Pfaffian pattern, for every state and every connected system of
  BEYOND-EIGHT's family. The proof rests on BEYOND-EIGHT's local tables (first section, tested but not refereed line by
  line), a local lemma (94 cases checked; the referee's general argument), and a gluing step in which the tree leaves at
  most one term. Checked exactly on every word up to 20 names (24 by the referee) and on 66,000 sampled words of the
  80-payment history over two primes.

## A link between the two, and where it stops (intuition test, not frozen)

For a free-fermion amplitude the number of bits it shares across a division is the rank of the matrix's block between
the two sides (the literature's Schmidt rank of a fermionic Gaussian state is two to that power). If that block has rank
one, one bit passes in the pattern too, for any skew matrix (the coupling has two terms of opposite parity). The converse
fails with the bench's random entries: of the 165 divisions with block rank one or pattern rank two found (each counted
once), 17 pass one bit in the pattern while the block has rank two: the three pairings of each of the five blocks of
four rules, and the two links {7, 8} and {13, 14} that the reduction creates ([`bench/cutrank.py`](bench/cutrank.py),
[log](bench/cutrank.log); 23 of 30 states, the last seven bench draws not run when the check reached its time limit).
On four places, a skew matrix with nonzero Pfaffian cannot have all three of its splits at rank one (with
p = a12·a34, q = a13·a24, r = a14·a23, the three conditions are q = r, p = −r, p = q, and together they force the
Pfaffian p − q + r to zero), but any two can hold. **The advisor's reading:** the proof's own matrix for a parity table
(every entry above the diagonal equal to one) has p = q = r, so two of the three pairings are at rank one and one at rank
two: under block rank, a parity junction of four is divided exactly six ways, as a ring is, and the pairing it leaves out
is set by the order in which its places are listed, an order the construction supplies. So the matrix's entries are a
scaffold (A682) that changes this reading: with random entries the junction is complete, with the all-ones matrix it is a
ring. Whether the history picks the order is the advisor's first next direction; in the one state the referee logged,
witness counts give rank 6, 6 and at least 10 at the three pairings, the highest at the pairing of non-neighbours of the
ring of rules. Six of seven on every four names would certify a cyclic order (points in convex position), not a plane.

## Referee

[Report](referee-R1/report.md) ([brief](referee-R1/brief.md)): **upheld with fixes, no Block.** Its own code reproduced every
computed claim and extended both tickets to all 35 kinds of state of four payments (24 names). Fixes folded in:
crossings occur at a parity table of four branches, not only at a block of four rules (Narrowing of the general rule, the
20-name statement stands); the rank-four count holds for any table and says nothing about the law; "one bit" belongs to the
missing-word reading (A679); the node lemma holds at every number of places; the parity step of the gluing is automatic,
the tree is what prevents cancellation; the plane criterion is closed by the Erdős–Szekeres theorem; prior work named
(ARITY-TEST-20261211-001 above all). These were caught before anything was recorded, so none is a correction under the
log's rules.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — rows 2 and 3 of the 17 December link reply | **Status:** Successful | Free-fermion form proved; four groups never divided six ways, through 24 names |
| Local direction — extended distance as one-bit separations of the missing table | Practically exhausted under this reading | It builds a tree of junctions; a ring appears only in the matrix reading, with a supplied order |
| Broader exploration — other readings of the price of sharing | Searching | Witness counts, block rank of the proof's matrix, other laws: untested |
| Long-term goal — G1 Space from a law (premise: distance is the only form of information) | Obstruction learned | At one bit, the law's sharing builds trees of junctions, not planes |

The attempt leaves the all-state lemma behind Ticket A unproved and rests both tickets on BEYOND-EIGHT's first section,
which has been tested but not refereed line by line. The bridge to G1 that remains is a reading in which a junction
carries an order: the advisor found that the proof's own matrix makes a parity junction of four a ring.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The order a junction carries | 2/3 — Substantial | 3/3 — Ready | Rerun the block-rank check with the proof's all-ones matrix at blocks, then witness ranks at the three pairings of the five block-of-four states → stop if all three pairings stay at block rank two, or witness ranks single out no pairing in the ring-shaped blocks | Selected · started |
| 2 | Ticket A as a theorem for the whole family | 2/3 — Substantial | 3/3 — Ready | Division census on the referee's 3,000 random systems and on one system with a one-zero table of four branches, then the proof → a rank-two division outside the list, or four names with two pairings | Alternative · deferred |
| 3 | A reader's version: is a table fixed by its words within six changes of one missing word? | 1/3 — Incremental | 2/3 — Testable | Search BEYOND-EIGHT's decoder and ARITY-TEST's recovery first, then rebuild the 45 kinds of state from those words → two tables that agree within six changes | Alternative · deferred |
| 4 | Junctions of another law | 1/3 — Incremental | 2/3 — Testable | Exhaust the 65,536 tables on four letters for exactly two pairings at two rectangles → none: park | Alternative · deferred |
| 5 | Referee BEYOND-EIGHT's first section line by line | 1/3 — Incremental | 3/3 — Ready | A side job beside any of the above → a gap, or upheld | Alternative · deferred |

The directions and their ratings are the advisor's ([answer](advisor_close_answer.md)); my checks follow. (1) Payoff 2
because a ring is not yet a plane: with every single name a one-bit separation, six of seven on every four names
certifies only a cyclic order; concreteness 3 because the first step reuses `bench/cutrank.py`. Checked: its rank-one
conditions (q = r, p = −r, p = q) match my own derivation; the bench did give blocks random entries
(`bench/fflib.py`, `support_matrix`) while the proof uses the all-ones matrix; the referee's witness ranks are 6, 6 and
at least 10 in the state (1,2),(3,4),(9,15), the highest at rules {1, 2} against {0, 3}, the non-neighbours of the ring
of rules 0–1–3–2 (`referee-R1/countread.log`). Unchecked: that gluing keeps the ring ("the block between branches i and
j is r_i J_ij r_jᵀ"); the first step tests it. Resource bound: under an hour. (2) Payoff 2 for a likely positive that
mostly confirms; `referee-R1/genfam.py` exists and builds the random systems. (3) and (4) are unchecked. (5) The
advisor read lines 14–35 and found no gap, which it says is not a referee.

**Corrections:** none. The referee's fixes were caught before anything was recorded or reported.
**Goals:** checkpoint for G1 (obstruction learned under the missing-word reading) and G19 (exchange holds for all
missing words of every state); no goal changed.
**Assumptions:** A679 to A682 added (the missing-word reading at rank two, the six-of-seven criterion, the surveyed
states, the supplied matrices); A679 carries the referee's finding.
**Scaffolds:** the missing-word reading (A679) was swapped by the referee for the allowed table (no separations beyond
single names) and for witness counts (pairings differ from links), so the four-groups result is about this reading; the
surveyed states (A681) were extended to 24 names and the result survived; the supplied matrices (A682) were varied and
the free-fermion pattern survived, while the block-rank observation changed (random entries give a complete junction,
the proof's all-ones matrix a ring), so that observation is about the scaffold; the plane criterion (A680) is taken from
the literature. None is expected to be replaced by the law.

## After the LAW-NOTE referee

The referee report's example of an even delta-matroid that is not a Pfaffian pattern (Kazda, Kolmogorov and Rolínek's
arity-6 example) is represented by a rational ±1 skew matrix; the bases of the Fano matroid are the right example (logged in
`docs/CORRECTIONS.md`, Not a block). Theorem and corollary unchanged.

## Final report as sent

Posted to John in the project thread, 2026-12-17 21:41 UTC:

> I've finished directions 2 and 3 of the link reply. The independent referee upheld both and found nothing that blocks either.
>
> **1. Every table is a free-fermion pattern (proved).** In every state of the law, the table of missing words is exactly the pattern of nonzero values of one free-fermion amplitude: the principal Pfaffians of one skew matrix, read from one missing word. It follows that exchange holds for every missing word in every state, so the exchange check on the 80-payment history cannot find a violation. It was checked on every word up to 24 names, on 66,000 words of the 80-payment history, and on 3,000 random systems of the same family.
>
> **2. Four groups are never divided six ways (computed up to 24 names).** Lines divide four points of a plane in six of the seven possible ways. The law's one-bit separations never do that. Four names get one pairing (a branching tree) or all three (four knots joined in one block), never exactly two. So, read as the price of sharing an answer, distance in this law builds trees of junctions, not a plane. This holds only when you read the missing words; reading the allowed words or the witness counts gives different results. An earlier study, ARITY-TEST, had already found the same one-bit splits.
>
> | Scope | Verdict | Why |
> | --- | --- | --- |
> | This attempt: rows 2 and 3 of the link reply | **Status:** Successful | Free-fermion form proved; four groups never divided six ways, up to 24 names |
> | Local direction: distance as one-bit separations of missing words | Practically exhausted under this reading | Gives a tree of junctions; a ring appears only when the matrix is read, with an order supplied by hand |
> | Broader exploration: other readings of the price of sharing | Searching | Witness counts, the matrix's own ranks and other laws are untested |
> | Long-term goal: G1 Space from a law | Obstruction learned | At one bit, sharing builds trees of junctions, not planes |
>
> **Next step:** Continue, selected: #1
>
> | # | Direction | Payoff | Concreteness | First step → stop when | Status |
> | --- | --- | --- | --- | --- | --- |
> | 1 | The order a junction carries | 2/3 Substantial | 3/3 Ready | Recheck the matrix's ranks with the proof's own matrix, then witness counts at the four-knot blocks → stop if no pairing drops to one bit, or the history picks no order | Selected · started |
> | 2 | Direction 2's result as a theorem for every state | 2/3 Substantial | 3/3 Ready | Survey the referee's 3,000 random systems, then the proof → a counterexample | Alternative · deferred |
> | 3 | Is a table fixed by its words within six changes of one missing word? | 1/3 Incremental | 2/3 Testable | Read the earlier decoders first → two tables that agree that far | Alternative · deferred |
> | 4 | Junctions of another law | 1/3 Incremental | 2/3 Testable | All 65,536 tables on four names → none with two pairings: park | Alternative · deferred |
> | 5 | Line-by-line referee of BEYOND-EIGHT's first section | 1/3 Incremental | 3/3 Ready | Side job → a gap, or upheld | Alternative · deferred |
>
> The advisor ranked these directions, and I have taken its top pick. On #1 its point is this. With the matrix that the proof itself uses, a junction of four knots is divided six ways, which is a ring rather than a complete junction. Which pairing it leaves out depends on an order of the knots that the construction supplies. In the one state the referee measured, witness counts point at the same ring as the history's own ring of knots. A ring is still not a plane, so it is rated 2/3.
>
> **Corrections:** none.
> **Goals:** checkpoint for G1 (obstruction learned) and G19 (exchange for all missing words).
> **Assumptions:** A679 to A682 added (reading missing words at one bit, six of seven as the mark of a plane, the states surveyed, the supplied matrices).
> **Scaffolds:** reading missing words changes the four-groups result when it is swapped, so that result is about this reading. The free-fermion pattern survives every choice of matrix. The ring reading depends on that choice.
>
> The first step of #1 has already run (JUNCTION-ORDER-20261217-001). With the proof's own matrix, all five four-knot blocks at 20 names become rings, exactly as the advisor predicted: two of the three pairings drop to one bit in the matrix. The pairing left out is fixed by the order in which the code lists the knots, which in one state differs from the history's own ring. So far the order comes from the construction, not from the law. Witness counts are next.
