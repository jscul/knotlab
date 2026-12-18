# Independent referee report R1: MENU-TREE-20261218-001

**Verdict: claims 1, 2 and 3 upheld, and the proof is correct. There is no Block. There are three Narrowings, all
about how the result is explained and evidenced, not about the rule:**

1. **The prose leaves out the knot step.** The study's own run data never needs more than one block step. But under
   the study's own draw a new seed (105) gives 23 illegal pairs whose contradiction sits at a *knot* table. The tabulated
   forcing plus the block rules misses all 23. The propagation rule, mine and the study's, gets all of them right.
2. **The citation should say Berge-acyclic.** "Generalised arc consistency decides an acyclic system" is false for
   alpha-acyclic systems in general. It holds here because adjacent tables share exactly one bit.
3. **Prior work: the tree decision itself is not new.**
   [ODD-EXCEPTIONS](../../ODD-EXCEPTIONS-20261211-001/messages/proof.md) already decides any proposed birth, and gives
   the whole menu, in polynomial time on the same block tree. It should be cited.

All code is my own (`referee-R1/code/reflib.py` and the scripts beside it). For the law it uses words.py itself
(`pay`, `menu`, the decision diagram). For the tables it uses BEYOND-EIGHT's first section, rebuilt from scratch:

- blocks come from networkx, and each knot's table is enumerated over its letters and incidence bits;
- an exact sum-product count of the local-table solutions is computed on the incidence tree;
- a queue-based generalised arc consistency (GAC) runs on Boolean domains;
- when GAC succeeds, a solution is built top-down from its domains and checked against every table.

The study's `propagation_rule` and `local_nonempty` are imported only as objects under comparison.

## Summary

- **Claim 1 upheld, more strongly than stated.**
  - My census of every legal history matches the study's exactly through five payments: 2,881 states, 58,043 pairs,
    55,554 legal.
  - One size past, through six payments: 55,555 states and 1,492,433 pairs, of which 1,353,280 are legal.
  - On every one of these pairs the law's count of missing words equals the number of solutions of the local-table
    system. That is stronger than nonemptiness: since y is unique given x, the solutions biject with the missing words.
  - Along runs I took legality from the law's `menu` for every candidate pair. I confirmed it with `pay` itself, and the
    count with the sum-product count, on 8,372 pairs, illegal-by-propagation pairs first. There were 0 mismatches.
- **Claim 2 upheld.**
  - My replication of the 16 tapes and of their seeded sample of 40 pairs per state matches `census.log` tape for tape:
    60,796 pairs, 33,695 legal, and 118 advisor misses for both rule 3 and rule 4 (`reps_summary.log`).
  - Every miss calls an illegal pair legal, and every miss is on the runs. On the census through six payments the
    advisor's rules are exact.
  - On my new runs the advisor misses 566 pairs under the KEEP-LINKS draw and 75 under biased draws.
- **Claim 3 upheld as a rule, and the proof is correct (details below).** My GAC, the exact count, the constructive
  build and the study's `propagation_rule` agree with the law on every law pair I tried, 0 disagreements:

  | Set | Pairs |
  | --- | ---: |
  | census through six payments | 1,492,433 |
  | the 16 tapes | 60,796 |
  | six new runs, KEEP-LINKS draw (seeds 101–106), every candidate pair at every state to 100 payments | 903,933 |
  | six runs with biased legal draws (uniform knot pair; fewest living names; same block), every candidate pair | 793,980 |
  | **total** | **3,251,142** |

  They also agree on synthetic networks of the law's shape (below).
- **Forcing and emptiness cases checked by hand and by enumeration** (`tables.log`).
- **Scaffolds.**
  - One name per knot: the law's menu is constant on all 153,875 knot-pair classes of names over the 100 states of tape 3
    (`representatives.log`).
  - The 40-pair sample is reproduced exactly.
- **Publication hold:** nothing here bears on SAT, factoring or cryptography. The result is arc consistency on a
  Berge-acyclic system of tables with at most eight places each, a classical polynomial-time object.

## Main finding: the law's menu needs the knot step, and the study's own draw reaches it

Call a pair *illegal by propagation* when it is illegal but no knot table is empty. I measured how deep propagation must
go with synchronous rounds: in a round every table reads the domains of the round before. Round 2 is a block all of
whose incidences are forced by their own knots' tables, which is exactly the four tabulated cases. Round 3 or more means
a block passes a bit on and a knot table then acts on it.

