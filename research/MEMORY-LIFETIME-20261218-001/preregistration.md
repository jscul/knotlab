# Preregistration: how long does the memory of a drawn choice last under free draws?

Ticket `MEMORY-LIFETIME-20261218-001` (G19; Memory B508, Recursion B510). Written before any evidence run of a
registered continuation. Run before the freeze: step 1 (`bench/step1.py` → `bench/out/step1.json`), step 2
(`bench/pure.py` → `bench/out/pure_validate.json`, `pure_search.json`, `pure_replay.json`; exact computations on the
law, not samples), and timing pilots on seeds 0 and 99 (outside the registered seeds; outputs in `/tmp`, discarded).

## The question and the stop

DRAWN-CHOICE-20261218-001 drew two outcomes of one free payment at the state S just after the four-issue transfer:
branch 1 pays (490, 514), a companion of U with one of P; branch 2 pays (490, 538), a companion of U with one of Q.
Spent by a written rule, they still differ in a paid reading, but one further drawn payment of an erasing class makes
them renamings. Here growth goes on freely under the frozen weighting.

**Stop (the ticket's).** A fixed pair of states that no renaming joins, with its chance under the frozen weighting
(**the memory lasts**); or every fixed pair still joinable (**the memory is erased under free draws**).

## Words and definitions

* **The law**: the exact missing-word update of `research/COMBINE-AGAIN-20261215-001/words.py`, copied byte for byte
  to `bench/words.py`. `bench/state.py` is a byte-for-byte copy of `DRAWN-CHOICE-20261218-001/bench/state.py`, which
  rebuilds S from the seed. Nothing else is imported from another study; FOUR-RECEIVERS `entrance_check.py` is never
  imported or run.
* **The frozen weighting**: a uniformly drawn eligible first name among all living names (the exterior included), then a
  uniformly drawn legal partner; pair i, j has chance (1/e)(1/d_i + 1/d_j). The new six counts with the **second
  payer** (the partner) for the lineage lists.
* **Part**: a set of names connected by legal pairs. Parts never join. The table is held as one diagram per part, and
  the product is checked by an exact count (`core.factorize`).
* **Class**: a transposition class (names x, y with (x y) carrying the table onto itself, by `law.swap`). Every renaming
  carries classes onto classes. **Type form**: each class word read as all zeros, all ones, mixed even or mixed odd; a
  part's form is the set of type vectors that occur, exact when it reproduces the part's word count (checked each time).
  Two tables are **renamings** of each other exactly when their parts can be paired, each pair by a size-keeping class
  bijection that carries type vectors onto type vectors (`core.renamings`).
* **Parity part**: a part whose missing words are exactly the words with every class of two or more names mixed (single
  names free) and a fixed total parity c. Up to renaming it is fixed by its class sizes and c.
* **Guard**: a condition in a part's form that lets a class be constant (or an output be odd) only together with some
  other class's sign, as in FOUR-RECEIVERS `turnover.md`, Lemma 4 ("the guard is d = 0 or b = 1"). A part with a guard
  is not a parity part.
* **Settled state**: every descendant part is a parity part.
* **Classes of the next draw**: pairs of classes in one part (all pairs between two classes give tables that are
  renamings). A class is **erasing** when the table after it is a renaming of a table after some one draw of the other
  branch; **fixing** when it is not erasing and leaves a settled state; **neutral** otherwise.
* **Fixed state**: a state just after a fixing draw. **Joinable**: two states, one of each branch, are joinable when
  some continuation of each, with equal numbers of descendant draws and the exterior untouched (coupled), reaches tables
  that are renamings of each other.
* **The four outputs**: U's, P's, Q's, R's six from the transfer (`D` in DRAWN-CHOICE). **The paid reading**: for each
  output still intact (all six names living), the four-payment reader's verdict (refereed: it pays exactly when the six
  admits an odd word), run for its named price every 100 draws. At S + choice the paying outputs are Q's and R's in
  branch 1 (two) and R's in branch 2 (one). A copy before the reader (the DRAWN-CHOICE spending) gives the same verdict
  (its Corollary 7: the newest outputs allow the lower set of the old lists), so the outputs are read directly.
* **The lineage lists**: the sign lists of the totals over each lineage's living names (U, P, Q, R), and their
  **shape** up to translation and renaming of lineages. Branch 1 starts with two odd pairs
  (`0000,0011,1100,1111`), branch 2 with an even triple beside a fixed lineage (`0000,0011,0101,0110`); one lineage
  pair with two fixed is `0000,0011`.
