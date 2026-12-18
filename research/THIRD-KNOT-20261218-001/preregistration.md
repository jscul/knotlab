# THIRD-KNOT-20261218-001: preregistration

Frozen 2026-12-18 before any evidence run (file written 06:46:16Z; the first evidence run, `bench/out/sep_sys_example.jsonl`,
at 06:47:02Z; the stamp first written here, 06:50Z, was a guess and is corrected). Brief: [brief.md](brief.md). Source of the direction: the advisor's
close answer for LAW-NOTE ([answer](../LAW-NOTE-20261218-001/advisor_close_answer.md), section A, item 2).

**Advisor.** The brief asks for one consultation before freezing. The call was refused: "The advisor's allowance for this
orchestration is used up" (`/tmp/advisor/ask_opus.sh`, exit 3). The question as written is kept for the orchestrator in
the finding. The design below is therefore mine, frozen without the advisor's check (a deviation from the brief). The
predictions credited to the advisor are those of its close answer, given before anything here was run.

**What was run before this freeze (not evidence).**
- Engine checks (`bench/check_engine.py`): with the holder cap 2 the engine gives words.py's own table and menu on all
  203 law histories through four births; with cap 3, projecting out the two-holder names gives the law's table on the same
  histories; with cap 3 the diagram engine and an independent count-vector engine (`bench/systems.py`) agree on all 89
  variant histories through three births (missing-word counts, the menu, one-letter differences, 3,560 sampled words).
- A timing pilot of the growth on a tape that is not one of the sixteen (seed 99, 17 births). The exact diagram roughly
  triples in cost per birth from birth 13 on (61.8 s cumulative at 17 births; the process died at birth 18, very
  probably at the 8 GB cap). The pilot also printed its menu: **every pair of available names was legal at every one of
  its 17 states**, and every name had a one-letter difference from the second state on. I saw this before freezing; it
  changed the predictions below and led to Lemma A, which makes growth to 100 births computable without the diagram.

## Definitions

- **The variant law (cap three).** As the law (`research/COMBINE-AGAIN-20261215-001/words.py`): a seed knot on names 1..8,
  birth k places a knot on the two taken names and fresh names 9+6(k-1) .. 9+6(k-1)+5, every knot under
  W0 = {0, 1, 3, 5, 7, 8}; the table is the set of missing words (words on the available names with no extension to the
  spent names satisfying every knot), the projection of all rules. Change: a name with one or two holders is available;
  a birth that takes it adds a holder; it is spent when it has three holders. The cap of three holders is a **scaffold**.
  Engine: `bench/variant.py` (reduced ordered diagrams with skipped names, the cap as a parameter).
