# Referee R1: MEMORY-LIFETIME-20261218-001 (how long the drawn-choice memory lasts)

**Verdict: upheld, with three narrowings and no block.** With my own code, which imports only the law
`words.py` (byte-identical copy, sha256 `d17e5805…3bde`, first checked against literal tables), I reproduced
every label, pair count and chance of claim 1, all 32 joinings of claim 2 by names, and nine registered free
continuations plus two scaffold variations draw for draw. I also checked the shrink proof. The frozen hashes
match. The narrowings:

* **(a) The five undecided pairs are joinable, and so are the eleven undecided control pairs.** A search from
  the same rounds, carried to 10 draws, finds a joining for each. Every one was replayed by names with the
  law, and every step agreed with the move rules. The tally is now 146 of 146 cross pairs and 134 of 134
  within-branch pairs. None is a fixed pair. They were cut because branch-2 run 6 has a 72-name part. A
  partner's 40-name part needs 8 to 9 draws to match it, at or past the study's limit of 8 rounds and its cap.
* **(b) "Not fixed" is a statement about what can be reached, not about whether the branches meet.** I
  uphold the stop as the ticket's second clause read as reachability: no table invariant holds the choice for
  good. The plain-words line "the drawn choice leaves no lasting memory under free growth" goes too far,
  for four reasons:
  * the joinings are pure-move sequences of chance 6 × 10⁻¹⁴ to 3 × 10⁻⁶ under the frozen weighting;
  * within-branch pairs join just as readily, so the test cannot tell this choice apart;
  * the two branches' laws never coincide: the limits of the largest starting part's share,
    Beta(11, 12) against Beta(14.5, 8.5), are 0.55 apart in total variation;
  * a reading of the table itself also differs at 2,000 draws: the largest descendant part's share is 0.29
    against 0.36, Mann–Whitney p = 0.03 on 16 + 16 runs (a sample).

  By the coupling inequality, no coupling of the two free continuations makes them meet surely. The program's
  earlier records count exactly this kind of in-law information as memory (FIRST-USE-20261215-001: "more than
  0.30 bits per prepared choice", after complete replacement, with a maximal coupling; CHOOSE-A-PART-20261215-001).
  The finding cites neither.
* **(c) The end of the paid difference is the loss of the readers' objects.** The paid reading watches only
  the four outputs alive at the choice.
  * In 14 of the 32 runs, the last paying output stops paying because one of its names is paid (9 in branch
    1, 5 in branch 2). In the other 18 it is refused while intact.
  * Every decisive next draw of step 1 leaves no output paying, and every erasing draw spends a name of Q's or
    R's output.
  * When the reading ends, the two tables are still not renamings; they are only joinable, by routes of tiny
    chance.

  So "the paid difference ends" cannot be told apart from "both branches lose the readers": after the end
  the reading sees nothing in either branch. The finding's own title ("its paid trace ends") is accurate. Its
  readings say nothing about memory after the carriers are gone, which B508 asks for.

Two smaller text fixes. Six-draw route chances run from 6.4 × 10⁻¹⁴ to 8.2 × 10⁻¹² in branch 1 and from 4.5 ×
10⁻¹³ to 1.65 × 10⁻¹² in branch 2; the finding says "6.4 × 10⁻¹⁴ to 3.3 × 10⁻¹²" and "about 4.5 × 10⁻¹³". Some
words also clash with the glossary (below). Nothing bears on SAT, factoring or cryptography.

## Claims and verdicts

| # | Claim (brief) | Verdict | Referee evidence |
|---|---|---|---|
| 1 | Labels of every class of the next draw: branch 1 has 292 fixing against 384 erasing pairs, branch 2 792 against 96; the first decisive draw erases with chance 96/169 and 4/37; after every fixing draw every living pair of the erasing classes is refused; erasing and fixing draws leave only parity parts, and neutral draws keep a guard | **Upheld** (exact rerun). Wording: "first decisive draw" is the next draw given that it is decisive | `code/step1r.py` → `out/step1r.json`: all 276 and 285 classes equal to `bench/out/step1.json` in groups, pairs, chance and label |
| 2 | The 4 distinct fixed states of branch 1 each join the 8 of branch 2 within 6 further draws; all 32 replayed by names end in renamings; route chances about 6e-14 to 3e-6 | **Upheld**; the stated six-draw ranges are narrowed (above) | `code/replay2.py` → `out/replay2.json` (32 of 32); `code/purejoin.py --validate` → `out/pure_validate_r.json` (228 moves by names) |
| 3 | Free draws: the paid difference ends in all 32 runs (means 14.9 and 17.9); a refused output never pays again (proved); 141 of 146 settled pairs join, 5 undecided; lists and co-presence keep their branch's pattern in 11 and 13 of 16 runs but read labels; starting parts follow a Pólya urn; guards return in 27 of 29 settled runs | **Upheld, narrowed** (a), (c): the 5 undecided pairs join; the end is the readers' loss | `code/regrow.py` → `out/regrow_*.json` (11 runs, every draw identical); `code/purejoin.py --join` → `out/join_*.json` (18 pairs) |
| 4 | The stop: "every fixed pair still joinable", reported as "not fixed", not "erased" | **Upheld as reachability, narrowed** (b): the memory lasts in law; cite FIRST-USE and CHOOSE-A-PART | the urn arithmetic; `bench/out/cont_*.json` (largest part at 2,000 draws) |

## What I ran

Every run was under `systemd-run --user --scope -q -p MemoryMax=…` (4 to 8 GB) with
`.venv/bin/python -B`, on a shared machine. Each run took under 5 minutes; the largest peak was 6.6 GB
(regrowth of branch 1, seed 6). Nothing from the study or any other study was imported. FOUR-RECEIVERS
`entrance_check.py` was never touched.

* **`code/lawcheck.py` → `out/lawcheck.json` (231 s): the law against literal tables.**
  * Literal sets of missing words, updated from the update's own comment: a word is kept when every filling
    the new primitive permits was missing.
  * Covered: the seed, the schedule's first payments, 60 random legal sequences, the small parts of S, and 17
    tables made of two small parts of S (so that refusals are tested).
  * 90 states (up to 16 names and 28,704 words); 1,164 legal payments and 760 refused pairs; 5,178
    transposition tests; 107 type forms; 270 parity sets; the product of parts on every state.
  * The finding's restatement (z mixed, and both fillings of parity 1 + parity(z)) equals the law on every
    payment.
  * The shrink theorem (words shown on unpaid names only shrink) holds on all 1,164 payments.
* **`code/rcore.py`: my machinery.**
  * The written schedule to S (80 + 16 payments), from the records' description. It gives 392 names, the 88
    descendants as one part of degree 87, 7,172 legal pairs and 1/17,052 per pair.
  * Parts, with an exact check that the table is the product of its parts: a walk over the diagram, not a
    count.
  * Transposition classes, exact type forms, the parity-part test with its canonical form, and colour
    refinement with an exact class-bijection search (a registry of renaming classes).
  * A World that keeps parts in the study's order, so that seeds regrow.
* **`code/step1r.py` → `out/step1r.json` (272 s, 5.1 GB): claim 1.**
  * Every pair of classes of every part is labelled. Erasing is tested on the whole table, the exterior
    included, by equal multisets of renaming classes.
  * The fixcheck is included.
* **`code/replay2.py` → `out/replay2.json` (35 s): claim 2.** The 32 routes of `bench/out/pure_search.json`
  (read only) are made by names from the fixed states, and the whole tables are compared.
* **`code/purejoin.py`: claim 3's joinability.**
  * The move rules are written from the finding's proof and checked by names: `--validate` →
    `out/pure_validate_r.json`.
  * `--join` is the deeper search: rounds to 9, then the 10th streamed. Every hit is replayed by names from the
    run rebuilt by its seed, and each step is checked against the rule.
* **`code/regrow.py` → `out/regrow_b*_s*.json`: free continuations.** The runs are b1 seeds 2, 3, 6, 11 (20
  draws), 14 and b2 seeds 4, 6, 7, 8, to 200 draws, and UP2 seed 201 and UQ2 seed 201 to 120 draws. The
  regrown pairs and chances are compared with the study's logs.
* **`code/startcheck_r.py` → `out/startcheck_r.json`.** UP2 and UQ2 are not renamings of UP and UQ just after
  the choice (agrees with `startcheck.json`).

## Details

### Claim 1: the labels of the next draw (exact)

| | Branch 1 (490, 514) | Branch 2 (490, 538) |
|---|---|---|
| Descendant parts just after the choice | 44, 36, 6, 6 | 58, 16, 6, 6, 6 |
| Lists the four lineages allow (label) | 0001, 0010, 1101, 1110 | 0001, 0010, 1000, 1011 |
| Classes (among descendants) | 276 (66) | 285 (75) |
| Erasing | 12 classes, 384 pairs, 64/1,419 | 3, 96, 16/1,881 |
| Fixing | 10, 292, 146/4,257 | 28, 792, 4/57 |
| Neutral among descendants | 44, 930, 217/1,419 | 44, 930, 289/1,881 |
| Exterior | 210 classes, 3,344 pairs, 76/99, all neutral, none erasing | the same |
| Erasing share of a decisive next draw | 96/169 | 4/37 |
| Distinct fixed states (by renaming class) | 4 | 8 |

* The fixed states equal the study's `FIXED` table in `pure.py`.
* Every erasing and every fixing outcome is settled, and all their parity parts have even total. No neutral
  outcome is settled.
* Every neutral descendant outcome has a part that is not a parity part: in branch 1 the part of Q's and R's
  descendants (44 or 48 names; in 7 classes also the part of U and P), and in branch 2 the part of U, Q and R
  (58 or 62 names).
* After each fixing draw, every living pair of the branch's erasing classes is refused: 320 or 360 living
  pairs per fixing class in branch 1, 80 or 90 in branch 2, none legal.
* Readings after decisive draws: no output pays after any of them. All 15 erasing classes spend a name of Q's
  or R's output. In branch 2, 7 of the 28 fixing classes spend R's; in branch 1, 1 of the 10 spends both Q's
  and R's.
* "The first decisive draw erases with chance 96/169" holds for the next draw given that it is decisive.
  After neutral draws the state, and its ratio, change.

### Claim 2: fixed states are joinable (32 of 32 by names)

* Each joining was rebuilt from its fixing pair: the least living name of each of the two groups. Each was
  replayed move by move in a part of the stated parity form, every draw legal. Both whole tables (the
  exterior untouched) carry equal multisets of renaming classes: 32 of 32.
* The route chances equal `bench/out/pure_replay.json` exactly.
  * Six-draw routes: branch 1 from 6.45 × 10⁻¹⁴ to 8.25 × 10⁻¹², branch 2 from 4.49 × 10⁻¹³ to 1.65 × 10⁻¹².
  * Three-draw routes: up to 2.70 × 10⁻⁶.
* The convention counts only the first part of the stated form. Summed over every part of that form, some
  routes are up to about 12 times larger (3.3 × 10⁻¹¹ and 2.0 × 10⁻¹¹ at most). This changes nothing
  qualitative.
* **The move rules by names.** I checked 228 distinct moves from 9 settled states: 4 fixed states and the
  first-settled states of b2 s6, b1 s1, b1 s12, b2 s7 and b1 s2.
  * The rule predicts 157 of them (cross; inside 3; inside a part of two; inside a lone six), and all 157
    agree with the law.
  * The 71 moves the rules leave out (inside a class of 4, 5 or 6 beside other classes) all give a
    non-parity outcome (a guard), as the proof says.
* **One latent slip in the study's search.** The study's `pure.moves` returns "inside 4 alone" as
  `((2, 6), c^1)` without splitting off the class of two. It can only miss joinings, never make false ones, and
  no lone class of four occurs in the tested states.

### Claim 3: free continuations

**Regrowth.** Eleven runs were regrown with the stated seeds: every draw's pair and chance is identical to the
study's log, up to 200 draws.

| Run | Paid reading ends (draw, descendant draws) | How the last paying output stopped | Names alive at the choice still living | First settled | Lists' pattern changed |
|---|---|---|---|---|---|
| b1 s2 | 56, 15 | spent (Q) | 72 | 96 | at 56 only |
| b1 s3 | 14, 1 | refused | 90 | 14 | no |
| b1 s6 | 28, 8 | spent (R) | 78 | 116 | at 28 only |
| b1 s11 | 2, 1 | refused | 90 | 2 | no |
| b1 s14 | 6, 2 | refused (R spent at draw 2) | 88 | none by 200 | no |
| b2 s4 | 27, 6 | spent (R) | 80 | 181 | at 27 only |
| b2 s6 | 26, 5 | refused | 83 | 29 | no |
| b2 s7 | 31, 2 | spent (R) | 88 | 31 | at 31 only |
| b2 s8 | 86, 17 | spent (R) | 69 | none by 200 | at 86 only |
| UP2 s201 | 20, 4 | refused | | 20 | no |
| UQ2 s201 | 5, 1 | refused | | 5 | no |

* All agree with the study's `paid_zero` and `first_settled`.
* In my runs, every change in the lists' pattern came at the draw that ended the paid reading.
* The settled test is exact by natural groups, and it was confirmed by transposition classes at each first
  settled draw.
* From the study's logs for all 32 runs: the last paying output was spent in 9 of 16 runs of branch 1 (seeds
  1, 2, 5, 6, 9, 10, 12, 13, 15) and 5 of 16 of branch 2 (seeds 4, 7, 8, 10, 14), and refused while intact in
  the other 18.
