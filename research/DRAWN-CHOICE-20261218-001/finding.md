# A choice the law draws survives complete replacement, in one supplied case

**One payment the law draws at one state still changes a paid reading after every name alive at the choice has been spent, and no renaming the state allows removes the difference.** Just after the four-payment copy of the four intact issues U, P, Q, R, the 88 descendants are one part, and every pair in it has chance 1/17,052 under the frozen weighting. Pay a companion of U with a companion of P (branch 1), or a companion of U with a companion of Q (branch 2). Then spend all 92 names alive in that part just after the choice by a supplied schedule: the across copy of each output, then doubles inside every other group. After this, the reader pays on two of the four newest outputs in branch 1 (Q's and R's) and on one in branch 2 (R's). Every bijection of the four outputs keeps this count. The two final tables also have different parts and different numbers of missing words. Every registered prediction held. The result rests on two supplied across copies: if the transfer before the choice is made with the within copy instead, no paid verdict differs. It also rests on a spending that draws no erasing pair: one further drawn payment, a companion of R with a name of R's own output, makes the two branches renamings of each other. Three hand claims of the advisor failed on the exact state and a fourth was narrowed; all are corrected below. Evidence: exact computation by the author, with short proofs; upheld by an independent referee (see "After the referee"). [Preregistration](preregistration.md) · [Code](bench/run.py) · [Results](bench/out/run.json.gz) · [Step 1](bench/out/claims.json)

## The question and the stop

G19 asks what growth can discover about itself. Its Memory sub-goal (B508) asks for an effect that survives the replacement of everything that carried it. FOUR-RECEIVERS-20261216-001 kept a restriction through the spending of every receiving name. But all its schedules were supplied, and its two histories were one set of independent payments made in two orders, so no earlier choice was carried. Here the earlier choice is one the law draws. The stop is the ticket's. Either a paid verdict differs between the two branches after every renaming the state allows (memory of a drawn choice, a finite case of B508), or the two branches coincide up to renaming (pause G19 on supplied schedules).

## Definitions

The full definitions are in the [preregistration](preregistration.md#words-and-definitions). In short:

- **An issue** is, as in the records, the six fresh names one payment issues. **An issue's descendants** are the names issued from its names, directly or through later payments.
- **The law** is the exact missing-word update (`bench/words.py`, a byte-for-byte copy of `COMBINE-AGAIN-20261215-001/words.py`).
- **The frozen weighting**: draw an eligible first name uniformly, then a legal partner uniformly. A pair i, j has chance (1/e)(1/d_i + 1/d_j), and every living name competes.
- **S** is the state at the choice: the seed, the first test's 80 payments to the collected cut, then the frozen transfer (16 payments). It has 392 names.
- **The four groups of each issue's descendants:** the untouched five of A ("A5"), the untouched five of B ("B5"), the third new issue C, and the output D.
- **The lists** are the sign lists of the totals over each issue's descendants. At S they are 0000, 0011, 0101, 0110, 1001, 1010.
- **A branch** is one continuation of S.
- **The reader** is the four-payment odd test. On an intact six it completes exactly when the six admits an odd word (refereed).

## Step 1: the advisor's hand claims, on the exact state

From `bench/out/claims.json` (138 s, 3.0 GB). Each of the 3,828 pairs of the part was paid once, and its legality was checked three ways.

| Claim (FOUR-RECEIVERS `advisor_close_answer.md`, A.1; also the hivemind standing fact of 2026-12-18) | Exact result | Verdict |
|---|---|---|
| The 88 descendants form one complete part, and every pair costs 1/17,052 | Holds. One part of 88 among 392 names, each name with 87 partners, a separate factor. All 3,828 pairs are legal at 1/17,052 | holds |
| All 924 pairs inside one issue's descendants keep the six lists | Only 540 do. In the other 384, a companion is paired with a name of its own issue's output, and only the lists with that issue odd remain (for U: 1001, 1010). Proof: both letters flip, so (κ, d) = (0, 0) would have to go to (1, 1), which the copy never allows | **fails** |
| 484 pairs across Q and R keep the six; 484 across U and P keep 0101, 0110, 1001, 1010; 1,936 across U or P with Q or R force σ_P = 0 or σ_U = 0 | Holds | holds |
| A pair across issues i and j keeps the lists s for which s + e_i + e_j is also a list, for every kind of payer | Holds for all 2,904 pairs across issues, and for all sixteen kinds of payer pair | holds |
| The only symmetries exchange U with P and Q with R | Narrowed: see the next paragraph | **narrowed** |
| The first free draw changes the lists with chance 2,420/17,052 | 2,804/17,052 = 701/4,263, under the frozen weighting | **fails** |

**The renamings S allows.** A transposition of two descendants keeps the table exactly when both lie in one of the sixteen groups. This holds for all 200 pairs inside a group and for none of the 3,628 across groups. So every renaming carries groups onto groups. An exhaustive search over the size-keeping permutations of the groups that keep the 5,376 parity vectors finds **128**. They are generated by three kinds of exchange:

- A5 with B5 inside each issue;
- U's descendants with P's, and Q's with R's;
- **U's output with P's output, alone.**

The third holds because, on U and P, the table says only that at most one of κ_U, d_U, κ_P, d_P is odd. Two consequences:

- The issue a name came from is a fact of the record, not of the table. A pair of a U companion with a name of P's output is a renaming of a companion paired with a name of its own issue's output.
- "The lists a pair keeps" is bookkeeping, not a renaming invariant. The intrinsic classes are the 33 renaming classes of pairs of groups (the literature's orbits).

The action on the four outputs is the four-element group of the exchanges U ↔ P and Q ↔ R.

## The frozen design, and deviations

Frozen at 2026-12-18T15:10:50Z (`bench/out/FROZEN.txt`; the hashes still match). The advisor was consulted once before the freeze ([question](advisor_freeze_question.md), [answer](advisor_freeze_answer.md)), and what I adopted is listed in the preregistration.

- **Branch 1** pays (490, 514), the first name of U's A5 with the first of P's A5. **Branch 2** pays (490, 538), with the first of Q's A5 instead.
  - Both are legal at S. Each has chance 1/17,052 under the frozen weighting and 1/7,172 under a weighting uniform over legal pairs.
  - They lie in different renaming classes. Branch 1's class has 100 pairs, so the frozen draw lands in it with chance 100/17,052. Branch 2's class has 400 pairs (400/17,052).
- **Spending (supplied).** First the across copy of every intact output, in the order U, P, Q, R. Then doubles inside every other group alive just after the choice, in the order U, P, Q, R, then A5, B5, C, with the choice's own six (Z) last. An odd last name pays with the first name of its group's first double.
  - Each branch has 53 payments. Every payment has both payers among one group's descendants.
  - The exterior's 304 names are left unspent (declared). They lie in separate parts, and no payment joins parts. The code checks that the exterior is the same diagram node as at S.
- **Readings.** On a fresh copy each: the reader on each newest output (the output of a copy made in the spending). The five-payment test as a second reader. On one copy of branch 1: Q then R, and R then Q.
- **Comparison** (`run.py`, `compare`). There are three outcomes:
  - **differs**: no renaming of the outputs carries one branch's verdicts onto the other's;
  - **coincides**: verdicts, reader prices, parts and missing-word counts all match, and so do the tables just after the drawn payments, through an explicit bijection of groups;
  - **neither**: none of the above.

**Deviations after the freeze.** No frozen file was changed. Three things were added:

1. `bench/swap_check.py` (`bench/out/swap_check.json`). Just after the drawn payment in UU, QQ, UP and UQ, a transposition keeps the table exactly inside the 17 groups. So "no bijection of groups" means no renaming of the table at all.
2. `bench/iso.py`, a faster isomorphism search, used only as a cross-check. It agreed on the four comparisons it finished (UP-image/UP, UR/UQ, UP/UQ, UP2/UQ2) and was stopped at its time limit on UU/QQ, where the frozen search had finished. No result uses it.
3. Copies of the advisor's question and answer, saved in this folder.

## Results

All numbers are exact (`bench/out/case_*.json`, merged in `bench/out/run.json.gz`, compressed at the close).

### The two branches

| | Branch 1, (490, 514): U with P | Branch 2, (490, 538): U with Q |
|---|---|---|
| Descendant parts just after the choice | 44, 36, 6, 6 | 58, 16, 6, 6, 6 |
| Lists the outputs allow just after | 0000, 0001, 0010 | 0000, 0001 |
| Spending | 53 payments, all legal, named price 6.1452 × 10⁻²¹⁷ | 53, all legal, 4.3569 × 10⁻²¹³ |
| The 92 names alive at the choice, all spent | yes | yes |
| Exterior unchanged | yes | yes |
| Totals over each issue's descendants, literally | 0101, 0110, 1001, 1010 (shift 0011 of the four lists kept) | 0101, 0110, 1100, 1111 (shift 0101 of 0000, 0011, 1001, 1010) |
| Lists the four newest outputs allow (609–614, 633–638, 657–662, 681–686) | 0000, 0001, 0010 | 0000, 0001 |
| Reader on U's, P's, Q's, R's newest output | refused, refused, **pays, pays** | refused, refused, refused, **pays** |
| Chance of each paying reader, named | Q and R: 1/2,453,699,175,464,275,200 each | R: 1/6,898,426,611,101,625,600 |
| The refusal | at the fourth payment, (614, 915) for U's, 11 against 5 partners | the same shape for U's, P's and Q's |
| Five-payment test | the same verdicts (refused at its fifth payment) | the same verdicts |
| Q then R, and R then Q, on one copy | each refused at its last trial (payment 8) | — |
| Descendant parts after the spending | 124, 100, 16, 16, 6 × 8 | 162, 40, 16, 16, 16, 6 × 9 |
| Missing words on the descendants at one exterior | 3.3152 × 10⁸⁵ | 2.1981 × 10⁸⁵ |

### The comparisons

| Comparison | Paying readers | Outcome | Prediction |
|---|---|---|---|
| **Branch 1 against branch 2** | 2 against 1 | **differs**; every table invariant differs too | differs: **held** |
| UP2 (501, 525) against UQ2 (501, 549): a second pair of each list class | 2 against 1 | differs | held |
| UP-reverse against UQ-reverse: the spending in reverse order | 2 against 1 | differs; verdicts, lists and parts as in branches 1 and 2 | held |
| UP-image (496, 514) against branch 1 | 2 and 2 | coincides | held |
| UR (490, 562) against branch 2 | 1 and 1 | coincides under the exchange of Q with R; Q's newest output pays in UR | held |
| UP-within against UQ-within: the spending's copies made with the within choice | 4 and 4 | neither. The newest outputs allow all sixteen lists in both. The prices still differ: U's and P's readers at 1/4,462,504,443,936,000 against Q's and R's at 4.08 × 10⁻¹⁹ in one branch; three at the first price and R's at 1.45 × 10⁻¹⁹ in the other | held |
| UU (490, 501) against QQ (538, 549): a pair inside one issue's descendants | 4 and 4 | neither. Verdicts, prices, parts and missing-word counts are all equal, just after and after the spending. But no bijection of groups carries one table just after onto the other, and by the swap check no renaming does | held (the advisor's reason, that the counts differ, **failed**) |
| UU against none (no payment at the choice) | 4 and 4 | neither | held |
| wT-UP (491, 515) against wT-UQ (491, 539): the transfer made with the within copy | 4 and 4 | neither. The outputs allow all sixteen lists before and after; the totals keep the branch's lists | held (no paid difference) |
| UP-R against UQ-R: branches 1 and 2, then the drawn payment (562, 579) | 0 and 0 | **coincides**, with an explicit bijection of groups just after the two payments. The second payment's own chance differs: 1/8,514 against 1/11,286 | held |

In every case made from the across transfer, U's and P's newest outputs get the same verdict, as the exchange of the two outputs alone requires.

### Predictions

| # | Prediction | Result |
|---|---|---|
| 1 | Every spending payment legal; the 92 names spent | held (53 and 53) |
| 2 | Totals 0101, 0110, 1001, 1010 and 0101, 0110, 1100, 1111 | held exactly, with the predicted shifts |
| 3 | Q's newest output reads odd in branch 1, refused in branch 2 | held |
| 4 | Newest outputs allow 0000, 0001, 0010 and 0000, 0001 | held |
| 5 | Verdict vectors as stated; differs; 2 against 1 | held |
| 6 | Q then R and R then Q refused at the last trial in branch 1 | held |
| 7 | Final parts differ | held |
| 8 | Five-payment test agrees | held |
| 9 | UU and QQ give equal verdicts | held |
| 10 | wT: no paid difference | held |
| 11 | UP-R and UQ-R coincide | held |
| Stop | differs for branch 1 against branch 2 | **held** (odds were 0.8 at the FOUR-RECEIVERS close, 0.93 before the freeze, mine 0.9) |

## The stop verdict

**Memory of a drawn choice, a finite case of B508.** At one state the law can draw either of two legal pairs, and no renaming of that state joins them. After every name alive in the part at the choice is spent, the branches still differ in a paid verdict under every renaming the state allows: two newest outputs read odd against one. The difference is also in the chances, since the paying readers' prices differ, and in the tables.

## What rests on the drawn choice, and what on the supplied parts

- **On the drawn choice:**
  - which outputs are fixed even. Paying a companion of an issue fixes that issue's output even, so U's and P's are fixed in branch 1, and U's and Q's in branch 2.
  - in branch 2 only, P's output as well. The pair across U and Q, together with the old restriction, forces σ_P = 0. That third fixed output is what makes the count differ.
- **On the preparation** (the 80 payments to the cut, supplied): the old restriction "U and P never odd together". Without it the six lists would not single out U and P, and the two classes of pairs would not differ under renaming. The second history is the first with P and Q exchanged, a renaming only, so the preparation was not varied.
- **On the transfer's across copy** (supplied): the newest outputs carrying the fixed signs at all. With the within copy there (wT), no output is fixed by the choice, and no paid verdict differs.
- **On the spending's across copy** (supplied): the paid verdicts. With the within copy, all four newest outputs read odd in both branches, and only the prices still differ.
- **On the spending drawing no erasing pair:** one further drawn payment, a companion of R with a name of R's output (one of 96 such legal pairs in branch 2; branch 1's erasing class has 384), makes the two branches renamings of each other.
- **Not on** the spending order (reverse order gives the same results), the reader (the five-payment test agrees), the particular pair within a list class (UP2, UQ2), or the weighting for the verdicts. Verdicts depend only on legality, and both branches have positive chance under either weighting tried.

The proofs are short. Lemma 3 of FOUR-RECEIVERS `turnover.md`, with the groups as blocks, carries the groups' parity vectors through every spending payment, provided no class becomes empty, which the computation confirms. Lemma 4 and Theorem 5 then give the newest outputs: the lower set of the lists the old outputs allow.

## Scaffolds

| Scaffold | Tested by | Is the result about the model or the scaffold? |
|---|---|---|
| The preparation (seed to cut) | not varied (not cheap; the second history is only a renaming) | about this preparation |
| The transfer's across copy, made before the choice | wT: the paid verdict's difference disappears (prices, tables and a chance naming nothing still differ) | **about the scaffold**: needed for the paid verdict |
| The two outcomes compared | UP2, UQ2, UP-image, UR | about the law: holds for any pair of the two classes tried |
| The spending rule (its copies) | UP-within, UQ-within: no verdict difference, prices still differ | **about the scaffold** for the paid verdict |
| The spending order | UP-reverse, UQ-reverse: unchanged | about the model (commutation) |
| A spending free of erasing pairs | UP-R, UQ-R: one further drawn payment erases the difference | **about the scaffold**: the memory lasts only while no such pair is drawn |
| The exterior left unspent | proof (parts never join) and a check (same node) | not a scaffold of the result |
| The reader | the five-payment test agrees | about the model |
| The weighting | verdicts depend only on legality; positive chance under both weightings tried | about the model for verdicts; prices are about the frozen weighting |
| Z counted with the second payer's issue | bookkeeping for the totals only; renamings do not follow totals | not used by any verdict |

## What it means for G19 (B508), in plain words

The law can draw either of two moves at one moment, and the record of that choice can outlast every name that took part in it. Here it outlasts all 92 names alive at the choice. A paid reading made afterwards still tells the two choices apart, however the names are relabelled. That is the first case of B508 in which the earlier choice is drawn by the law and is not a reordering of independent payments.

The case is narrow. The memory needs:

- an old restriction from a supplied preparation;
- the across copy, made both before and after the choice;
- a spending that never draws one of the erasing pairs.

One further drawn payment of the wrong kind wipes the record out (the first free draw after the choice does so with chance 64/1,419 in branch 1 and 16/1,881 in branch 2, the referee's computation); its lifetime under free growth was not computed. Its lifetime is the question the advisor's direction 2 (free continuation) would answer.

## Intuitions (not evidence)

- **A label that only shrinks.** A payment inside one group's descendants keeps the set of parity vectors over the groups (Lemma 3), as a local move keeps a conserved charge. A payment across groups i and j keeps only the vectors v for which v + e_i + e_j is also allowed. So the set can only shrink, and two branches can only forget by being cut down to sets that a renaming joins. The cheapest test is in UP-R and UQ-R.
- **Forgetting as meeting.** Two branches run under one weighting forget their difference once they reach states that a renaming joins. In the literature's word, the memory's lifetime is a coupling time. Its cheapest measurement: at each branch state, the total chance under the frozen weighting of the legal pairs after which the two branches coincide up to renaming. The 96 pairs of an R companion with a name of R's output are one such class.

## Publication hold

Nothing here bears on SAT, factoring or cryptography.

## For the orchestrator

- **Corrections to log** (I may not write outside this folder):
  - The advisor's hand claims "924 inside a lineage … keep all six lists" and "the first free draw changes the lists with chance 2,420/17,052" fail. The values are 540 of 924, and 2,804/17,052 = 701/4,263 under the frozen weighting.
  - "The only symmetries exchange U with P and Q with R" is narrowed: there are 128 group-level renamings, including the exchange of U's output with P's alone.
  - These claims appear in FOUR-RECEIVERS `advisor_close_answer.md` (A.1) and in the hivemind standing fact of 2026-12-18 (`docs/ADVISOR_HIVEMIND.md`, around line 36), both marked unverified.
  - The pre-freeze advisor answer's claim that the UU and QQ missing-word counts differ also failed: the counts are equal, but the tables are not renamings of each other.
  - My verdict: Narrowing, not a block. Nothing in the theory under test rested on these values.
- The advisor's entry for this consultation was committed by its worker. The caller's check (above: one claim failed) is not yet added to the hivemind.
- `bench/out/run.json` (15 MB) embeds every case file; it was compressed to `run.json.gz` at the close.
- The independent check has run (see "After the referee"). The parts of 36 and 44 and similar splits are computed, not proved.

## Files, compute and reproduction

- Step 1: `bench/check_claims.py` → `bench/out/claims.json` (138 s, 3.0 GB).
- Cases: `bench/run.py --case <name>`, one process each under `systemd-run --user --scope -q -p MemoryMax=8G`. Each took 3–49 s; the largest peak was 6.2 GB (wT-UP).
- Merge: `bench/run.py --merge` → `bench/out/run.json` (1,332 s, almost all of it the frozen group-isomorphism search on UU against QQ).
- Added checks: `bench/swap_check.py` → `bench/out/swap_check.json`; `bench/iso.py` (cross-check only).
- Code reused, copied and never imported from FOUR-RECEIVERS: `bench/words.py` (the law), and `bench/state.py` (from `prepare.py` and `turnover.py`, with their hashes in its docstring). `entrance_check.py` was never imported or run.

```sh
B=research/DRAWN-CHOICE-20261218-001/bench
for c in $(.venv/bin/python -B $B/run.py --list); do
  systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B $B/run.py --case $c; done
systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B $B/run.py --merge
```

## After the referee

[Referee report](referee-R1/report.md): **upheld, no Block.** With its own code (importing only the law `words.py`,
checked against literal tables on 23 states) the referee reproduced every number of claims 1, 3 and 4 and every control of
claim 2 (15 cases, every compared field equal to the author's files): 540 of 924, 2,804/17,052 = 701/4,263, 128 group-level
renamings, equal word counts for the UU and QQ cases. The freeze hashes match, and the exterior factor is the same in every
case. The text above has been revised to take in the points below; where it still differs, this section holds.

- **The within copies remove only the paid verdict.** In wT, and between the two branches under the within copy in the
  spending, the readers' prices and the tables still differ, and so does a chance that names nothing: under the frozen
  weighting the chance that the first drawn name lies in the largest part is 31/152 against 81/304 (7/30 against 19/60 in
  wT).
- **The memory's lifetime under free growth was not computed.** The first free draw after the choice erases the
  difference with chance 64/1,419 in branch 1 (384 pairs, 192 of which change no lineage list) and 16/1,881 in branch 2
  (the 96 pairs of R); under any coupling the two continuations coincide after one more draw with chance at most 16/1,881.
- **Prior work.** KEEP-TRIPLES-20261215-001 ([answers/turnover.md](../KEEP-TRIPLES-20261215-001/answers/turnover.md))
  already had this shape on prescribed histories: lists {00, 10, 01} against {00, 01} surviving complete replacement and
  erased by one common use. What is new here: the two histories are two outcomes of one draw at one state (each legal,
  each of chance 1/17,052 under the frozen weighting), spent by one written rule.
- **What is supplied.** The state at the choice is supplied, and the study picked which two outcome classes to compare;
  the spending is chosen to carry the relation that holds the difference, and its price differs by a factor of 7,090
  between the branches. The test does not depend on the reading of "renaming": the tables are not renamings of each other
  before or after the spending, whether names, groups, or names with complements are renamed.

## After the closing advice

The advisor (Opus 5.5 at max effort, standing in for Fable 5.2; [question](advisor_close_question.md),
[answer](advisor_close_answer.md)) read the referee's classes of the next draw and proposed, by hand, that just after the
choice some draws erase the difference and others **fix** it: a fixing draw fixes R's output (or R's companions) even,
leaves the lineage lists unchanged, and after it no erasing pair is legal. In branch 2 it counts 792 fixing pairs against
96 erasing ones (seven classes read in `referee-R1/out/erase.json`); in branch 1, 292 against 384 (256 read, 36 not). So the
first draw that changes anything would erase with chance about 0.11 in branch 2 and 0.57 in branch 1. This is an open
prediction, not a result; the memory's lifetime under free draws is the next study. It also warned that part shares behave
like the literature's Pólya urn, so "the two laws differ" comes cheap, and memory has to be judged on a paid reading or on
the lineage relation. Its other checks: branch 1's 384 erasing pairs fall in 12 classes, 192 of which change no list, so
the preregistration's "keep only σ_R = 1" is not the test for erasing (`preregistration.md` 153; the referee's
`report.md` 132–134); "the law can choose" now reads "can draw" (the owner's "nothing chooses").
