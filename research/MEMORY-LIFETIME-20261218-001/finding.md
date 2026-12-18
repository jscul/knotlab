# Under free draws the memory of a drawn choice is not fixed: its paid trace ends within a few draws, and every fixed state can still be joined

**Result.** Growth goes on freely from the two branches of DRAWN-CHOICE-20261218-001 under the frozen weighting, the exterior
included. Three things were found.

1. **Exact labels of the next draw.** Every legal next draw was labelled by the law. The advisor's counts hold:
   - branch 1: 384 erasing pairs (64/1,419) against 292 fixing pairs;
   - branch 2: 96 erasing (16/1,881) against 792 fixing.

   Every erasing and every fixing draw leaves only **parity parts**, and every neutral draw keeps a guard.
2. **Fixing does not fix the table.** A fixing draw makes every erasing pair illegal, but it does not fix the difference for
   good. Each of the 4 distinct fixed states of branch 1 and each of the 8 of branch 2 can be carried by at most six more
   draws to tables that are renamings of each other: 32 of 32 pairs, replayed by names with the law. In 32 free
   continuations per branch pair (16 per branch, 2,000 draws each), the same holds for 141 of the 146 tested pairs of
   states the law itself settled; the referee joined the other 5 too (8 to 10 draws on one side), so 146 of 146.
3. **The paid trace ends fast, as the readers are lost.** The paid difference (two outputs that admit an odd word in branch 1, one in branch 2) ends
   in all 32 runs, after a mean of 14.9 and 17.9 draws (3.75 and 3.56 descendant draws). By then about 86 of the 92 names
   alive at the choice are still living (at least 69 in every run), so the trace ends long before those names are
   replaced, and it never returns (proved). In 14 of the 32 runs the last paying output was spent, not refused, and when
   the reading ends the two tables are still not renamings.

The lineage lists and the co-presence relation keep their branch's shape to the horizon in 11 and 13 of 16 runs. But they
read the record's labels, not the table: every replayed joining ends with renamed tables whose lists still differ.

**Stop:** the ticket's second clause, read as reachability only: **not fixed**. No fixed pair that no renaming joins was found,
so the positive answer fails for every state tested. The laws of the starting parts' shares never coincide (they follow the
literature's Pólya urn, checked draw by draw; a record label); for the table itself the only evidence is the referee's
sample at 2,000 draws. Joinability says what can happen, not what does.

Evidence: exact computation by names with the law, a proof for each move rule used, and samples under a declared weighting
(seeds stated). Upheld by an independent referee with three narrowings (see "After the referee").
[Preregistration](preregistration.md) · [Advisor before the freeze](advisor_freeze_answer.md) · [Code](bench/) ·
[Analysis](bench/out/analysis.json)

## The question and the stop

DRAWN-CHOICE-20261218-001 drew two outcomes of one free payment at the state S just after the transfer of the four sixes U, P, Q, R:
- **branch 1** pays (490, 514), a companion of U with one of P;
- **branch 2** pays (490, 538), a companion of U with one of Q.

A written spending of every name alive at the choice left a paid difference, and one further drawn payment of an erasing
class made the two branches renamings of each other. Here growth continues freely: a uniformly drawn eligible first name,
then a uniformly drawn legal partner, every living name competing. The ticket's stop has two clauses:
- a fixed pair of states that no renaming joins, with its chance (**the memory lasts**);
- or every fixed pair still joinable (**the memory is erased under free draws**).

## Definitions

