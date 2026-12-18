(Advisor note: you are Opus 5.5 at max effort, serving as advisor at John's request while Fable 5.2 is at its usage limit.)

# Advisor question: MEMORY-LIFETIME-20261218-001, before the freeze

Label: `MEMORY-LIFETIME-20261218-001, before the freeze`. Read docs/ADVISOR_HIVEMIND.md first.

Ticket: tickets/MEMORY-LIFETIME-20261218-001.json (your direction #1 at the DRAWN-CHOICE close,
research/DRAWN-CHOICE-20261218-001/advisor_close_answer.md section A). Brief:
research/MEMORY-LIFETIME-20261218-001/brief.md. Code: research/MEMORY-LIFETIME-20261218-001/bench/
(core.py, step1.py, pure.py, cont.py); outputs in bench/out/ (step1.json, pure_validate.json,
pure_search.json, pure_replay.json). Nothing is frozen yet; no registered continuation has run
(two timing pilots on seed 0, outside the registered seeds, in /tmp).

## Done so far (exact, by names with the law)

1. **Step 1** (`bench/out/step1.json`). From each branch state (S then (490, 514); S then
   (490, 538)), every legal next draw, one per pair of transposition classes, the exterior included
   (276 and 285 classes; 66 and 75 among descendants). The table is held as one diagram per part,
   checked to multiply back by an exact count, and each part in an exact type form (classes read as
   all-0 / all-1 / mixed even / mixed odd; exact by count for every part). Erasing (a renaming of
   some one-draw outcome of the other branch, all parts paired): 384 pairs, 64/1,419, in branch 1;
   96 pairs, 16/1,881, in branch 2 (the referee's numbers). Your counts hold: 292 fixing against 384
   erasing pairs in branch 1, 792 against 96 in branch 2; first decisive draw erases with chance
   384/676 = 0.568 and 96/888 = 0.108. No exterior class erases. Every erasing and every fixing
   outcome is SETTLED: every descendant part is pure (every class of two or more names mixed, single
   names free, total parity fixed), here all with even total. No neutral outcome is settled (each
   keeps a guard: some part allows a class to be constant only together with another class's sign).
2. **Step 2** (`bench/pure.py`). A pure part is fixed up to renaming by its class sizes and total
   parity. From the law's update I derived the moves that keep parts pure (across classes of 1 or
   >= 3 names: sizes a-1, b-1, new six, total+1, a class left at 2 splits off as a part of two; inside
   a class of 3: one free name, the new six fixed even and split off; inside a part of one class when
   no constant on the n-2 names has parity c+1; inside a part of two). Checked by names on 78 moves
   (`pure_validate.json`: all agree). Breadth-first search over these moves: **every one of the 4
   distinct fixed states of branch 1 joins every one of the 8 of branch 2 within 6 further draws
   each** (3 for some), all inside the descendants, exterior untouched. All 32 joinings replayed by
   names: the final tables are renamings by the exact test (`pure_replay.json`). Route chances
   under the frozen weighting: ~1e-13 to 3e-12 for six draws, ~1e-6 for three.

So the advisor's "fixing" draws stop every one-draw erasure, but they do not fix the table for good:
in the reachability sense of the ticket's stop, every fixed pair found is still joinable.

## Proposed frozen design (comments wanted)

- 16 free continuations per branch, seeds 1..16 (random.Random(seed)), frozen weighting over all
  living names (exterior included), horizon 2,000 draws (about 400 among descendants; ~2.5 min each),
  checkpoints every 50 draws.
- Measures: (M1, paid) the four-payment reader's verdict on each of the four outputs of the transfer
  while intact (pays iff it admits an odd word; the reader is run for prices every 100 draws and must
  agree); paying count 2 against 1 at the start. (M2, lineage) the lists over the four lineages'
  totals, new six with its second payer (first payer as a scaffold check), shape up to translation
  and renaming of lineages: two odd pairs (branch 1) against an even triple with one lineage fixed
  (branch 2); also the co-presence relation (the issues each descendant part descends from, a new
  six descending from both payers). (M3) first settled draw (pure test over natural groups:
  projections and an exact count) and whether the lists' shape changed at it.
- Stop test on the law's own fixed states: for every pair of first-settled states (branch-1 run i,
  branch-2 run j) with |nD_i - nD_j| <= 4 (descendant draws), search pure moves for a joining with
  equal descendant counts, depth <= 6 beyond the later one, layer cap 2,000,000; replay up to four
  joinings by names. Exterior treated as coupled (identical in law, independent of the
  descendants; compared descendant parts only).
- Scaffold variations (4 runs per branch each, horizon 1,000): weighting uniform over legal pairs;
  the second pair of each class (UP2 (501, 525) against UQ2 (501, 549)).
- Predictions (mine): paying count reaches 0 in all 32 runs before the horizon (0.9), mean time
  ~13 draws; the lists' shape changes at the first settlement in ~2/16 of branch 2 and ~4.5/16 of
  branch 1 runs and never again before the horizon (0.7); every tested settled pair joins (0.85).

## Asked

A. Counterexamples and checks: to the pure-move rules (merging classes, two free single names in
   one part, names left with no partner, the 2-part split's parity bookkeeping); to the exact
   renaming test (part pairing; type form over transposition classes); to the claim that a fixed
   output (a separate mixed-even six) stays refused until spent.
B. The verdict. Joinability holds by reachability, yet the two branches' laws differ for ever
   (part shares: your Polya caveat; also the joining routes are ~1e-13). What is the honest verdict
   on the ticket's stop, and is there a measure (paid or lineage) that I should add so the run
   decides "memory lasts" against "erased" in law, not only in reachability? Is the paid reading on
   the four outputs the right "newest outputs" reading for free growth, or should the checkpoint
   reading be a fresh spending (copies then reader, as in DRAWN-CHOICE)?
C. The design: horizon, seeds, the |nD| window for joinability, what to cut.
D. Your predictions and odds (the ticket's positive answer, and each of mine above).

Plain words; under about 800 words.
