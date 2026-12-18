# The law's menu is unit propagation on its block tree

**Question** (the advisor's first direction at the close of KEEP-LINKS). Under the eight-name law a pair of living names is
legal exactly when paying it leaves a nonempty missing table. BEYOND-EIGHT's local tables make that a function of the
labelled block-and-rule tree. Is there a closed form?

## Result

**A pair is legal exactly when, after the payment, no knot's local table is empty and unit propagation of the forced
incidence bits through knots and blocks reaches no contradiction.** Computed exact on all 118,839 pairs tried (every pair of
every state of the law's histories through five payments, 58,043 pairs; a seeded 40 pairs at every state of 16 runs of 100
payments, 60,796 pairs), and proved by a classical theorem (below). It is read off the labelled tree in time linear in its
size. The propagation part is small under the law's draw: through six payments every illegal pair already has an empty knot
table, and on six further runs with every candidate pair at every state, 617 of 903,933 pairs needed propagation (531 of them
on one run), never more than three rounds (the referee's counts).

The forcing starts only at small knots, since a local table with four or more places has at least six rows left and, on
its own, no bit it can fix (it can pass on bits it receives, as below). With W0 a knot's local table is empty exactly when it has one living name in one block, no living names in one
block, or no living names in two blocks that both hold an odd number of its places. It forces incidence bits to one in four
cases:

| Knot | Forced |
| --- | --- |
| no living names, two blocks, both even | both bits |
| two living names, one block (six links, even) | its bit |
| one living name, two blocks (one odd, one even) | the even block's bit |
| no living names, three blocks, two of them odd | the even block's bit |

A block whose incidences are all forced but one forces the last to the parity it needs, and a block whose incidences are all
forced is a contradiction unless their sum has that parity. A knot that receives forced bits from its blocks can in turn have
no row left, or force its other bits: propagation runs through knots as well as blocks. The first legal-looking illegal pair
on run 1 shows a one-step chain: a knot with no living names in two even blocks and a knot with one living name split odd
and even both force their bits into the block of two they share, whose parity needs one bit, not two. The referee found the
knot step in a new run (seed 105, after 77 payments, pair (113, 465), and 22 more pairs like it): a knot with one living
name in three blocks receives two zeros from its blocks and has no row left. The advisor's rule, and the simpler rule "no
empty table and no block whose bits are all forced", miss those pairs; the propagation rule does not. The 118 misses of the
advisor's rule on the 16 runs come from 14 distinct obstructions repeated over successive states, and the case "two living
names in one block" never takes part in a contradiction in these data.

**Proof.** BEYOND-EIGHT's first section: the missing table is nonempty exactly when the local tables (each knot: even rows
on its living names and incidence bits, less the zero row and the mask row; each block: parity |B| − 1) have a common
solution. Each incidence bit lies in exactly one knot table and one block table, and the knots and blocks form a tree, so
adjacent tables share exactly one bit and the constraint system is acyclic in the strict (Berge) sense; for such a system
generalised arc consistency implies that a solution exists (the literature: Freuder 1982; Beeri, Fagin, Maier and
Yannakakis 1983; arc consistency alone does not decide every system acyclic in the looser sense, and the single shared bit
is what makes it decide this one). For two-valued variables, generalised arc consistency is unit
propagation: a parity table with two or more unknown bits supports both values of each, and a knot table removes a value
exactly when the other is forced. So the system has a solution exactly when no table is empty and propagation finds no
contradiction. ∎

**What it adds.** `ODD-EXCEPTIONS-20261211-001` already decides any proposed birth, and gives the whole menu, in polynomial
time on the same block tree (the referee found it; this study did not cite it at first). What this adds is the form: the
law's own legality is the consistency check of a Berge-acyclic constraint system, done by unit propagation, with the four
forcing cases and three empty cases made explicit. With the earlier results this completes the reading of
what the law can see: its table is a free-fermion pattern ([SHARING-LINKS](../SHARING-LINKS-20261217-001/freefermion.md)),
its growth reads the labelled block tree by this propagation and nothing inside a block
([JUNCTION-ORDER](../JUNCTION-ORDER-20261217-001/decision.md), [KEEP-LINKS](../KEEP-LINKS-20261218-001/scan.md)).

## Predictions ([frozen first](preregistration.md))

- P1 held: the local-table solver agrees with the law on every pair (the solver is a dynamic programme on the tree,
  [`bench/menu_tree.py`](bench/menu_tree.py); cross-checked against the count-vector engine on 3,874 states,
  [`bench/xcheck.py`](bench/xcheck.py), which happened to include no state with an empty table; the referee's own checks
  cover illegal states, 3,251,142 law pairs in all, including the census one payment further and runs with new seeds).
- P2 failed: the advisor's closed form agrees on all 58,043 census pairs but misses 118 of 60,796 pairs on the runs (it calls
  illegal pairs legal) ([`bench/census.log`](bench/census.log)).
- P3 failed the same way: my generalisation with forced knots of no living names misses the same 118.
- P4 held: the first failures name the missing datum, the forced bits of knots with three places
  ([`bench/diagnose.py`](bench/diagnose.py)).
- R5 (exploratory, frozen after the stop and before its run): the propagation rule agrees on all 118,839 pairs
  ([`bench/r5/summary.log`](bench/r5/summary.log)).
- The step balls at 2,000 payments (the advisor's second step) were not run.

## Scaffolds

- Along the runs, 40 candidate pairs per state were sampled with a stated seed; the rest were not run (recorded before the
  runs).
- One representative name per knot stands for its knot's names (names of one knot are interchangeable).

## Referee

[Report](referee-R1/report.md): **upheld, no Block; three narrowings folded in above** (the knot step of the propagation, the
Berge-acyclic citation, and the prior work in ODD-EXCEPTIONS-20261211-001). With its own code the referee matched the law on
3,251,142 pairs (the census, the census one payment further, the 16 runs, six new runs on the law's draw and six biased runs)
and checked the forcing and empty cases by hand.