The full definitions are in the [preregistration](preregistration.md#words-and-definitions). In short:

- **The law and the weighting.** The law is `bench/words.py`, a byte-for-byte copy of `COMBINE-AGAIN-20261215-001/words.py`.
  `bench/state.py` is copied from DRAWN-CHOICE. The frozen weighting gives pair i, j the chance (1/e)(1/d_i + 1/d_j).
- **The four sixes.** U, P, Q, R are the four intact sixes of the collected cut, each the six fresh names of one payment
  (the records call such a six an issue); their **descendants** are the four **lineages**. A new six counts with its second payer's lineage.
- **Parts and classes.**
  - **Part**: names joined by legal pairs. Parts never join. The table is held as one diagram per part, and an exact count
    checks that the parts multiply back.
  - **Class**: a transposition class. Each part is read in an exact **type form**: each class word is all zeros, all ones,
    mixed even or mixed odd.
  - **Renamings**: two tables are renamings exactly when their parts pair off, each pair by a size-keeping class bijection
    that carries type vectors onto type vectors.
- **Parity parts and guards.**
  - **Parity part**: every class of two or more names mixed, single names free, total parity fixed. It is determined, up to
    renaming, by its class sizes and that parity.
  - **Guard**: a condition that lets a class be constant, or an output odd, only together with another class's sign (the
    word of FOUR-RECEIVERS `turnover.md`, Lemma 4).
  - **Settled**: every descendant part is a parity part.
- **Labels of a draw.**
  - **Erasing**: the table after it is a renaming of a table after some one draw of the other branch.
  - **Fixing**: not erasing, and the state after it is settled. **Neutral**: anything else.
  - A **fixed state** is a state just after a fixing draw.
  - **Joinable**: some continuations of the two, with equal numbers of descendant draws and the exterior coupled, reach tables
    that are renamings of each other.
- **Readings.**
  - **The paid reading**: the four-payment reader on each of the four outputs of the transfer while intact. It pays exactly
    when the six admits an odd word (refereed). It was run for named prices every 100 draws and agreed every time.
  - **The lineage lists**: the parity lists of the lineages' totals, and their **shape** up to translation and renaming of
    lineages. Branch 1 starts with two odd pairs (`0000,0011,1100,1111`); branch 2 with an even triple beside a fixed lineage
    (`0000,0011,0101,0110`). One pair beside two fixed lineages is `0000,0011`.
  - **The co-presence relation**: which pairs of lineages have descendants in one part (a new six descends from both payers).
  - **Starting parts**: each descendant part present just after the choice, together with every part later split from it.

## Step 1: every class of the next draw, labelled by the law

From `bench/out/step1.json` (137 s, 5.1 GB): every legal next draw from each branch state, one per pair of classes, the
exterior included.

| | Branch 1 (490, 514) | Branch 2 (490, 538) |
|---|---|---|
| Descendant parts just after the choice | 44, 36, 6, 6 | 58, 16, 6, 6, 6 |
| Classes of the next draw (among descendants) | 276 (66) | 285 (75) |
| Erasing | 12 classes, 384 pairs, **64/1,419** | 3 classes, 96 pairs, **16/1,881** |
| Fixing | 10 classes, 292 pairs, 146/4,257 | 28 classes, 792 pairs, 4/57 |
| Neutral among descendants | 44 classes, 930 pairs, 217/1,419 | 44 classes, 930 pairs, 289/1,881 |
| Exterior (all neutral; none erases) | 3,344 pairs, 76/99 | the same |
| Erasing share of the first decisive draw | 96/169 ≈ 0.568 | 4/37 ≈ 0.108 |

- **The advisor's counts hold.** There are 292 fixing against 384 erasing pairs in branch 1, and 792 against 96 in branch 2.
  So the first draw that changes anything erases with chance 0.568 and 0.108 (the advisor's hand values were about 0.57 and
  0.11). The referee's erasing chances are reproduced.
- **Its "after it no erasing pair is legal" holds for those pairs.** After every fixing draw, every still-living pair of the
  branch's erasing classes lies across two parts, so it is refused (`bench/out/fixcheck.json`).