* **The co-presence relation**: the pairs of the four issues whose descendants share a part (a new six descends from both
  payers), up to renaming of the issues. Branch 1 starts with two separate links (UP, QR), branch 2 with every pair of U,
  Q, R linked and P alone. Since parts never join, links can only be lost.

## Step 1 (done; `bench/out/step1.json`, 137 s, 5.1 GB)

| | Branch 1 (490, 514) | Branch 2 (490, 538) |
|---|---|---|
| Descendant parts just after the choice | 44, 36, 6, 6 | 58, 16, 6, 6, 6 |
| Classes of the next draw (descendants) | 276 (66) | 285 (75) |
| Erasing | 12 classes, 384 pairs, **64/1,419** | 3 classes, 96 pairs, **16/1,881** |
| Fixing | 10 classes, 292 pairs, 146/4,257 | 28 classes, 792 pairs, 4/57 |
| Neutral (descendants) | 44 classes, 930 pairs, 217/1,419 | 44 classes, 930 pairs, 289/1,881 |
| Exterior (neutral; none erases) | 3,344 pairs, 76/99 | the same |
| Erasing share of the first decisive draw | 384/676 = 96/169 ≈ 0.568 | 96/888 = 4/37 ≈ 0.108 |

The advisor's hand counts (`DRAWN-CHOICE .../advisor_close_answer.md`, A) hold: 292 fixing against 384 erasing pairs,
792 against 96. The referee's erasing chances are reproduced. Every erasing and every fixing outcome is settled, all
parity parts with even total; no neutral outcome is settled. Outcomes outside the parity-vector form (the referee's
`form: False` classes, draws inside one class) are decided by names in the type form: all neutral. Neutral classes that
spend an output: the doubles inside an output six. After every fixing draw, every still-living pair of the branch's
erasing classes is refused (`bench/fixcheck.py` → `bench/out/fixcheck.json`): the advisor's "no erasing pair is legal"
holds for those pairs.

## Step 2 (done; `bench/pure.py`)

From the update ((s, z) missing after iff z is mixed and (s, p) was missing for both fillings p of the payers with
parity 1 + parity(z)), a draw in a parity part (sizes S, total c) gives: across classes of a and b names (each 1 or at
least 3), the classes a − 1, b − 1 and a new six, total c + 1, a class left with two names splitting off as a part of two
(parity one) and a class left with none going; inside a class of 3 beside another free class, one free name and the new
six fixed even and split off; inside a part of one class of n names, classes n − 2 and 6 at total c + 1 when no constant
word on n − 2 names has parity c + 1; inside a part of two, a mixed even six; inside a class of 4 or more beside another
free class, a guard. Checked by names on 39 distinct moves from two fixed states (all agree, `pure_validate.json`;
the advisor question said 78 by a miscount).

Breadth-first search over these moves: **each of the 4 distinct fixed states of branch 1 joins each of the 8 of branch
2 within 6 further draws each** (3 for some), all inside the descendants. All 32 joinings were replayed by names; every
pair of final tables is a renaming by the exact test (`pure_replay.json`). Route chances under the frozen weighting
range from 6.4 × 10⁻¹⁴ to 3.3 × 10⁻¹² per branch for six draws, and up to 2.7 × 10⁻⁶ for three.

So the fixing draws stop every one-draw erasure (the erasing pairs become pairs across parts), but they do not fix the
table for good: every fixed pair step 1 can produce is joinable. At both ends of every one of the 32 joinings the lineage
lists still have their branch's shape (two odd pairs against an even triple), although the tables are renamings
(`pure_replay.json`): the lists read labels of the record, not the table.

**A theorem used below (from the update).** A word kept by a payment was missing before for every filling of the payers
(`words.py`, `pay`), so the words shown on names a payment does not take only shrink. Hence an intact output that admits
no odd word never admits one again; `cont.py` asserts it at every reading.

## The continuations (registered)

* **Main**: 16 free continuations per branch, seeds 1 to 16 (`random.Random(seed)`), frozen weighting, every living
  name competing, the exterior included and carried name by name; horizon **2,000 draws** (timed: 155 s and below 5 GB
  on seed 0); checkpoints every 50 draws; the reader run for prices at every second checkpoint (it must agree with the
  verdict, asserted).
  `bench/cont.py --branch b --seed s --horizon 2000 --every 50` → `bench/out/cont_b<b>_s<s>.json`.
