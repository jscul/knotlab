# Referee R2 report: ORDER-FREE-20261210-001, part 2 (re-orders, weightings, partners check)

**Verdict: confirmed with fixes.**

Every number I could recompute matches the study's records. The kind sets, the law-order reads, the gate on every prefix, the swap chains and the fast word reader all check out. Three readings need fixing, and one share was computed with the wrong denominator.

The fixes, most important first:

1. **The partners reading is too narrow (point 4).** It is not the set losing its own knots; that part is confirmed. But the effect is not specific to the set's partners either.
   - Delete the knots of the stage's busiest names that share **no** knot with names 100 to 115, matched on knots deleted. The set keeps only 0.18 to 0.33 of its bits.
   - I chose those names two ways, by knot count and by knots held among the 50 busiest names. The second uses no birth label.
   - Busy names born after 200, matched the same way, keep 0.79 to 0.92.
   - The study's late-name control is the weakest comparison available.
   - What the data support: a set's hidden bits rest on the stage's busiest names and the knots among them. The set's partners are the most effective part of that, not the only one.
2. **"Gains per doubling are the order's" depends on the clock (point 2).**
   - In a reversed peeling, the prefix with N names holds about half the knots the law's prefix holds.
   - Counting by knots does not cure this: the same number of knots is spread over 1.5 to 2 times as many names.
   - On a fairer clock, the sub-stage of every knot among the order's first N names, the re-orders gain at every doubling. The law's shrinking gains survive that clock.
3. **The first-forcing place uses the wrong denominator (finding, Part 6).** "About a sixth of the way through the law's order, against about a third" divides by the whole stored history (1,001 to 3,401 knots), not by the 150-name stage being read (367 to 461 knots).
   - As a share of the stage, the medians are 0.79 (law), 0.98 (peeling) and 0.95 (pair rule).
   - The re-orders force the kind at the very end, not a third of the way in.
4. **"The law's own order adds 8 points" to kinds on the first ten names comes from one stage.**
   - A_7000017 holds 88 of the 393 kind sets.
   - Averaged per stage, the law's order gives 0.743 and random peeling 0.745.
   - Without that stage, pooled, the law gives 77% and peeling 75%.
5. **"Law A writes a cause's knots close together in its order" is not what the data show.** In the law's order, a kind's necessary knots run from 3.5% to 72% of the stage (medians). The law forces kinds before the end because none of those knots comes in the last quarter, where the late names are born.
6. **Class and wording.**
   - One row is filed under "the order" but is a stage fact (Lemma 2′).
   - "closest partners", "close together" and "junctions" need replacing.
   - "an exact count" holds only for an ungated uniform shuffle.

**Records used.**
- **runs/reread/results.jsonl,** read at 08:02 UTC on 2026-12-10, latest record per case (`longrun.load_results`):
  - 80 `ord:` records (64 law A, 16 walk law), all ok;
  - 32 `big:` records, all ok;
  - 47 `ref2:` records;
  - no `free:` record yet.
- **runs/weigh/results.jsonl,** still running; read last at [FINAL READ]. That was [N] `wt:` cases ok, all law A, and no walk-law case yet. Point 3's counts are from that read.
- **The partners outputs** `out/partners_*.json` and `out/partners2_*.json`, with their summaries, as of 23:47 PST.
- **The study's texts** finding.md (23:52 PST), proof.md, instrument.md and deviation.md.

**My code.** It is all in this folder:
- `r2lib.py` holds my readers;
- `p1_orders.py`, `p1_summary.py`, `p2_clock.py`, `p2b_induced.py`, `p3_chains.py`, `p4_partners.py`, `p4b_core.py`, `p4c_dense.py`, `p5_fast.py`, `pr_records.py` and `t_kind.py` are the runs;
- the outputs are in `out/`.

I imported none of the study's modules. I imported only `growth.ModelBank` (the archived gate) and `longrun.load_results`. Every run was capped at 8 GB, used one core and finished in under 13 minutes.

---

## 1. The re-orders at 150 names (Part 6)