* The means 14.9 and 17.9 draws (3.75 and 3.56 descendant draws), the 27 of 29 guard returns, the settled
  share after settlement (0 to 0.225, median 0.040) and the survivors at 2,000 draws (12–29 and 11–29)
  recompute from the study's files.

**The shrink theorem.** The proof is right. A kept word (s, z) needs (s, p) missing for every permitted filling
p, and the permitted set is never empty, so s was shown before. The projection onto unpaid names can only
shrink. An intact output with no odd word therefore never gets one, and a spent output never returns. It holds
literally on 1,164 payments and was asserted at every descendant draw of the eleven regrowths.

**Joinability of the law's settled states.** The search applies the move rules above to the first-settled
states. These are converted from the study's logs, whose natural groups lie inside transposition classes.

| Pair (run, descendant draws) | Study | Referee: joined at (draws, draws) | Replayed by names |
|---|---|---|---|
| b1 s1 (3) and b2 s6 (6) | cut | 9 and 6 | every step as ruled; descendant tables renamings (140 names) |
| b1 s5 (2) and b2 s6 | cut | 9 and 5 | yes (136) |
| b1 s10 (3) and b2 s6 | cut | 9 and 6 | yes (140) |
| b1 s15 (4) and b2 s6 | cut | 8 and 6 | yes (140) |
| b1 s16 (3) and b2 s6 | cut | 9 and 6 | yes (140) |
| b1 s9 (6) and b2 s3 (10), b2 s6 | joined at (5, 1) and (5, 5) | the same depths | yes (136) |
| Control: b1 s3, s4, s7, s8, s11 (1) with b1 s12 (5) | cut | 10 and 6 | yes (136) |
| Control: the same with b1 s13 (4) | cut | 9 and 6 | yes (132) |
| Control: b2 s7 (2) and b2 s6 (6) | cut | 10 and 6 | yes (140) |