* **Recorded at every descendant draw**: the paid reading while some output pays; the lineage lists' shape; whether the
  state is settled (parity parts over the natural groups, by projections and an exact count). At checkpoints also the
  co-presence relation, the descendant parts, the settled state's parity parts, the **starting parts** (each descendant
  part present just after the choice together with every part later split from it; both payers of a draw always lie in
  one part, so a new six belongs to its payers' starting part), the descendant names with no partner, and how many of the
  92 names alive at the choice still live. The first-payer lists are recorded, not reported (a label too).
* **What each reading measures.** The paid reading reads the four outputs, which are names alive at the choice: it
  measures how long those carriers keep the paid difference, not memory after turnover (B508 asks for the latter). The
  lists and the co-presence relation read the record's labels. **The starting parts are the test in law**: a starting
  part gains four names per draw inside it and is drawn in proportion to its names while all have partners, so its share
  of the descendant names follows the literature's Pólya urn exactly (a martingale): the share of the starting part that
  was largest just after the choice has mean 44/92 = 0.4783 in branch 1 and 58/92 = 0.6304 in branch 2 at every time,
  with limits Beta(11, 12) and Beta(14.5, 8.5) (standard deviation about 0.10; standard error over 16 runs about 0.025).
  If it holds, the two laws never coincide, though no single history shows its branch.
* **Scaffold variations** (cheap; every 50): 4 continuations per branch under a weighting uniform over legal pairs
  (seeds 101 to 104; horizon 400, since that weighting sends most draws to the largest part, which then grows fast:
  timed at 37 s for 300 draws); 4 per branch from the second pair of each class, UP2 (501, 525) and UQ2 (501, 549)
  (seeds 201 to 204; horizon 1,000). Files `cont_b<b>_s<s>_<variant>.json`.
* **Analysis** (`bench/analyze.py`, frozen): per run, the draw at which no output pays (the paid memory's end in that
  run), the first settled draw, the shapes at the start, at the first settlement and at the horizon; per branch their
  distributions; the total-variation distance between the branches' empirical laws at the horizon (16 runs each: a
  sample, not a law); the starting-part shares at t = 500, 1,000, 1,500 and 2,000 against the urn's means. **The stop
  test on the law's own fixed states**: every pair (branch-1 run, branch-2 run) of first-settled states with
  descendant-draw counts within 4, searched for a joining with equal descendant counts (depth 8 from each, rounds capped
  at 150,000 states and cached as state hashes; a cut round is flagged, and a pair not joined before a cut is "cut");
  **control**: the same test on pairs of first-settled states within one branch (if those join as readily, the joinability
  describes the law, not this choice). Up to four joinings are confirmed on the states, replayed by names (runs rebuilt
  from their seeds, parts located by their natural groups), tested for renaming, with the lists' shapes at both ends. For B510 (does growth make new restrictions as fast as it erases old ones?):
  per run, the share of descendant draws after the first settlement that leave the state settled, and how many times a
  guard comes back.
* **Compute**: 155 s and under 5 GB for a main run on an unloaded machine; the machine is shared (load average about
  17 at the freeze), so up to about 10 minutes each. Each run is its own process under
  `systemd-run --user --scope -q -p MemoryMax=8G`, six at a time (`bench/run_all.sh`); the variations under a minute or
  two each; the analysis a few minutes (timed on six pilot states: 26 s, 0.4 GB). About an hour in all, within the limit.
  Nothing is cut.

## What decides the stop