**What I ran.** Nine law-A stages at 150 names (A_7000002, 06, 19, 26, 39, 45, 78, 96 and 105; 109 kind sets). Each was read in my own orders:
- 8 reversed uniform peelings. At each step a knot is removed, chosen uniformly among those whose removal keeps the rest pair-joined and that the rest does not imply. Implied knots are retested exactly at every step, not every 25 removals as in `reorder.py`.
- 8 forward pair-rule orders on the stage's own knots.
- 4 uniform shuffles of the knots, with no gate, as a baseline.

I checked every prefix of every gated order with `growth.ModelBank.check`, after relabelling names by first appearance, and checked that each knot after the first holds a pair held before it.
- 0 failed prefixes and 0 unheld knots in 145 gated orders.
- The check is not blind: a uniform shuffle of A_7000006 fails at 29 prefixes.
- One of my 72 pair-rule orders reached a dead end (A_7000045). The study's records have 3 such dead ends in 256.

**Kind sets, read with my own exact reader.**
- *How the reader works.* A kind with pin pair (u, v) forces the parity of its other three names on the states with x_u = 0 and x_v = r; the global flip allows x_u = 0. So I search sampled states, completed by SAT, for triples whose parity is constant there. A name the pin forces is confirmed by SAT and set aside, since a kind never holds one. Every candidate's 32 words are then read by SAT. Grading is: 24 words, every four-name part free, and the missing 8 an affine subspace.
- *Result.* It gives exactly the record's kind sets on all 14 stages I read: 255 kind sets, including A_7000017's 88.
- *The law's order.* On the 9 stages, the law's order gives exactly the record's Spearman value, kinds on the first ten, and first-forcing index and knot for every kind (109 of 109).

**The rank–knots correlation** (birth rank against minus knots; mean over orders):

| | law | peel | pair | uniform shuffle (no gate) |
|---|---:|---:|---:|---:|
| Records, 64 stages | 0.88 | 0.79 | 0.54 | – |
| Mine, 9 stages | 0.87 | 0.79 | 0.53 | 0.61 |

They agree. The shuffle baseline matters for the finding's sentence "a name with d knots first appears after about m/(d + 1) of the m knots, an exact count".
- That count is exact only for an ungated uniform shuffle, which gives 0.61.
- The gated peeling gives more, 0.79, because a busy name's knots are needed to keep the rest pair-joined, so they are peeled late.
- Write "about", and attribute the extra to the gate's pair-joined condition.

**Kind sets holding one of the ten first-read names:**

| | law | peel | pair | shuffle |
|---|---:|---:|---:|---:|
| Records, pooled over 393 kind sets | 81% | 73% | 52% | – |
| Records, mean per stage (47 stages) | 0.743 | 0.745 | 0.626 | – |
| Records, pooled without A_7000017 | 77% | 75% | 59% | – |
| Mine, pooled (109) | 71% | 73% | 56% | 56% |
| Mine, mean per stage | 0.72 | 0.72 | 0.56 | 0.57 |

**Fix (finding, Part 6 and the table).**
- "The law's own order adds 8 points" is an artifact of pooling.
- A_7000017's 88 kind sets sit on a few shared names. Under the law, 86 of them are on its first ten names; under one random peeling only 28 are. They count as 88 correlated reads.
- Per stage, the law's order adds nothing over random peeling. So "kinds sit on the first names" belongs to **the stage**: kinds sit on busy names, and the peeled orders read busy names first. It does not belong to the order. Drop "mostly".

**The first-forcing write.**
- *What I computed.* For each kind, its **necessary knots**: the knots whose removal from the whole stage gives back one of its eight missing words.
- *Why they matter.* Every prefix that forces the kind holds all of them (Lemma 1). So the first-forcing write is never earlier than the last-written necessary knot.

| | law | peel | pair |
|---|---:|---:|---:|
| First-forcing write = last-written necessary knot | 89 of 109 (82%) | 761 of 872 (87%) | 650 of 855 (76%) |
| The law's first-forcing knot recurs (mine) | – | 20 of 872 (2.3%) | 60 of 855 (7.0%) |
| The law's first-forcing knot recurs (records, peel and pair pooled) | – | 172 of 3,141 (5.5%) | |
| First-forcing place, share of the stage's knots (median; mine) | 0.72 | 0.98 | 0.94 |
| The same from the records, stage denominator | 0.79 | 0.98 | 0.95 |
| First-forcing write is a fresh birth (mine) | 0 | 0 | 0 |