- **Every erasing and every fixing outcome is settled; no neutral outcome is.** The settled parts all have even total. Each
  neutral outcome keeps a guard: in branch 1 in the part of Q's and R's descendants, in branch 2 R's guard inside the part
  of U, Q and R. The draws inside one class lie outside the parity-vector form (the referee's `form: False`); they were
  decided by names in the type form, and all are neutral.
- **Why there are two decisive kinds (proof from the law).** A payment keeps a word only when it was missing for both
  fillings of the payers. Write R's factor as Lemma 4 does: (κ, d) = (0, 0) at σ = 0, and (1, 0) or (0, 1) at σ = 1, where
  κ is the companions' total and d the output's sign.
  - *Fixing.* An R companion paid with a name from another lineage in the same part must satisfy the guard both at κ and at
    κ + 1. Only d = 0 does, so R's output is fixed even.
  - *Erasing.* An R companion paid with a name of R's own output flips κ and d together. Only (1, 0) ↔ (0, 1) survives, so
    σ_R = 1 is fixed.
  - *Erasing classes that change no list.* In branch 1, a Q companion paid with a name of R's output fixes d_Q = 0 and
    κ_R = 0 at once. That table is a renaming of the same end.

## Step 2: fixed states are still joinable

**A draw in a parity part (proof from the law).** Let the part have class sizes S and total parity c; pay x and y, issuing Z.
A word (s, z) is missing after the payment exactly when z is mixed and (s, p) was missing for both fillings p of parity
1 + parity(z).

- *x and y in different classes g and h.* Each payer takes both values over the two fillings, so what is left of g must be
  mixed for both:
  - a class of 1 name goes;
  - a class of 2 names is impossible, so the pair is refused;
  - a class of 3 or more names leaves a mixed remainder.

  The parity of (s, p) is parity(s) + 1 + parity(z) = c. So the result is a parity part with classes g − 1, h − 1 and the
  new six, total c + 1. A class left with two names has only the words 01 and 10, so it splits off as a part of two with
  parity one.
- *x and y in one class g of n names.* If parity(z) = 0 the fillings are 01 and 10, and (s_g, p) is mixed whatever s_g is.
  If parity(z) = 1 they are 00 and 11, and s_g must be mixed. So s_g may be constant exactly when Z is even: a guard. There
  are three exceptions:
  - the part is one class and neither constant word on n − 2 names has parity c + 1: then the classes are n − 2 and 6, at
    total c + 1;
  - n = 3: s_g is one free name and Z can only be even, so Z splits off as a mixed even six;
  - n = 2: the result is a mixed even six.

These rules agree with the law on 39 distinct moves from two fixed states (`bench/out/pure_validate.json`) and with every
replayed joining below. On the advisor's check, a part made only of an even number of free single names, with odd total,
is the same table as one mixed odd class; the search's canonical form now identifies the two. One legal move is left out of
the search: a draw inside a part that is a single class of three. It leaves a name with no partner. Leaving a move out can
only miss a joining, never create a false one.

**The search and its replay.** The search is breadth-first over these moves, inside the descendants only, with the exterior
untouched (`bench/pure.py`, `bench/out/pure_search.json`, 2 s).
- Each of the 4 distinct fixed states of branch 1 joins each of the 8 of branch 2 within 6 further draws each.
- It takes 3 draws for the three pairs in which both fixing draws took a name of an output.
- All 32 joinings were replayed by names, and every pair of final tables is a renaming by the exact test
  (`bench/out/pure_replay.json`).
- At both ends of all 32, the lineage lists still have their branch's shape.

**Example.** Branch 1 fixed by a Q companion with an R companion; branch 2 fixed by a U companion with an R companion.
- Branch 1 takes one of its two parity parts (classes 4, 4, 5, 5, 6, 6, 6) through six draws across classes into the
  shape of branch 2's big part (4, 4, 4, 4, 5, 5, 6, 6, 6, 6, 6), shedding two parts of two.
- Branch 2 takes P's companion part (5, 5, 6) through six draws into the shape 4, 4, 5, 5, 6, 6, 6, also shedding two
  parts of two.

Under the frozen weighting, a six-draw route has chance up to 8.2 × 10⁻¹² in branch 1, and 4.5 × 10⁻¹³ to 1.65 × 10⁻¹² in
branch 2 (corrected by the referee). The three-draw routes have chance up to 2.7 × 10⁻⁶.

**A theorem (from the update).** A word kept by a payment was missing before for every filling of the payers. So the words
shown on names that a payment does not take only shrink, and an intact output that admits no odd word never admits one
again. `cont.py` asserted this at every reading of all 48 runs, and it never failed.

## The frozen design, and deviations

Frozen at 2026-12-18T18:16:52Z (`bench/out/FROZEN.txt`). The advisor was consulted once before the freeze (Opus 5.5 at max
effort, standing in for Fable 5.2). What was adopted is listed in the [preregistration](preregistration.md#advisor-consultation):
- a cut-flag bug in the search;
- merged single names;
- the shrink theorem asserted in the code;
- "not fixed" in place of "erased";
- a within-branch control;
- the starting-part test in law;
- the list shapes recorded at both ends of every joining.

**Design.**
- 16 continuations per branch, seeds 1 to 16, frozen weighting, exterior included; horizon 2,000 draws; checkpoints every
  50 draws.
- Scaffold variations: 4 per branch under a weighting uniform over legal pairs (seeds 101 to 104, horizon 400); 4 per branch
  from the second pair of each class, UP2 (501, 525) and UQ2 (501, 549) (seeds 201 to 204, horizon 1,000).
- Analysis by `bench/analyze.py`, frozen.

**Deviations after the freeze.** No frozen file was changed; three checks were added.
1. `bench/urncheck.py` (→ `bench/out/urncheck.json`): the urn's step tested draw by draw from the logs.
2. `bench/eligcheck.py` (→ `bench/out/eligcheck.txt`): partners at every draw of three rebuilt runs.
3. `bench/urn_extra.sh` (→ `bench/out/urn_extra/`, summary in `summary.json`): 32 more short runs per branch, seeds 1,001 to
   1,032, horizon 500.

All three diagnose the small spread of the branch-1 starting shares (below). None enters a registered verdict except as
stated there.

## Results

All 48 runs completed under an 8 GB cap: about 4.5 to 8.5 minutes each on a shared machine. The largest peaks were 5.9 GB
(branch 1) and 7.1 GB (branch 2), above the preregistration's estimate of 5 GB but under the cap.
No assertion failed. Data are in `bench/out/cont_b<b>_s<s>.json`; the analysis is in `bench/out/analysis.json` (112 s, 0.6 GB).

### The paid reading: the trace of the choice ends at the first settling draw

| | Branch 1 | Branch 2 |
|---|---|---|
| Paying outputs at the start | Q's and R's (each reader at 1/9,250,727,794,704,000) | R's (1/25,447,426,042,896,000) |
| Runs reaching no paying output before 2,000 draws | 16 of 16 | 16 of 16 |
| Draw of that end | 2, 2, 6, 6, 7, 8, 11, 12, 14, 14, 15, 17, 19, 21, 28, 56 (mean 14.9) | 1, 2, 2, 2, 4, 6, 6, 9, 10, 10, 21, 26, 27, 31, 44, 86 (mean 17.9) |
| In descendant draws | mean 3.75 (1 to 15) | mean 3.56 (1 to 17) |
| A refused output paying again | never (asserted; the theorem) | never |
| Names alive at the choice still living at 2,000 draws (of 92) | 12 to 29, mean 20.3 | 11 to 29, mean 21.8 |

The paid difference is held by a guard. Once a fixing, erasing or spending draw removes it, both branches read every
output as refused (or spent), and no paid reading of the outputs tells them apart. Step 1 gives a decisive chance of about
0.34 per descendant draw at the start, so a geometric law would predict a mean near 2.9 descendant draws. The observed means
(3.6 to 3.75) are a little longer, since neutral draws usually come first. This reading watches names alive at the choice,
so it measures how long those carriers keep the paid difference. B508 asks for memory after they turn over. When this
reading ends, a mean of 85.5 (branch 1) and 85.9 (branch 2) of the 92 are still living (at least 72 and 69).

### The lineage lists and the co-presence relation: labels that keep their shape

| | Branch 1 | Branch 2 |
|---|---|---|
| Shape changed at the draw that ended the paid reading | 5 of 16 (to one pair) | 3 of 16 (to one pair) |
| Shape changed at any other draw | 0 | 0 |
| Shape at 2,000 draws | two odd pairs 11, one pair 5 | even triple beside a fixed lineage 13, one pair 3 |
| Co-presence at 2,000 draws | two separate links 11, one link 5 (the same runs) | three lineages all linked 13, one link 3 (the same runs) |
| Runs never settled within 2,000 draws | 1 (seed 14) | 2 (seeds 8, 11) |

Every change of shape came at the very draw that ended the paid reading. Step 1 predicts list-shrinking shares of 192/676 in
branch 1 (the erasing pairs inside one lineage) and 96/888 in branch 2. The empirical total-variation distance between the
branches' shape laws at the horizon is 13/16, for the lists and for the co-presence relation alike (16 runs each: a sample,
not a law). But these readings are labels. In all 32 step-2 joinings and in the 4 replayed joinings of law-drawn states, the
two tables are renamings while the list shapes still differ (two odd pairs against an even triple). A reading that renaming
erases cannot be the memory of the table.

### The stop test on the law's own fixed states

The first-settled states of the runs are states the law reached by free draws under the frozen weighting. Pairs were
tested when their descendant-draw counts lay within 4 of each other (depth 8 from each; rounds capped at 150,000 states):

| Pairs | Tested | Joined | Cut | None within depth |
|---|---|---|---|---|
| Branch 1 run against branch 2 run | 146 | **141** | 5 (all with branch-2 run 6) | 0 |
| Control: within branch 1 | 73 | 63 | 10 | 0 |
| Control: within branch 2 | 61 | 60 | 1 | 0 |

- **Joinings.** Joinings needed up to 8 draws on one side.
- **Replays.** The four smallest cross-branch joinings (branch-1 run 3 with branch-2 runs 2, 5, 10 and 12, at 120
  descendant names) were confirmed on the states and replayed by names from the seeds. All four pairs of tables are
  renamings by the exact test, with list shapes still `0000,0011,1100,1111` against `0000,0011,0101,0110`.
- **Control.** Pairs within one branch join about as readily as pairs across branches. So joinability describes the law,
  not this particular choice.

### The test in law: starting parts follow the urn

A starting part gains four names per draw inside it, and a draw lands in it in proportion to its names while all have
partners. No descendant name lacked a partner at any checkpoint, nor at any draw of three rebuilt runs
(`bench/out/eligcheck.txt`). So its share follows the literature's Pólya urn. The share of the largest starting part:

| Checkpoint | Branch 1: mean (urn 0.4783) | Branch 2: mean (urn 0.6304) |
|---|---|---|
| 500 | 0.4651 | 0.6354 |
| 1,000 | 0.4530 | 0.6384 |
| 1,500 | 0.4569 | 0.6306 |
| 2,000 | 0.4580 | 0.6302 |

- **Against the urn's own standard error** (0.025 over 16 runs, as registered), every mean lies within one standard error.
- **The branch-1 sample is unusually tight**: its spread across runs is 0.039 at 2,000 draws, against about 0.10 for the
  urn. Against that sample's own standard error (0.0097) the branch-1 means lie 2.1 to 3.2 standard errors below 0.4783
  from 1,000 draws on.
- **The diagnosis (deviations above).** At every draw of three rebuilt runs every descendant name has a partner, so by the
  frozen weighting a draw lands in a starting part with chance exactly its share. Over all draws the hits match the shares
  (z = −0.56 in branch 1, −0.43 in branch 2; −0.50 and −0.13 on the first 30 descendant draws). Binned by share, the
  registered branch-1 runs do show hits above the share at low shares and below it at high shares (z from +2.2 to −2.6
  across five bins; branch 2 within ±1.1): the same tight sample seen draw by draw. In 32 new runs the branch-1 share at 500 draws has mean 0.490 and spread 0.098,
  as the urn gives. So the registered branch-1 sample was an unusually tight sample, not a bias.

The two branches' laws of starting-part shares never coincide (limits Beta(11, 12) against Beta(14.5, 8.5)), and one history's
share guesses its branch right with chance about 0.77 (the referee). As the brief warned, a law difference this cheap
proves nothing about memory by itself; CHOOSE-A-PART-20261215-001 already proved a result of this kind for part sizes.

### New restrictions after settlement (B510)

After the first settlement, guards came back in 15 of 15 settled runs of branch 1 and 12 of 14 of branch 2. The share of
later descendant draws that leave the state settled is 0 to 0.23 (median about 0.04). Guards keep returning (the rate at which
they are made against settled was not measured; the 0.04 is the share of draws that leave no guard). But a new guard holds new names, and by the theorem the old outputs can never read odd again.

### Scaffold variations

| Variation | Paid reading ended | Settled | Shape changed at the end / later | Shape at the horizon |
|---|---|---|---|---|
| Uniform over legal pairs, branch 1 (4 runs, 400 draws) | 4 of 4 (draws 2, 4, 7, 20) | 3 of 4 | 0 / 0 | two odd pairs 4 |
| Uniform over legal pairs, branch 2 | 4 of 4 (1, 4, 4, 25) | 3 of 4 | 1 / 0 | triple 3, one pair 1 |
| UP2 (501, 525), branch 1 (4 runs, 1,000 draws) | 4 of 4 (1, 4, 20, 77) | 4 of 4 | 0 / 0 | two odd pairs 4 |
| UQ2 (501, 549), branch 2 | 4 of 4 (5, 18, 20, 28) | 3 of 4 | 1 / 0 | triple 3, one pair 1 |

UP2 and UQ2 are not renamings of UP and UQ just after the choice (`bench/out/startcheck.json`); they give the same picture.

## Predictions

| # | Prediction | Result |
|---|---|---|
| 1 | The paid reading ends in all 32 runs; mean draw between 8 and 20 (about 13) | **held**: 32 of 32; means 14.9 and 17.9 |
| 2 | A refused output never pays again | **proved** and asserted; never violated |
| 3 | The shape changes at the first settlement in about 2 of 16 (branch 2) and 4 to 5 of 16 (branch 1), and never after | **held**: 3 and 5, always at the paid end; never after |
| 4 | Co-presence at the horizon: mostly two links in branch 1, three linked in branch 2; links lost only after an erasing-type end | **held**: 11 and 13 of 16, the same runs as the lists |
| 5 | Every tested pair of settled states joined, none cut; the control joins as readily | **failed in part**: 141 of 146 joined, 5 cut, none refuted; the control joins as readily |
| 6 | Every replayed joining is a renaming by names | **held**: 4 of 4 (and 32 of 32 in step 2) |
| 7 | The scaffold variations agree with 1 to 3 | **held** |
| 8 | Guards come back after the first settlement in most runs; settled share below one half | **held** |
| 9 | Starting shares within two standard errors of the urn's means; no name without a partner | **held** against the registered error of 0.025; the branch-1 sample's own spread was unusually small (diagnosed above) |
| Ticket | A fixed pair no renaming joins, with positive chance | **not found** (advisor ≤ 0.03, mine 0.05) |

## The stop verdict

**Not fixed: the ticket's second clause, read as reachability.**
- **Fixed pairs join.** Every fixed pair produced by the first decisive draw joins (32 of 32, by names). So do 141 of 146
  pairs of states the law settled in free continuations; the other 5 were cut, and none was refuted. No invariant of the
  table holds the choice for good.
- **This is not "erased".** Joining routes have chances near 10⁻¹³, and the two branches' laws never coincide (the urn).
  What free draws do remove, and quickly, is the paid trace on the names alive at the choice.
- **One finding left open.** No fixed pair that no renaming joins was found, but bounded search cannot prove that none
  exists.

## What rests on the model and what on the scaffolds

| Scaffold | Tested by | About the model or the scaffold? |
|---|---|---|
| The supplied state at the choice S (preparation and transfer) | not varied (not cheap) | every result is about this S |
| The transfer's across copy | not varied (with the within copy there is no paid difference to lose, DRAWN-CHOICE wT) | about this copy |
| The two outcome classes compared | UP2 against UQ2 | about the law: the same picture |
| The frozen weighting | uniform over legal pairs | about the law for every qualitative result; times and chances are about the frozen weighting |
| The reader | its verdict is the refereed "admits an odd word"; the reader was run for prices and always agreed | about the model |
| The lineage bookkeeping (new six with its second payer) | joinings end as renamings with different list shapes | the lists and the co-presence relation are **about the scaffold**, labels of the record |
| The search's depth and cap | 5 cross pairs cut | the cut pairs are undecided |
| The exterior coupled in joinability | step 2 used no exterior draws; continuations were compared on descendants | a declared reading: an independent, identical factor |

## What it means for G19 (B508 Memory, B510 Recursion), in plain words

**B508.** DRAWN-CHOICE showed that a choice the law draws can outlast every name alive at it. That needed a written spending
that never drew a settling pair. When growth goes on freely, the paid trace of the choice ends within a few draws (about 3.6
among the descendants, 15 to 18 in all), while about 86 of the 92 names alive at the choice still live. The law settles the
guard that held the difference, either by fixing an output even or by fixing a sign. After that, the remaining structure is
a set of parity parts. Free draws can reshape these, so the two branches can reach the same table, though only with tiny
chances. On the paid readings the brief named, the drawn choice leaves no lasting memory under free growth. A difference in law
remains (the referee's sample of the table at 2,000 draws; the parts' shares, an urn effect), and it survives in the
record's labels (lists, co-presence), which renaming erases; whether it is a memory of what was drawn or only of how the
names were divided is open.

**B510.** Free growth keeps making new guards: 27 of 29 settled runs had a guard return, and only about 4% of later
descendant draws leave the state settled (the rate of making against settling was not measured). But the new restrictions are new. A choice's paid trace, once gone,
never comes back (the theorem). So recursion here renews restrictions; it does not keep the old one.

## Intuitions (not evidence)

- **Forgetting as universal reduction.** A payment keeps a word only when it is missing for both values of the paid bits:
  the literature's universal reduction (∀-elimination) over a two-element filling. So any guard that depends on a paid bit
  is cut down to what does not depend on it. The guard (κ, d) "not both odd" is cut in one of two ways: d = 0 (fixing) or
  σ = 1 (erasing). Both end the paid difference.
  - *Checked:* the two cases at every decisive class of step 1.
  - *Would reduce:* the labelling of next draws to reading which guard bits the payers touch.
  - *Test:* predict erasing, fixing and neutral classes at a new guarded state from that rule alone, before paying →
    stop when one class disagrees. (Payoff 1/3, Concreteness 3/3.)
- **Joinability without coupling.** The two branches' table chains can reach each other (joinable). Yet a successful
  coupling, the literature's term, needs the laws to merge, and the starting-part urn keeps them apart. Memory "in law" and
  memory "in reachability" come apart here exactly as in a Pólya urn: every composition stays reachable, but the limit share
  remembers its start.
  - *Test:* compute the total-variation distance between the two branches' laws of descendant part-size multisets over the
    first few descendant draws, exactly, at the parity-part level → stop when it is seen to level off or to fall.
    (Payoff 2/3, Concreteness 2/3.)

## Publication hold

These are exact computations and declared-weighting samples on one supplied state of the program's law. Nothing here bears
on SAT, factoring or cryptography.

## For the orchestrator

- **A correction to log.** The advisor's DRAWN-CHOICE close claim was relayed to John: "by hand, free growth more often fixes
  that difference for good than erases it" (`DRAWN-CHOICE .../advisor_close_answer.md`, B and A.1, and the final report as
  sent).
  - "More often fixes than erases" holds at the first decisive draw in branch 2 (792 against 96 pairs). In branch 1 it is
    the reverse (292 against 384).
  - "For good" fails: every fixed state is joinable within 6 draws.
  - The advisor withdrew its 0.6 odds in the hivemind. My verdict: **Narrowing**. The DRAWN-CHOICE finding already called
    the claim an open prediction.