- **The two legalities.** L1, the menu: two available names x, y may meet when two missing words differ exactly at x and
  y (the law's `menu`). L2: the birth on x, y leaves a nonempty table.
- **Shown by hand before the freeze (b).** (i) One-letter differences appear at the first birth: with names 1, 2 kept after
  the birth on (1, 2), the words 11000000|000000 and 11100000|000000 (seed letters | fresh letters) are both missing.
  (ii) When the birth spends both names, L1 holds exactly when L2 holds, for any table (for a fresh count w of 1 to 5 the
  completions W0 allows are a complementary pair (a, b), (1-a, 1-b); for w = 0 or 6 the three include 01 and 10). When it
  spends one, L2 holds exactly when the current table is nonempty; when it spends none, L2 always holds (the new knot's
  own letters can break it).
- **Frozen legality: L1** (a **scaffold**). Why: it is the law's own reading of the table; it agrees with L2 at every birth
  where L2 depends on the table at all; L2 would make every pair with a one-holder name legal.
- **Lemma A (proved here; to be checked by computation).** Under W0 with any number of holders, let K be a knot all of
  whose eight places hold available names. Every word whose letters at K have an even number of ones other than 0 and 8
  is missing, whatever the spent names are. So if K holds neither x nor y, such a word and the word with x and y flipped
  are both missing; if K holds both, take four ones at K with x = 1, y = 0, and flip. Either way x, y may meet. Under the
  cap three, two available names have at most four holders between them, so **if at least one knot with every place
  available holds both or neither of every pair (in particular, if five knots have every place available), every pair may
  meet, every name has the same number of partners, and the named chance (1/a + 1/b)/n of every pair is 1/C(L, 2), with
  L the number of available names: the named draw is then the blind draw.**
- **Labelled hank data with three holders** (a **scaffold**: the glossary's hank is defined for two holders). The blocks
  of the incidence graph whose vertices are the knots and the spent names, each spent name joined to its holders. The data,
  name for name: the block-cut tree of that graph with every knot fixed and spent names and blocks anonymous; at each knot
  of each block, the number of the knot's places there (W0 counts only); every available name with its holders. With two
  holders this is the glossary's hank tree, each bridge split at its name. This reading is finer than the blocks of the
  knot graph in which a three-holder name joins its holders pairwise, so a separation under it is one under that reading.
- **Knot graph and d.** Two knots are adjacent when they share a name that has at least two holders. For a birth on x, y,
  d is the least distance between a holder of x and a holder of y before the birth (0 when they share a holder); the birth
  closes a cycle of d + 2 knots. **Short cycle:** d = 1 or 2 (d = 0 is a doubled link). **Linked:** d = 1.

## What is run, and the stop rule

**(a) Separation under W0.** Two test beds, reported apart.
- (a-sys) Systems (`bench/sep_sys.py`): connected systems on three to six knots, each spent name with two or three
  distinct holders, each knot holding one to three spent names (the rest of its eight places available, one holder), at
  least one name with three holders. All of them on three to five knots (16; 445; 16,402) and all six-knot systems with
  one or two spent names per knot (7,935); of the 788,910 six-knot systems with up to three, a sample of 20,000 with seed 1
  (a cut; the rest not run). The advisor's four-knot example is checked by name.
- (a-hist) The variant's own histories under L1 through five births (three to six knots), one per choice of holder classes
  at each birth (names with equal holder sets are exchangeable; the lowest names are taken), compared name for name
  (`bench/sep_hist.py`). Through five births there are at most 83,000 of them if every class pair were legal.
- A **separation** is a group of systems with equal labelled hank data and two different tables. For (a-hist) I also
  report menu separations (equal data, different menus), the share of states with a complete menu, and whether Lemma A's
  condition holds.

**(b) One-letter differences and the two legalities**, on every (a-hist) state and every birth from it: the count of
states with a one-letter difference, and L1 against L2 by the number of names the birth spends.

**(c) Growth against a blind draw.** Sixteen tapes, seeds 1 to 16, 100 births each (`bench/grow2.py`).
- Variant growth: the named draw on the L1 menu (a name uniformly among names with a partner, then a partner uniformly
  among its partners). At each state the menu is taken from Lemma A when its condition holds (then every pair may meet)
  and from the exact diagram otherwise; while the diagram is cheap (through 12 births) both are computed and must agree.
  If at some state Lemma A's condition fails and the diagram is beyond reach, the tape stops there and the remaining
  births are reported as not run.
- Blind draw (a **scaffold**): a name uniformly among all available names, a partner uniformly among the others; the
  table is never read; it never stops. Same seed, same random calls.
- Measured: short-cycle share, linked share, d = 0 share, names spent, takings of two-holder names, the largest block's
  share of knots, and at each state of a growth tape the exact chances of a short and of a linked birth under the named
  draw and under the blind draw (secondary, not a stop).
- **Stop rule (the brief's).** STOP the line if (a) finds no separation under W0 up to six knots, or if the variant's
  short-cycle share is above the blind tape's on fewer than 13 of the 16 tapes (a tie is not above). Report the linked share
  alike. GO only if both hold.

## Predictions

The advisor's (close answer, before anything was run): a separation, about 0.8; a G1 candidate, 0.05 to 0.1.
Mine, after the pilot:

1. (a-sys) A separation exists; the advisor's four-knot example separates under W0 (0.95).
2. (a-hist) A table separation exists among the variant's own histories through five births (0.6).
3. (a-hist) A menu separation exists among them (0.15): menus are almost always complete.
4. (b) Every (a-hist) state after the first birth has a one-letter difference (0.9). L1 equals L2 at every birth that
   spends both names, and L2 holds at every other birth (1.0, by hand).
5. (a-hist) At least 95% of states have a complete menu, and every incomplete one fails Lemma A's condition (0.8).
6. (c) Lemma A's condition holds at every state of all sixteen tapes after at most the first few births, so every growth
   tape draws exactly as its blind tape and the stop test finds 0 of 16 (0.85). The stop test passes (0.02).

## Scaffolds

The cap of three holders; L1 as legality; the blind draw; the reading of hanks for three holders; the lowest-name choice
within a holder class; the (a-sys) family and its seeded cut; d = 1, 2 as a short cycle. Tested under another choice where
cheap: the cap of four (Lemma A's condition, needing seven knots with every place available, on the same tapes); L2 in
place of L1 (by hand above, and computed in (b)); the coarser reading of hanks follows from the finer.

## Deviations recorded after the freeze (appended; the text above is unchanged except the corrected stamp)

1. Lemma A's strong form (two full knots suffice) and Lemma B (two checks on rich knots suffice) were added to the
   growth's certificate after tapes 4, 8 and 13 stopped as "not run" under the one-knot form; both are proved in
   [finding.md](finding.md) and checked against the exact diagram. All sixteen variant tapes were rerun with them.
2. The five-birth enumeration of (a-hist) ran out of memory in `sep_hist.py` and was cut to 12 of the 81 three-birth
   subtrees (seed 1) in `sep_hist_lean.py`; the rest not run.
3. The menu account by the parity code (`bench/parity_code.py`) is post hoc, found after the runs.