More on the necessary knots:
- **Size.** 25 per kind (median; 7 to 55).
- **Not enough alone.** They never force the kind on their own (0 of 109). There are always other knots in every forcing set, but those vary from one forcing set to another.

**"The first-forcing write is about the order" is supported.** Which write it is changes with the order. With 25 necessary knots, a uniform reading puts the law's write last among them about once in 25, as observed. Add what is order-free:
- the necessary knots are a fact of the stage;
- the first-forcing write is the last-written of them in 76% to 87% of reads.

**Fix: the place share** (finding, Part 6 table and its last bullet).
- 0.17 / 0.33 / 0.30 are first-forcing indices divided by the whole stored history's length (`analyze_reread.py`, `m = len(law_new_names(...))`), which runs from 1,001 to 3,401 knots.
- Divided by the stage's own knots, the medians are 0.79 / 0.98 / 0.95.
- "About a sixth of the way through, against about a third" should read "at about four fifths of the law's order, against the last few percent in other orders".

**Fix: "Law A writes a cause's knots close together".**
- In the law's order, a kind's necessary knots run from 0.035 (first) through 0.31 (median) to 0.72 (last) of the stage (medians over 109 kinds).
- Their names go up to law rank 89 (median); the kind sets themselves go up to rank 49.
- What the law does is write none of them among its last quarter of knots, which bring the names born last. "Close together" is also a word of distance.

The 2⁻ᶜ intuition holds as an upper bound, with c the number of necessary knots: a random half of the knots holds them all with chance at most about 2⁻²⁵.

**Frozen predictions.**
- O1 holds: 64 of 64 stages in the records; my peel/law ratio is above 0.7 on all 9.
- O3 holds.
- O4 holds: no fresh first-forcing write in my 1,836 reads.
- O2 holds as frozen (73% ≥ 81% / 2). It says nothing about the order, since per stage peel equals law.

## 2. Gains per doubling at 1,200 names (`big:`)