- **Hivemind.** The advisor's pre-freeze entry was committed by its worker. The caller's check has not been added: I may not
  write outside this folder. Its result: the cut-flag claim was confirmed in the code; the urn arithmetic and the counts
  (289 against 148 of 1,881) were confirmed; the claim that UP2 and UQ2 might be renamings of UP and UQ was checked and is
  false.
- **New study-local words**, defined in the preregistration and not yet in the glossary: "parity part", "settled", "starting
  part". "Guard" and "joinable" come from the records and the ticket. An advisor check of these words was not asked.
- **Not done.** No referee has run. The 5 cut pairs are undecided. No proof was attempted that some pair is never joinable.
- **Files.** `preregistration.md`, `finding.md`, `advisor_freeze_question.md`, `advisor_freeze_answer.md`, `bench/` (code),
  `bench/out/` (all outputs; logs in `bench/out/logs/`).

## Files, compute and reproduction

- **Step 1:** `bench/step1.py` → `out/step1.json` (137 s, 5.1 GB); `bench/fixcheck.py` → `out/fixcheck.json`;
  `bench/startcheck.py` → `out/startcheck.json`.
- **Step 2:** `bench/pure.py --validate | --search 6 | --replay` → `out/pure_validate.json`, `pure_search.json`,
  `pure_replay.json` (under 80 s each).