| Data (law) | Illegal pairs | Empty knot table | By propagation | Round 2 | Round ≥ 3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| census, through 6 payments | 139,153 | 139,153 | 0 | 0 | 0 |
| study's 16 tapes (sample) | 27,101 | 26,968 | 133 | 133 | 0 |
| new KEEP-LINKS runs 101–106 | 435,263 | 434,646 | 617 | 594 | **23 (seed 105)** |
| biased draws 201–206 | 436,002 | 435,849 | 153 | 153 | 0 |

Points to read from the table:

- **The census never tests forcing at all.** Every illegal pair through six payments has an empty knot table.
- **The study's 118,839 pairs cannot tell the full propagation from a simpler rule.** That rule is: "no empty table, and
  no block all of whose incidences are forced by the four cases."
- **The simpler rule fails under the study's own draw** (`deep_natural_example.log`).
  - The case: seed 105, the state after 77 payments, pair (113, 465), issued by knots 18 and 77. Words.py's `pay` gives
    the empty table, and the menu agrees.
  - Paying spends knot 18's next-to-last name. Knot 18 is left with one living name in three blocks of 2, 3 and 2
    places, so its table forbids exactly 000 and the mask 010 (ordered as the blocks).
  - Knots 2 and 19 are spent, each in two even blocks, and each forces a 1 into its 2-block with knot 18. Each 2-block
    has target 1, so each passes a 0 to knot 18.
  - Knot 18's two even incidences are then 0, and both remaining rows are forbidden. The contradiction is at a knot
    with four places, which has no forced bit of its own.
  - The advisor's rules, the generalisation and the one-step rule all call it legal. GAC calls it illegal, and so does
    the study's `propagation_rule`.
  - The same obstruction recurs at successive states: 23 pairs. The three I stored are this same pair at 78, 79 and
    80 payments.
- **A hand-built law history shows the same mechanism with the seed as the site** (`code/handbuilt.py`,
  `handbuilt.log`).
  - The payments by issuing knots are (0,0)×4, (3,4), (1,1), (1,6), (1,7), (1,8), (1,9), (2,2), (2,11), (2,12), (2,13).
    In names: (1,2) (3,4) (5,6) (7,8) (21,27) (9,10) (11,39) (12,45) (13,51) (14,57) (15,16) (17,69) (18,75), then
    the illegal (19,81).
  - The seed ends with no living names in three even blocks. It receives two zeros through 2-blocks from knot 1 (spent,
    6+2) and knot 2 (one name, 5+2), and has no row left.
  - The legal states at 9 to 13 payments also carry forcing chains through knots, up to 6 rounds.
  - The law's count equals the local-table count on all 13 legal prefixes.

So the study's headline rule ("unit propagation ... through knots and blocks") is the right one, and it is needed.

**The prose under the result is incomplete.** It says "the forcing comes only from small knots" and then describes
only the block steps. It does not say that a knot passes forcing on and can be the site of the contradiction. Three
places need it:

- a knot with one living name in three blocks, or a spent knot in three even blocks, that receives two zeros;
- a knot with two living names in two even blocks, which turns a received 0 into a 1;
- a spent knot in three blocks, two of them odd, which turns a received 1 into a 0.

**Claim 2's "missing datum" holds for the study's 118 misses, but the full datum is larger.** Those 118 are all decided
at a 2-block. One size past (new seeds), the datum must also include the knot tables that receive forced bits.

## The 118 misses, case by case (`cases_summary.log`)

All 133 illegal-by-propagation pairs on the 16 tapes are decided at a block of two knots, each of which forces a 1
(target 1):