**What I ran.** Three law-A histories (A_7000006, A_7000002 and A_16) at 1,200 names. Each was read in the law's order and in one reversed uniform peeling of my own (drawn lazily: shuffle, take the first valid knot, exact retest of implied knots). I read the bits of the law's names 100 to 115 and of the peeling's own names 100 to 115.
- My law-order values equal the `big:` records to 10⁻⁹ on A_7000006 (1.2202, 2.7367, 4.0113 and 4.5602) and on A_7000002.
- I read three clocks:
  - **names:** the prefix with at most N names (the study's);
  - **knots:** the prefix with as many knots as the law's N-name prefix;
  - **induced:** every knot of the 1,200-name stage among the order's first N names.

| Bits, N = 150 / 300 / 600 / 1,200 | A_7000006 | A_7000002 | A_16 |
|---|---|---|---|
| Law's order (prefix) | 1.22 / 2.74 / 4.01 / 4.56 | 1.05 / 3.22 / 4.28 / 4.89 | 0.17 / 1.90 / 3.86 / 4.63 |
| Knots in the law's prefix | 402 / 792 / 1,584 / 3,218 | 398 / 753 / 1,599 / 3,134 | 382 / 788 / 1,595 / 3,149 |
| Peel, names clock: knots | 187 / 401 / 949 | 192 / 418 / 932 | 198 / 419 / 924 |
| Peel, names clock, law's set | 0 / 0 / 0 / 4.56 | 0.19 / 0.19 / 0.23 / 4.89 | 0 / 0 / 0 / 4.63 |
| Peel, knots clock: names | 301 / 515 / 879 | 286 / 503 / 897 | 276 / 521 / 889 |
| Peel, knots clock, law's set | 0 / 0 / 0.03 / 4.56 | 0.19 / 0.22 / 0.66 / 4.89 | 0 / 0 / 0.05 / 4.63 |
| Peel, knots clock, own set | 0 / 0.19 / 0.20 / 2.34 | 0 / 0 / 0 / 2.13 | 0.42 / 0.42 / 0.57 / 3.85 |
| Law, induced | 2.13 / 3.24 / 4.08 / 4.56 | 2.69 / 3.73 / 4.52 / 4.89 | 1.26 / 3.35 / 4.17 / 4.63 |
| Peel, induced, law's set | 0 / 0.81 / 3.60 / 4.56 | 0.41 / 1.85 / 3.94 / 4.89 | 0 / 0.64 / 3.32 / 4.63 |
| Peel, induced, own set | 0.38 / 0.77 / 1.55 / 2.34 | 0.05 / 0.26 / 1.17 / 2.13 | 0.97 / 1.84 / 3.26 / 3.85 |

**Answer.** Both. The names clock is unfair, the knots clock does not repair it, and the induced clock does.
- **The names clock.** At equal names, a peeled prefix holds 47% to 52% of the law's knots: a reversed peeling meets names about twice as fast.
- **The knots clock.** Counting by knots keeps the re-order near zero until the end: 0.03, 0.66 and 0.05 bits at half the knots, against 4.0 to 4.3 for the law. The study's own `out/knot_clock_*` runs give the same. The reason is that a peeled prefix with as many knots spreads them over 1.5 to 2 times as many names, so every name holds only some of its knots.
- **The induced clock.** It separates which names come first (the order's) from which of their knots are written yet. On it, the peeling's names gain at every doubling. The law's names also gain 0.6 to 2.8 bits at the middle doubling of the peeled order.

**What is the law's order's own.**
- Its sets hold more at 150 and 300 names on every clock.
- Its gains shrink at every doubling on the induced clock too (3 of 3).
- The peeling's own set gains do not shrink (0.39 / 0.78 / 0.79, 0.21 / 0.91 / 0.96, 0.87 / 1.42 / 0.59).

**Fix.** "In other orders of the same 1,200-name stage, nearly all the bits appear at the last doubling" is true only on prefix clocks, by names or by knots. Report the induced clock beside them. Restate the class as: the shrinking gains are the law's order's; "nothing until the last doubling" is the prefix clock's.

O5 ("the peeled order's names gain less at the last doubling than at the first on ≥ 24 of 32") fails in the records: 0 of 32. On the induced clock it would still fail on my 3 histories.

## 3. The weightings (Part 4)

**The chains, by reading `swap.py` and `job_weigh.py`.**
- **W1.** Propose a uniform knot to remove (1/m) and a uniform triple of the 150 names to add (1/C(150,3)). The reverse move has the same chance.
- **W3** (`EarlyFixed`). It draws only among the m − f knots outside the 50-name prefix. A fixed knot is always present, so a proposed triple is never a fixed knot, and the count of movable knots stays m − f.
- **W2.** An ordered pair of distinct knot indices (1/(m(m − 1))), then one name of each (1/9). The reverse move picks the two new knots and the swapped names back, with the same chance.
- **All three reject on conditions of the result alone.** Those are: a repeated triple, a name left without a knot, not pair-joined, or the gate. So each proposal is symmetric, and each resting law is even on the stages its chain reaches.
- **W2 keeps every name's knot count.** x leaves one knot and joins the other, and y does the reverse.
- **W3 never removes a knot of the 50-name prefix.** Its index is drawn only among movable knots; stored knots and the chain's are both sorted tuples, so the membership test matches.
- **Every kept stage passes the gate.** Each move is kept only after `ModelBank.check` on the whole new stage. The stored states satisfy the unchanged knots, which is what `prefix` asserts: len − 1 for W1 and W3, len − 2 for W2.

**My own chains,** written independently and gated by `ModelBank.check`, from A_7000006's 150-name stage (402 knots, 13 kinds under W0):

| | W1 at 5,000 kept | W1 at 10,000 | W2 at 2,000 | W2 at 4,000 |
|---|---:|---:|---:|---:|
| Kinds (my exact reader) | 0 | 0 | 0 | 0 |
| Knots on names 0–9 (W0 271; 3m/n × 10 = 80.4) | 75 | 94 | 271 | 271 |
| Ten names with most knots (W0 328) | 166 | 152 | 328 | 328 |
| Redundant knots (W0 15) | 0 | 0 | 2 | 3 |
| Largest self-implying set | 0 | 0 | 0 | 0 |
| Gate from scratch on the read stage | pass | pass | pass | pass |
| Every name's knot count equal to W0's | – | – | yes | yes |
| Start knots left | 9 | 0 | 17 | 8 |

- My tallies match the study's chains on the same stage. For W1: 309,021 steps, 13,675 gate refusals and 37,250 splits, against 301,609, 12,658 and 37,021. For W2: 558,372 steps against 524,809.
- The study's records for this stage also give 0 kinds under W1 and W2.

**From the `wt:` records ([N] law-A stages at [FINAL READ]):**

| | W0 | W1 at 5,000 / 10,000 | W2 at 2,000 / 4,000 | W3 at 10,000 |
|---|---:|---:|---:|---:|
| Stages holding the kind | [W0] | [W1a] / [W1b] | [W2a] / [W2b] | [W3] |
| Redundant knots, median | [R0] | 0 / 0 | [R2a] / [R2b] | – |
| Self-implying sets | 0 | 0 / 0 | 0 / 0 | 0 |

- On all 32 Part-4 stages, the `ord:` records give 25 of 32 holding the kind under W0.
- **The two read lengths agree.**
  - W1 holds no kind at either read on every stage.
  - W2's holders are 1 to 2 different stages at each read.
  - Median other candidates: W1 [O1a] / [O1b]; W2 [O2a] / [O2b].
  - W2's degree summary equals W0's on every read.
- **W1 forgets its start for knots on names 0 to 9.**
  - Their excess over 3m/n × 10 is +167 under W0 (median), +7.6 at 5,000 and +3.4 at 10,000.
  - The Spearman correlation between the start's value and W1's at 10,000 is [C1] across stages.
- **One caution.** W1's count of "other candidates" keeps a correlation with the start's ([C2]). Most of it runs through the knot count W1 holds fixed (Spearman 0.67 with m). The rest (partial 0.49 on 18 stages) is weak evidence of slow mixing for that statistic. Read W1's other candidates beside the knot count, not as a mixing check.

## 4. The partners check (post hoc)

**What I ran.** Three law-A histories at 1,200 names (A_7000006, A_7000002 and A_16), with W = names 100 to 115 and my own exact reader.
- **Partners.** Chosen by the study's rule: the ten names outside W sharing most knots with W.
- **Agreement with the study.** My values on its arms agree exactly: partners 0.000 / 0.000 / 0.001 kept, joining 0.251 bits and off-set 0.373 bits on A_7000006.
- **The partners are not all early-born.** Birth ranks run up to 122, 176 and 722.

Share of W's bits kept (A_7000006 / A_7000002 / A_16; knots deleted in brackets; "W knots" is how many of W's own knots an arm deletes):

| Arm | Kept share | W knots deleted |
|---|---|---|
| Partners' knots (373 / 516 / 476) | 0.000 / 0.000 / 0.001 | 66 / 73 / 64 |
| Names 0–9 (488 / 480 / 508) | 0.004 / 0.11 / 0.002 | 26 / 18 / 29 |
| *Whole names matched to the partners' count:* | | |
| late names, 200 on (2 draws) | 0.90, 0.83 / 0.90, 0.89 / 0.89, 0.84 | 15–35 |
| names sharing no knot with W, uniform (2 draws) | 0.78, 0.78 / 0.89, 0.79 / 0.87, 0.77 | 0 |
| the next names by knots shared with W (ranks 11 on) | 0.19 / 0.11 / 0.01 | 36 / 61 / 53 |
| busiest names sharing no knot with W, born before 100 | 0.26 / 0.31 / 0.29 | 0 |
| busiest names sharing no knot with W, born after 200 | 0.88 / 0.92 / 0.79 | 0 |
| names sharing no knot with W, ranked by knots among the 50 busiest names (no birth label) | 0.18 / 0.30 / 0.33 | 0 |
| the same rank, born after 200 | 0.89 / 0.87 / 0.80 | 0 |
| names sharing no knot with W, ranked by knots shared with the partners | 0.53 / 0.37 / 0.23 | 0 |
| *W's own knots:* | | |
| joining W to the partners (66 / 73 / 64) | 0.055 / 0.052 / 0.355 | all |
| as many of W's other knots, uniform (2 draws) | 0.61, 0.56 / 0.74, 0.71 / 0.72, 0.74 | all |
| as many joining W to the next names (ranks 11 on) | 0.50 / 0.62 / 0.365 | all |
| *Knots avoiding W:* | | |
| the partners' knots avoiding W (307 / 443 / 412) | 0.08 / 0.17 / 0.02 | 0 |
| as many uniform knots avoiding W (2 draws) | 0.71, 0.68 / 0.65, 0.57 / 0.56, 0.69 | 0 |
| as many of the next names' knots avoiding W | 0.38 / 0.19 / 0.16 | 0 |
| as many of the busiest non-sharing names' knots | 0.30 / 0.40 / 0.37 | 0 |

**Is it the set losing its own knots? No.** These arms delete none of W's knots and still remove most of its bits:
- the partners' knots that avoid W (0.02 to 0.17 kept);
- the knots of the 50-busiest-ranked names that share no knot with W (0.18 to 0.33 kept).

**Is it specifically the names W shares most knots with? Not as stated.**
- **The partners are the strongest single arm in every comparison.**
- **The comparison arm is weak.** The study compares them with whole late names, which are peripheral: they keep 0.83 to 0.90.
- **Other busy names do almost as much.** Names that share no knot with W, chosen only because they hold many knots among the stage's 50 busiest names, remove 67% to 82% of the bits.
- **On A_16 the gap closes.** The next ten names by knots shared do as much as the partners (0.01 against 0.001), and their joining knots do as much as the partners' (0.365 against 0.355).
- **Busy is not enough.** Busy names born late, or ranked late by knots among the 50 busiest, remove only 8% to 21%.

**What is supported.** W's hidden bits rest on the stage's busiest names and the knots among them, of which the partners are the part joined to W. That can be named with no birth label (knots among the 50 busiest names). Under law A it coincides with early birth: the median birth ranks of the arms that remove most are 20 to 50.

**Fixes.**
- Replace "So W's hidden bits pass through the names it shares most knots with" with the reading above.
- Add busy-name controls that share no knot with W.
- Drop "closest partners" (a word of distance) for "the ten names sharing most knots with W".
- "The first-names effect is the order's footprint on the stage, not something the stage needs birth labels to show" is supported in this wider form.
- W is still chosen by birth label (names 100 to 115). A set chosen with no birth label was not tested; say so in the scope line.

## 5. The fast reader (`words_fast`)

**What I compared.** My brute-force reader tests each of the 2¹⁶ words of W by its own SAT call on the whole stage, with no pruning; words seen in a model are marked first. I compared it with the stored `words_fast` values on 13 sets, at 150 and at 1,200 names:
- the four Part-4 W0 16-name sets of A_7000006 and A_7000017, with their split terms;
- their four `no_top10` arms (three with 0.0 bits: all 65,536 words allowed);
- the `big:` law read of names 100 to 115 at 150 and at 1,200 names on A_7000002;
- three partners arms on A_16: partners 0.0037 bits, joining and off-set.

| Set | Stored | Brute | Words |
|---|---:|---:|---:|
| A_7000006 W0 set 1 (and split) | 2.819158 | 2.819158 | 9,286 |
| … its no_top10 | 0.299560 | 0.299560 | 53,248 |
| A_7000006 W0 set 2 (and split) | 2.247619 | 2.247619 | 13,800 |
| … its no_top10 | 0.0 | 0.0 | 65,536 |
| A_7000017 W0 sets 1 and 2 (and split) | 2.016650, 2.404976 | the same | 16,196; 12,374 |
| … their no_top10 | 0.0, 0.0 | 0.0, 0.0 | 65,536 |
| A_7000002 names 100–115, 150 / 1,200 names | 1.046258 / 4.886258 | the same | 31,734 / 2,216 |
| A_16 partners / joining / off-set arms | 0.003703 / 1.644649 / 0.084914 | the same | 65,368 / 20,960 / 61,790 |

- Every total agrees to printing precision.
- Every split term agrees, recomputed by my own part-projection code.
- My depth-first reader returns the same word sets as the brute force on all 13.
- The pruning (Lemma 4, repeated) and the walk under assumptions are sound as coded:
  - pruning drops only a knot holding a name outside W that no other remaining knot holds;
  - a name of W left in no knot is free.

## 6. The reading

**The four classes are right.** Applied to the finding's table:
- **"How often a stage holds the kind": the law's weighting.** Confirmed. W1 holds none, W2 1 or 2 stages, W3 [W3], against [W0] under W0 (point 3). W2 says each name's knot count does not carry it, and W3 that the 50-name early stage does not.
- **"The write that first forces a fact": the order.** Confirmed. Add its order-free part: the necessary knots, of which it is the last written in 76% to 87% of reads.
- **"Kinds sit on the first names": the stage**, not "mostly" (point 1).
- **"A set hides more at every doubling, by less each time": the order**, for the shrinking. The evidence quoted, "nearly all the bits at the last doubling", is the prefix clock's (point 2).
- **"A set's hidden bits rest on the first names": the stage, through its busiest names and the knots among them.** Not specifically the partners (point 4).
- **"The least stage the pair rule can grow has 13 knots, against 11": filed under "the order (single writes)".** By the study's own definition, "the order" means a read that changes when the same stage is read in another order. Whether a stage can be read one write at a time at all is a fact of the stage: Lemma 2′, whether it holds a self-implying set, with the held-pair version open. File it as the stage (theorem, Lemma 2′), or define a fifth class for single-write reach. I did not recheck the 13 and 11.

**Overclaims to fix.**
- **Part 6: four sentences** are corrected in points 1 and 2:
  - the place shares 0.17 / 0.33 / 0.30;
  - "The law's own order adds 8 points";
  - "an exact count";
  - "close together".
- **"Gains per doubling are the order's"** (point 2).
- **"So W's hidden bits pass through the names it shares most knots with"** (point 4).
- **Nonclaims.** Keep "a weighting is not the structure". Also add:
  - the re-orders' "first ten names" depend on the re-order law (the pair rule's are the names around its random first knot);
  - the 1,200-name re-reads are one peeled and one pair-rule order per history.