- **Continuations:** `bench/run_all.sh` (48 runs of `bench/cont.py`, six at a time, each under
  `systemd-run --user --scope -q -p MemoryMax=8G`) → `out/cont_*.json`. Then `bench/analyze.py` → `out/analysis.json`.
- **Deviations:** `bench/urncheck.py`, `bench/eligcheck.py`, `bench/urn_extra.sh` → `out/urncheck.json`,
  `out/eligcheck.txt`, `out/urn_extra/`.
- **Code reused:** `bench/words.py` and `bench/state.py` were copied byte for byte (hashes in `out/FROZEN.txt`). Nothing
  else was imported from another study. FOUR-RECEIVERS `entrance_check.py` was never imported or run.

## After the referee

[Referee report](referee-R1/report.md): **upheld, no Block.** With its own code (importing only the law `words.py`, checked
against literal tables on 1,164 legal payments and 760 refused pairs) the referee matched all 276 and 285 classes of the
next draw (groups, pairs, chance and label), replayed all 32 joinings by names, regrew eleven continuations draw for draw,
and found the shrink proof right. The frozen hashes match. Where the text above differs, this section holds.

- **The undecided pairs all join.** The 5 cut cross pairs and 11 cut within-branch pairs join in 8 to 10 draws on one side,
  each replayed by names: 146 of 146 across, 134 of 134 within a branch. They were cut because one branch-2 run holds a
  72-name part that needs at least 8 draws to match.
- **"Not fixed" holds only as reachability.** The joining routes have chances of about 6 × 10⁻¹⁴ to 3 × 10⁻⁶, and pairs
  within one branch join just as readily. The two branches' laws never coincide: the urn limits are 0.55 apart in total
  variation, and the largest part's share at 2,000 draws differs (0.29 against 0.36, p = 0.03 on 16 + 16 samples). So "no
  lasting memory" overstates: what ends is the paid trace; a difference in law, carried by the parts' shares, persists.
  Prior work on the parts' shares: FIRST-USE-20261215-001 and CHOOSE-A-PART-20261215-001.
- **The paid end is the loss of the readers.** In 14 of 32 runs the last paying output was spent, not refused; when the
  reading ends, the two tables are still not renamings.
- **Words.** "Shape" here means the lineage lists' pattern (the glossary keeps "shape" for the owner's words); "settled"
  means a state with only parity parts (the guide uses "settled" for a distinction); "depth" here is the number of further draws a
  search explores from each state (the glossary's "depth" is how much of a pattern an observer must hold). Read them with
  these meanings.
