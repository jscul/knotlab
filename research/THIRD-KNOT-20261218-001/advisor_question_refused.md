# THIRD-KNOT-20261218-001: design check before freezing (one consultation)

Context: your close answer for LAW-NOTE (`research/LAW-NOTE-20261218-001/advisor_close_answer.md`, section A item 2) and
the brief `research/THIRD-KNOT-20261218-001/brief.md`. The law's engine is `research/COMBINE-AGAIN-20261215-001/words.py`;
Theorem 4 and Lemma 0 are in `research/LAW-NOTE-20261218-001/what_the_law_can_see.tex` (lines ~150-160, 324-366).
Nothing has been run yet. I ask for counterexamples and checks, not verdicts.

## The variant law (proposed exact definition)

Everything as the law (seed one W0 knot on names 1..8; birth k places a W0 knot on the two taken names and fresh names
9+6(k-1)..+5; the table = words over available names with no extension; the draw = a name uniformly among names with a
legal partner, then a partner uniformly among its legal partners, i.e. the named chance (1/a+1/b)/n), except: a name with
one or two holders is available; a birth that takes it adds a holder; it is spent (projected out) when it reaches three
holders (holder cap H = 3, a scaffold; H = 2 is the law). The table stays the projection of all rules onto the available
names, so it is still a sufficient state for the next table. Engine: words.py generalised to reduced BDDs (variable skips
allowed) with H as a parameter; H = 2 must reproduce words.py node for node, and with H = 3, projecting out the two-holder
names must give the law's table on every history that takes no name twice.

New table after a birth on (x, y), for fresh count w: both spent: rows[w] = AND over (a,b) with w+a+b in W of H|ab
(words.py's pay). One spent (y): rows[w] = ite(x=a: AND over b with w+a+b in W of H|ab). Neither spent: rows[w] =
H with each (a,b)-cofactor replaced by TRUE when w+a+b not in W.

## (b) By hand: the two legalities come apart, and how

- One-letter differences appear at the first birth: seed + birth on (1,2), names 1,2 kept. Words 11000000|000000 and
  11100000|000000 (seed letters | fresh) are both missing (the first violates the seed, the second the new knot).
- L1 (the menu: two missing words differ exactly at x, y) and L2 (the next table is nonempty):
  - both names spent by the birth: L1 <=> L2, under any table (for w in 1..5 the W0 candidates are a complementary pair;
    for w = 0, 6 the three candidates contain 01, 10). No Lemma 0 needed.
  - exactly one spent: L2 <=> the current table is nonempty (vacuous in a live state).
  - neither spent: L2 always holds (the new knot alone can be violated).
- Proposal: freeze L1 as the variant's legality: it is the law's own reading, it equals L2 wherever L2 reads anything,
  and L2 would make every pair with a one-holder name legal (a blind draw on most births).
  Question: is there a reason to prefer L2, or a third reading? Does L1 have a defect I miss once the table has
  one-letter differences (e.g. a pair legal by L1 whose birth adds nothing, or degrees inflated by one-letter differences)?

## (a) Separation: definitions and test beds

- Hank with three holders (a scaffold): the blocks of the incidence graph whose vertices are knots and spent names (a
  spent name joined to each of its holders). Labelled hank data, name for name: the knots; each knot's available names
  (two-holder available names named at both holders); the block-cut tree of the incidence graph with knots fixed, spent
  names and blocks unlabelled; and m_vB, the number of v's places in block B (W0 counts only). With two holders this is
  the glossary's hank tree with each bridge split at its name (same information).
- Test bed (a-sys): all connected multi-hypergraphs on 3..6 knots, spent names of two or three distinct holders, each knot
  holding 1..3 spent names (rest of its 8 places available, one holder), at least one three-holder name; tables by a
  separate count-vector engine (generalised `research/KEEP-LINKS-20261218-001/bench/scan.py`); groups by labelled hank
  data; a separation = a group with two tables. Your four-knot example is in this family; I will check it under W0.
- Test bed (a-hist): the variant's own histories under L1 through 5 births (3..6 knots), one per choice of holder
  classes (names with equal holder sets are exchangeable; lowest name taken), compared name for name. In these all spent
  names have three holders and two-holder names are available, so your example (a two-holder spent link) is not reachable.
  Question: is (a-sys) a fair reading of "systems on three to six knots"? Should the stop test use (a-hist) only? Can you
  see by hand whether a separation exists among (a-hist) at 6 knots (all spent names 3-uniform; parity code = vectors lambda
  on knots with sum 0 on each spent name's three holders), or a reason none can?

## (c) Growth against a blind draw

- 16 tapes (seeds 1..16), 100 births, the variant under L1 and the named draw; blind draw = a name uniformly among all
  available names, a partner uniformly among the others, table never read, never stops (in the variant an emptied table
  is not absorbing: a birth on two kept names makes it nonempty again).
- Per birth: d = least distance in the knot graph (knots adjacent when they share a name with at least two holders)
  between a holder of x and a holder of y, before the birth (0 when they share a holder). The birth closes a cycle of d+2
  knots. Short cycle: d in {1, 2} (I exclude d = 0, a doubled link). Linked: d = 1.
- Primary stop test: growth's short-cycle share above the blind tape's on at least 13 of 16 tapes (matched by seed).
  Report the linked share alike. Secondary (declared, not a stop): at every state of each growth tape, the exact chance
  of a short-cycle birth under the named draw against the blind draw at the same state (removes structural drift).
- Measured also: three-holder names made, menu share of legal pairs, names with no partner, largest hank share, and
  whether L1-legal pairs depend on wiring inside a hank (a linked pair legal where the exchanged unlinked pair is not).
- Questions: should d = 0 count as short? Should the stop require both shares? Is the blind draw right, or should it
  draw only among names the menu could ever reach (e.g. exclude two-holder names)? A confound: the menu may prefer
  two-holder names, so growth makes more spent names and different distances regardless of reading wiring; does the
  secondary same-state test answer that, or should it be primary? Your odds for each prediction, please, and anything
  that would make the test trivially pass or fail.

Also: the cost. Deciding a word is a general constraint problem now; my plan is to time 20 births of one tape first and cut
to a prefix (recorded as a deviation, "not run") if 16 x 100 would exceed an hour.