| Cases forcing into the 2-block | Pairs | Advisor misses |
| --- | ---: | ---: |
| one name in odd+even blocks; spent in two even blocks | 85 | 85 |
| one name in odd+even blocks, twice | 32 | 32 |
| spent in two even blocks, twice (the advisor's own clause) | 15 | 0 |
| spent in three blocks (two odd); spent in two even blocks | 1 | 1 |

- The case "two living names, one block" is derived correctly but never takes part in a contradiction in these data.
- The 133 pairs come from 14 distinct contradicted knot pairs: one tape's obstruction recurs over successive states
  and sampled pairs. "118 pairs" is a correct count, but it is not 118 independent structures.
- The study's example on run 1 is reproduced: knot 1 is spent in blocks of 2 and 6 places, knot 15 has one name in
  blocks of 5 and 2, and their 2-block has target 1.

## The forcing and emptiness cases, by hand

Write l for living names, d for blocks and m for a knot's places in a block. Then l + Σm = 8, so the mask on the
incidences has the parity of l. Project the knot's letters away. This is exact, since each letter lies in one table only:

- **l ≥ 3: every incidence row is allowed.** An odd row takes a weight-1 word, which is not the mask. An even nonzero
  row takes x = 0. The zero row takes a weight-2 word, which is not all ones. Such a knot is transparent to propagation.
- **l = 2: only y = 0 can fail, and it fails exactly when every m is even.** The words 00 and 11 are then the zero row
  and the mask row. With d = 1 (m = 6) the bit is forced to 1. For d ≥ 2 nothing is forced, but a knot with every m
  even passes a forced 0 on as a 1.
- **l = 1: y = 0 and y = mask fail.** With d = 1 (m = 7) the table is empty. With d = 2 (one odd and one even m) the
  allowed rows are 01 and 11, so the even block's bit is 1. With d ≥ 3 there are 6 or more of 2^d rows and no forced
  bit.
- **l = 0: the even rows except 0 and the mask.**
  - d = 1: empty.
  - d = 2: both odd gives an empty table; both even forces 11.
  - d = 3 with two odd (mask of weight 2): the rows left are the two that have the even block's bit at 1, so that bit
    is forced to 1.
  - d = 3 all even: 110, 101 and 011, with no forced bit.

Enumeration over every (l, d, mask) with l + d ≤ 8 agrees (`tables.log`). The forced value is always 1. Every table
with four or more places has at least six of its rows left and no forced bit. All four cases and all three emptiness
cases in menu.md are correct.

## The proof

- **BEYOND-EIGHT's first section reduces the question correctly.** The linear part of the local tables has one more
  equation than unknowns on the knot–block tree. It is solvable exactly when Σq = 1, and then uniquely. So the
  solutions (x, y) are in bijection with H. My count equality on 1,492,433 census pairs and 8,372 run pairs confirms
  this in the law.
- **The system is Berge-acyclic.**
  - On every instance I asserted four facts:
    - the knot–block incidence graph is a tree;
    - every link lies in exactly one block;
    - l + Σm = 8 at every knot;
    - parallel links stay in one block.
  - So each incidence bit lies in exactly one knot table and one block table, and each living letter in one knot table.
    The bipartite graph of variables and tables is a tree.
  - There are no self-links, since a payer is always later than the issuer.
  - Two tables share at most one bit, and only when they are adjacent.
- **GAC decides it, but the citation is imprecise.** For alpha-acyclic systems in general, GAC is not enough. Two
  tables on the same two bits, {00, 11} and {01, 10}, form an alpha-acyclic system that is GAC-consistent and has no
  solution. Beeri–Fagin–Maier–Yannakakis needs *pairwise* consistency. Here adjacent tables in the join tree (the
  incidence tree) share exactly one bit, so pairwise consistency is GAC on that bit, and the theorem applies.
  Equivalently, Freuder's tree theorem applies to the dual binary problem, with one variable per table and equality on
  the shared bit.
  - I also checked this constructively. Whenever GAC succeeds, a top-down choice of supports gives a solution that
    passes every table. That held on every instance, including networks the law cannot reach.
  - Suggested wording: "the constraint system is Berge-acyclic (adjacent tables share one bit), so generalised arc
    consistency is pairwise consistency on the join tree and implies a solution".
- **With two values, GAC is forcing propagation, and the study's code implements it.**
  - The knot step keeps the rows consistent with the fixed bits, fixes a bit when the kept rows agree on it, and fails
    when none are kept.
  - The block step fixes the last free bit, or fails when all are fixed with the wrong parity. It runs to a fixpoint.
  - "Unit propagation" is the SAT literature's word for clauses. Here it means propagation of fixed bits through whole
    tables; say so once.
- **"Linear time" holds.** l + d ≤ 8, so a knot table has at most 256 rows. A block can keep a count of free bits and a
  running parity. Each bit is fixed at most once. The study's fixpoint loop re-sweeps every table each pass, so it is
  not itself linear, but that does not affect correctness.
- **Knots whose letters are projected away cause no gap.** A letter lives in one table, so projecting it is exact.
  After projection, a knot with three or more living names imposes nothing. The cases with fewer names are listed
  above, and they include the knot steps the prose omits.
- **Synthetic stress of the theorem and of the study's code.** These use networks of the law's shape; the law is not
  called. GAC, the exact count, the build and the study's `propagation_rule` agree on all of them:
  - 798,323 one-step instances from reachable states, under spend-biased draws (`deep_*.json`);
  - 32,000 networks kept free of empty tables, not necessarily reachable (`relay_*.json`). 968 of them have knot steps
    in their propagation, and those are satisfiable and, in the batch I tested, reachable;
  - smaller sets (`random_nets*.py`, `forcing_runs.py`), including brute force over all incidence bits on 3,693 small
    networks.

## Prior work

- `track.py objects` was searched with menu, legal pair, permit, block tree, arc consistency, unit propagation,
  acyclic, forced bits, local tables, spent knot, missing table nonempty, eight-name law, which pairs are legal,
  constraint propagation tree, closed form menu and complete menu. None of the hits frames the menu as propagation.
- **[ODD-EXCEPTIONS-20261211-001](../../ODD-EXCEPTIONS-20261211-001/messages/proof.md)** is the closest record and
  should be cited.
  - Lines 3, 62 and 68 build the same block–incidence tree with one bit per incidence, a test at each holder and a
    parity test at each block.
  - They count missing words by two-entry messages on that tree, and they give "an existence test for any proposed
    two-input birth". Enumerating pairs gives "the complete menu in polynomial time".
  - So "legality is a polynomial function of the labelled block tree" is prior.
  - MENU-TREE adds the decision by forcing propagation in linear time, the explicit W0 cases (three emptiness cases,
    four forcing cases, knots with three or more names transparent), and the account of where the advisor's closed
    form fails.
  - Under the rule on known mathematics this is a citation to add, not a false novelty claim. "What it adds" already
    calls the object known.

## Smaller record points

- **The cross-check tests no illegal state.** `bench/xcheck.py`'s docstring says "including illegal ones", but its own
  output (rerun: `xcheck_rerun.log`) is "3874 states after a payment, 0 with an empty table". Every pair through three
  payments is legal; my census shows all 2,880 pairs through four payments are legal. menu.md does not claim illegal
  states there. The docstring should be fixed.
- **"Every pair of every state" means one representative pair per pair of knots**, as the scaffold line says. The
  representative check above supports it.
- **Timing of the exploratory rule.** `preregistration.md` and `bench/menu_tree.py` (where `propagation_rule` was added)
  were both last written at 03:08:30Z, and the first R5 output is at 03:08:38Z. That is consistent with "frozen after
  the stop and before its run". The deviation (02:54Z) precedes the main tape outputs (03:05Z on).
- **No CORRECTIONS.md entry is needed now.** The study is uncommitted. If menu.md is published as it stands, the
  missing knot step would need one.

## Fixes for the study

1. **Narrowing.**
   - Add the knot step to the prose: knots pass forcing on, and a knot table can be where the contradiction lies.
   - Give the seed-105 case (77 payments, pair (113, 465)), the hand-built 14-payment history, or both.
   - Say that the 16 runs and the census never needed more than one block step, so they do not tell the full
     propagation from "no empty table and no block all of whose incidences are forced". Say that 23 pairs on a new
     KEEP-LINKS seed do.
2. **Narrowing.** Replace the citation sentence with the Berge-acyclic wording above.
3. **Narrowing (prior work).** Cite ODD-EXCEPTIONS as the polynomial-time menu on the same tree, and say what MENU-TREE
   adds.
4. **Not a block.**
   - State that the 118 misses come from 14 obstructions, and that the four cases split 85/32/1 among them, with
     "two names, one block" absent.
   - Fix xcheck's docstring.
   - Say once what "unit propagation" means here.

## Files (all under `referee-R1/`)

**Code.** `code/reflib.py` holds the law wrappers, tables, exact count, GAC, the build and the advisor rules written
from the preregistration text. The scripts:

| Script | What it does |
| --- | --- |
| `census.py` | census through D payments, sharded, law tables reset between subtrees |
| `runs.py` | `rep`: the study's tapes and sample; `full`: every candidate pair; draws keep, knotpair, small, block |
| `cases.py` | forcing cases behind each illegal-by-propagation pair on the tapes |
| `explain.py`, `explain_deep.py` | traces of individual contradictions |
| `handbuilt.py` | the hand-built history |
| `representatives.py` | the one-name-per-knot scaffold check |
| `smoke.py` | the tables, and sum-product against brute force |
| `deep_search.py`, `deep_search2.py`, `relay_search.py`, `relay_reach.py`, `forcing_runs.py`, `random_nets*.py` | synthetic searches |
| `aggregate.py` | sums the outputs |

**Logs.**

- `tables.log`, `handbuilt.log`, `deep_natural_example.log`
- `reps_summary.log`, `cases_summary.log`, `full_runs_summary.log`, `synthetic_and_census6_summary.log`
- `representatives.log`, `xcheck_rerun.log`
- `census4.json`, `census5.json`
- `out/*.json`: the raw outputs, with every history of the new runs

**Caps.** Every run used `systemd-run --user --scope -p MemoryMax=8G` or less. No single process ran over about 7
minutes. Nothing was left unrun that this report counts.