* My rounds from these states equal the study's logged round sizes (for example 14, 93, 449, 1,796, 6,274,
  19,743 from b2 s6).
* b1 s15 joins at 8 draws. The study's search missed this because its rounds from that state were cut at
  round 7.
* The example joining of b1 s1 with b2 s6: run 6's (4, 6) part grows by six cross draws into (4, 4, 5, 5,
  6, 6), shedding two parts of two. Run 1's 40-name part grows by nine cross draws into exactly run 6's
  72-name part (classes 3, four of 4, seven of 5, three of 6, total 0), shedding two parts of two. The other parts already agree.
* As in the study, these comparisons are of descendant tables, with the exterior coupled (declared). The
  runs' exteriors differ: 4 against 23 exterior draws.
* One conserved count, which I checked as a possible obstruction: under every move, 2·(sum of totals) −
  names/2 (mod 4) is kept by the descendants of each part. Both branches carry the same value, so it blocks
  nothing.

### Claim 4: is "joinable" the right test of "not fixed"?

* **What it shows.** Some route exists. It does not show that the branches, drawn freely, meet.
* **The routes are pure-move sequences.** Their chances are 6 × 10⁻¹⁴ to 3 × 10⁻⁶ under the frozen weighting.
  Free draws leave parity parts almost at once: guards return in 27 of 29 runs, and the median settled share
  is 0.04.