* **Not fixed** (the ticket's second outcome, read as reachability: no invariant of the table fixes the choice) if every
  fixed pair tested is joinable: the 32 of step 2 and every tested pair of first-settled states. It is reported as "not
  fixed", not as "erased", since joinability says what can happen, not what does. A pair not joined within the depth, or
  cut, is reported as such, never as a fixed pair: bounded search cannot show that no renaming joins.
* **The memory lasts** needs a proof that some pair is never joinable; none is in hand.
* Reported beside the stop, since joinability is about what can happen and not about chance: how long each reading
  keeps the branches apart in the samples (the paid reading; the lists; the co-presence relation), with the warning
  that part shares follow the literature's Pólya urn, so laws of part sizes differ for ever and prove nothing.

## Predictions

| # | Prediction | Advisor | Mine |
|---|---|---|---|
| 1 | The paid reading reaches no paying output in all 32 runs before the horizon; mean draw of that end about 13 (rate ≈ 0.079 per draw at the start), between 8 and 20 | 0.99; 0.8 for the mean | 0.9 |
| 2 | (Now a theorem, asserted in the code: a refused intact output never pays again) | — | — |
| 3 | The lists' shape changes at the first settlement in about 2 of 16 runs of branch 2 (4/37 by step 1) and about 4 to 5 of 16 of branch 1 (the 192 erasing pairs inside one lineage), and never changes after the first settlement before the horizon | 0.5 for the counts (neutral draws usually come first: 289 against 148 of 1,881 in branch 2); 0.85 for "never again" | 0.7 |
| 4 | The co-presence relation at the horizon: two separate links in most runs of branch 1, three linked issues with one alone in most of branch 2; links lost only after an erasing settlement | — | 0.7 |
| 5 | Every tested pair of first-settled states is joined within the depth (none cut); the within-branch control joins as readily | 0.6 | 0.75 |
| 6 | Every replayed joining is a renaming by names | — | 0.95 |
| 7 | The scaffold variations agree with 1 to 3 | — | 0.8 |
| 8 | Guards come back after the first settlement in most runs (new restrictions keep forming); the settled share after it is below one half in most runs | — | 0.6 |
| 9 | The starting-part shares stay within two standard errors of the urn's means 0.4783 and 0.6304 at every registered checkpoint; no descendant name without a partner | 0.8 | 0.8 |
| Ticket | A fixed pair no renaming joins, with positive chance | ≤ 0.03 (its earlier 0.6 withdrawn: it rested on the lineage lists) | 0.05 after step 2 |

## Scaffolds

| Scaffold | Varied here? |
|---|---|
| The supplied state at the choice S (the preparation and the transfer) | not varied (not cheap) |
| The transfer's across copy | not varied: with the within copy there is no paid difference to lose (DRAWN-CHOICE wT) |
| The two classes compared | UP2 against UQ2 |
| The frozen weighting | a weighting uniform over legal pairs |
| The reader | the verdict is the refereed "admits an odd word"; the reader itself run for prices |
| The lineage bookkeeping (new six with its second payer) | first payer, at every checkpoint; and the co-presence relation, which needs no convention |

## Advisor consultation

Consulted once before the freeze (Opus 5.5 at max effort standing in for Fable 5.2; [question](advisor_freeze_question.md),
[answer](advisor_freeze_answer.md); it added one entry and one standing fact to `docs/ADVISOR_HIVEMIND.md`). It read the
code and ran nothing. **Adopted**, each checked first:

* **The cut flag.** `pure.layers` kept a cut round and stopped, and the analysis tested `len(L) <= depth`, so a cut at
  the last depth passed as "none within depth" (checked in the code). `layers` now flags the cut.
* **Free single names merge** into one class with unrestricted words; the part of an even number of free names with odd
  total is the same table as one mixed odd class. The search's canonical form now maps one to the other, and replays
  locate parts by their natural groups, not by transposition classes (which the merge changes).
* **The shrink theorem** (an intact output once refused never pays again) is proved from `pay` and asserted in `cont.py`
  instead of predicted.
* **Report the stop as "not fixed", not "erased"**, and add the within-branch control.
* **The lists and the co-presence relation are labels**: checked at both ends of all 32 step-2 joinings (renamings with
  different list shapes). Kept as the brief asks, read as the record's labels.
* **The paid reading reads names alive at the choice**: kept, read as the carriers' lifetime. No fresh spending at
  checkpoints (in a settled state it would read only which sixes are separate even parts, plus a supplied schedule).
* **The starting parts against the urn** as the test in law, the names with no partner, and the survivors of the 92.
* **Numbers reconciled**: depth 8; cap 150,000 (lowered from 300,000 so that 32 cached runs fit the memory cap, rounds
  cached as hashes; timed on six pilot states: 26 s, 0.4 GB); the uniform-weighting horizon 400 (the question said
  1,000 before it was timed).
* **The first-payer lists** are no longer a reported measure.

**Checked and kept as it was:** UP2 and UQ2 are not renamings of UP and UQ just after the choice (same part sizes,
different tables; `bench/startcheck.py` → `bench/out/startcheck.json`), so they stay a scaffold variation. **Not
adopted:** the lone class of three as a search move (its draw leaves a name with no partner; omitting a move can only miss
a joining, never make a false one). The advisor's hand estimate that a lineage dies out of a part with chance about
0.509^m is not used.

## Publication hold

Exact computations on one supplied state of the program's law. Nothing here bears on SAT, factoring or cryptography.

## Freeze

The sha256 of this file and of the bench code, with the time, go to `bench/out/FROZEN.txt`. Any change after it is a
recorded deviation.