**Wording.**
- **Words of distance.** "Closest partners" and "close together in its order" are words of distance; replace them (points 1 and 4).
- **"Junctions".** "Its junctions are the connected clusters of the unrolled map" uses "junctions" as the main word. Write "knots", with "junction" at most once in parentheses.
- **Words R1 flagged.** "Outward" and "radius" (instrument.md) are still there. instrument.md is frozen, so mark them as superseded rather than editing.
- **What passes.** The literature's names ("octahedron", "Pasch configuration") each appear once per text and are marked. Every rate names its weighting. No start number or study label appears without saying what it is.

## What I could not check

- **The walk law.** No walk-law `wt:` record existed when I read. I ran no walk-law re-order and no walk-law partners arm. I did not check the single walk-law kind in the `ord:` records.
- **Part 4's other stages.** I scored them from the `wt:` records available at [FINAL READ] ([N] of 40 cases). The rest were still running.
- **W3.** I checked it by reading its code only; I did not re-run a W3 chain.
- **Pair-rule orders at 1,200 names, and the gate at 1,200 names.** I re-ran neither the `big:` pair-rule orders nor any 1,200-name pair-rule order of my own. I did not run the gate on every prefix at 1,200 names, since each check scans about 287 million triples; there I relied on Lemma 2.
- **The `ref2:` split and the `free:` arm.** Not checked: outside the numbered points, and no `free:` record yet.
- **Lemma 2′ with held pairs.** Still open, as R1 reported.
- **The partners check on the other 29 law-A histories.** My controls were run on 3 of 32; the busy-name result there is three for three.

*Saved by the thread from the referee's reply (its own write of this file was refused).*