* **The test does not discriminate.** Pairs within one branch join as readily as pairs across (now 134 of 134
  and 146 of 146).
* **The laws differ for ever.** The urn gives the largest starting part's share limits Beta(11, 12) and
  Beta(14.5, 8.5). Their total variation is 0.547, so a guess of the branch from that share is right with
  chance 0.77.
  * That share is a record label. A reading of the table itself, the largest descendant part's share at 2,000
    draws, has means 0.290 (sd 0.048) and 0.357 (sd 0.080), Mann–Whitney p = 0.033. This is a sample of 16
    + 16 runs under the frozen weighting, not a law.
  * By the coupling inequality, under any coupling the chance that the two branches are still apart at
    draw t is at least the total variation between their laws at t.
* **The study's own reading.** The finding says "Joinability says what can happen, not what does" and keeps
  "not fixed" in place of "erased". That is right. But its "In plain words" and its last line on B508 should
  say that the choice is remembered in law, in part sizes, for ever. "A law difference this cheap proves
  nothing about memory" contradicts the program's earlier measures of memory as information in one free
  history (FIRST-USE-20261215-001, CHOOSE-A-PART-20261215-001, RELATION-GROWTH-20261215-001). It should be
  reconciled with them or dropped.

### The undecided pairs, the readers, and the scaffolds

* **The five undecided pairs are not fixed pairs.** All join, as shown above.
* **The paid end is the readers' loss; see (c).** A test that could tell "the branches have become alike"
  from "the readers are gone" needs a reading on carriers born after the choice. One example is the
  DRAWN-CHOICE spending's copies and reader, applied at a late checkpoint. By the advisor's argument, such a
  reading in a settled state reads part structure, and part structure differs in law (the urn).
* **Model or scaffold.** I agree with the finding's scaffold table, with three additions:
  * The fast end of the paid difference is about the reading, the four outputs alive at the choice: a
    scaffold.
  * The joinability result is about the law. The move rules are proved from the update and checked by names,
    but the test is limited to pure moves, to first-settled states, and to descendants with the exterior
    coupled.
  * The urn's lasting difference is about the law, and general to any choice that splits parts differently.
  * Everything rests on the supplied S with the across copy (not varied).

### Words

* "Parity part" and "starting part" are defined, built from glossary words, and clash with nothing. Add them
  to the glossary if they are kept.
* **"Settled"** already has its plain sense in the guide: a distinction "is settled" (glossary, "Phase"), and
  "not settled" means undecided. "Settled state" for "every descendant part a parity part" gives the word a
  second meaning. Suggest "guard-free state" or "all-parity state".
* **"Shape"** is reserved for the owner's own words (glossary, "One word, one meaning"). The finding uses
  "shape" for the lists up to shift and renaming of lineages, and also "list shapes" and "shape laws". Use
  "pattern of the lists" or "the lists up to renaming".
* **"Depth"** is a glossary entry with another meaning (how much of a pattern an observer must hold). "Depth
  8" of the search should read "8 rounds".
* "Translation" of lists: "shift" was the DRAWN-CHOICE word.
* "Unusually tight sample": name the weighting (under the frozen weighting's urn law).
* "Exterior" and "route" are inherited from the records; no word from a space of two or three dimensions is
  used for the program's own objects. "Issue" is said once, and "knot" is not used. "Pólya urn", "universal
  reduction" and "coupling" are marked as the literature's.

### Prior work

I ran `track.py objects` for "parity part", "joinable", "memory lifetime", "Polya urn", "coupling", "settled
state", "fixing draw", "erasing draw", "free continuation" and "renaming joins", until 2026-12-18, excluding
the study. Relevant records:

* FIRST-USE-20261215-001: one free history reveals more than 0.30 bits per prepared choice after complete
  replacement; "eventually all settings still possible give the same predictions"; a maximal coupling.
* CHOOSE-A-PART-20261215-001: later payments carry information beyond all opening part sizes, after erasing
  the opening names.
* CHANGING-ODDS-20261214-001: choices in separate parts couple by size.
* RELATION-GROWTH-20261215-001: collective memory in bits.

These measure memory in law and bear directly on (b). The finding cites none of them. Nothing found
anticipates the exact labels or the joinability of parity parts.

### Publication hold

These are exact computations and samples under a declared weighting on one supplied state of the law. Nothing
bears on SAT, factoring or cryptography.

## Position and next step

| Scope | Verdict | Why |
|---|---|---|
| This attempt: referee check of MEMORY-LIFETIME | **Status:** Successful | every claim reproduced; the 5 undecided pairs resolved; three narrowings |
| Local direction: lifetime of the drawn-choice memory under free draws | Continue | the paid trace's life is measured; memory in law, and memory after turnover, are not |
| Broader exploration: G19's Memory (B508) under free growth | Known alternatives | the in-law measures of FIRST-USE and CHOOSE-A-PART apply here |
| Long-term goal: G19 What can growth discover about itself? | Partial evidence | not fixed in any table invariant; remembered in law; the old carriers' readings end fast |

**Next step:** Research directions — selected: #1 (the advisor's ranking at the close governs; this is the referee's view)

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
|---|---|---|---|---|---|
| 1 | Memory in law: total variation, or bits, between the branches' laws of the table up to renaming after k descendant draws | 3/3 — Barrier | 2/3 — Testable | compute it exactly at the parity-part level for k ≤ 4, then sample → it levels off above zero, or falls to zero | Selected |
| 2 | A reading on carriers born after the choice at a late checkpoint (B508 after turnover) | 3/3 — Barrier | 2/3 — Testable | a spending and a reader on new names at 2,000 draws in the 32 runs → a paid difference in law, or none | Alternative |
| 3 | Proof that pure moves join every pair of guard-free states with equal names (and equal conserved count) | 1/3 — Incremental | 2/3 — Testable | a normal form reached from every parity part → proof, or a pair no route joins | Alternative |
| 4 | Text fixes: route ranges, the five pairs, the plain-words line, the words above | 1/3 — Incremental | 3/3 — Ready | edit finding and preregistration notes → done | Alternative |

**Corrections:** none to published records by the referee; the study is not yet committed, so the fixes above
are edits before its commit. The author's logged item (the advisor's DRAWN-CHOICE close claim "free growth
more often fixes than erases, for good"): I agree, Narrowing.

**Goals:** G19 (B508, B510): referee confirms "not fixed" as reachability and adds that the memory lasts in law.

**Assumptions:** none new. As in the study, I compared descendant tables with the exterior coupled for pairs from
different runs. This is a declared reading: their exteriors differ.

**Scaffolds:** none added to the model. The referee's search limit (9 stored rounds, the 10th streamed) is a
bound of the test. Every joining it found was replayed by names.
