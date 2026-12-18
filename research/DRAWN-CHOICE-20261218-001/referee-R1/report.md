# Referee R1: DRAWN-CHOICE-20261218-001 (memory of a choice the law draws)

**Verdict: upheld, with three narrowings and no block.** I wrote my own code and reproduced every number of claims 1, 3 and 4 and every control of claim 2 exactly. That covers 15 cases, and every field I compared equals the author's files. The code imports only the law `words.py`, checked first against literal tables. The narrowings are these.

* **(a) The within copies remove only the paid verdict.** The within-copy controls (wT; UP-within against UQ-within) remove the *paid-verdict* difference, not the difference itself. The readers' prices, the parts and an unmarked chance still differ, so the scaffold row "wT: the difference disappears" says too much.
* **(b) "Short-lived" was never computed.** The finding says "short-lived under free growth" but computes no free growth. I computed the first free draw after the choice, under the frozen weighting.
  * It erases the difference with chance 64/1,419 in branch 1 and 16/1,881 in branch 2.
  * Under every coupling of the two continuations, the chance that they coincide after one more draw each is at most 16/1,881.
* **(c) The shape is not new.** The same shape, output lists {00, 10, 01} against {00, 01} surviving complete replacement and erased by one common use, was found on two *prescribed* histories in KEEP-TRIPLES-20261215-001. What is new here is that the two histories are two outcomes of one draw at one state, spent by one written rule.

Nothing bears on SAT, factoring or cryptography.

## Claims and verdicts

| # | Claim (brief) | Verdict | Referee evidence |
|---|---|---|---|
| 1 | At S (392 names; the 88 descendants one part; every pair at 1/17,052), branch 1 = (490, 514), branch 2 = (490, 538). Each branch spends the 92 names in 53 legal payments. The reader pays on Q's and R's newest outputs in branch 1 and only on R's in branch 2. No renaming matches (128 computed). Prices, parts and counts differ. All 11 predictions held, with the stated totals | **Upheld** (exact rerun) | `code/cases.py`, `out/case_UP.json.gz`, `out/case_UQ.json.gz`, `out/compare.json` |
| 2 | Rests on scaffolds: wT gives no paid difference; the within spending gives equal verdicts with different prices; (562, 579) makes the branches coincide. The order, the reader and a second pair per class do not matter | **Upheld, narrowed** (a): wT and the within spending remove the paid verdict only; the tables and prices still differ | the same files; `out/swaps.json` |
| 3 | The advisor's hand claims: 540 of 924; 2,804/17,052 = 701/4,263; 128 renamings; the UU/QQ count claim fails | **Upheld** | `code/claims.py`, `out/claims.json`; UU/QQ in `out/compare.json` |
| 4 | The deviations do not change the verdict; the 304 exterior names cannot carry the difference | **Upheld** | freeze hashes match; exterior node identical in all 15 cases |

## What I ran

All runs were under `systemd-run --user --scope -q -p MemoryMax=8G`. The largest peak was 6.5 GB (wT-UP), and no run took over 5 minutes.

* `code/law_check.py` → `out/law_check.json` (279 s): **the law against literal tables.**
  * Literal sets of missing words (as integers), updated by the records' definition of a payment.
  * Compared with `words.py` on 23 states: the seed, every one of its 28 pairs paid, the preparation's first three payments, and six random legal routes of three payments (seed 20261218). The largest table has 417,600 missing words on 20 names.
  * Whole word sets, legality of every pair, degrees and eligible counts all agree.
  * On states of up to 16 names, legality was tested by the full literal update for every pair. On the 20-name states it was tested by "two missing words differ exactly at x, y" for every pair, which is equivalent because mixed sixes of both parities exist, plus 12 full updates each.
* `code/claims.py` → `out/claims.json` (71 s, 1.8 GB): **the state at the choice.**
  * S is rebuilt from `collect.json`'s 80 payments of history 1; each named price equals the record.
  * Then the transfer as tabled in FOUR-RECEIVERS `turnover.md`; all 16 prices equal its table.
  * Claim 3, the renamings, and the classes of pairs.
* `code/cases.py` → `out/case_*.json.gz` (15 cases, each 7–47 s): **the branches and controls.**
  * The spending is written by me from the preregistration's text.
  * Readers, the five-payment test and the QR/RQ sequences are coded from their record definitions.
* `code/compare.py` → `out/compare.json`: **the comparisons, and field-by-field agreement with `bench/out/case_*.json`.**
  * All 15 cases agree on verdicts, reader prices, parts, word counts, totals, newest-output lists, the spending's pairs and price, and the parity vectors.
* `code/swaps.py` → `out/swaps.json`: **transpositions.**
  * Tested just after the choice in UP, UQ, UU and QQ, and after the two payments of UP-R and UQ-R.
  * A transposition keeps the table exactly when both names lie in one group (the author's added `swap_check.py`, reproduced).
* `code/erase.py` → `out/erase.json` (20 s): **added check.**
  * Every legal next draw among the descendants just after the choice, one per pair of groups.
  * For each, whether the table becomes a renaming of some one-draw continuation of the other branch.

## Details

### The state at the choice and claim 3

* **The state S.** S has:
  * 392 living names, all eligible, and 7,172 legal pairs;
  * parts 2×4, 6×6, 26×10 and 88, each part complete;
  * degree 87 for every one of the 88, so every pair inside costs 1/17,052 (1/7,172 uniform over legal pairs).
* **The table on the 88.** The table on the 88 is every mixed word of its 5,376 parity vectors over the 16 groups. This is an exact count: 10,972,037,895,634,800,000,000,000 at one exterior, equal to `turnover.md`.
* **The lists.** The lists are the six collected ones.
* **The 3,828 pairs.** Each pair was paid, and its kept lists were pulled back from every missing word after it.
  * **Inside one issue:** 540 of the 924 keep the six. The 384 others keep only the lists with that issue odd: 120 with A5–D, 120 with B5–D and 144 with C–D.
  * **Across issues:** the rule "σ kept iff σ + e_i + e_j is a list" holds for all 2,904 pairs.
  * **Classes across issues:** 484 pairs each, as claimed.
* **The chance the first draw changes the lists:** 2,804/17,052 = 701/4,263, not 2,420/17,052.

### The renamings, and whether the test is the right one

* **Every renaming of names carries groups onto groups.**
  * The 200 transpositions inside a group keep the table, and none of the 3,628 across groups does.
  * If g is a renaming and x, y lie in one group, then g(x y)g⁻¹ = (g(x) g(y)) also keeps the table. So g carries groups into groups, and by the same argument for g⁻¹, onto them.
  * A renaming keeps parts, and the 88 form the only part of that size.
* **The group-level search.**
  * Since the table is every mixed word of its vectors, the renamings of the descendant factor are the size-keeping group permutations that keep the vector set (I find **128**), composed with any permutation inside groups.
  * The 128 are generated by A5 ↔ B5 in each issue, U ↔ P with Q ↔ R, and U's output with P's alone (closure checked).
  * Their action on the outputs, and on the issues of the companions, is the four-element group of U ↔ P and Q ↔ R.
  * There are 33 classes of group pairs, holding 3,828 pairs in all. Branch 1's class has 100 pairs and branch 2's has 400.
* **Renamings of the whole table, with complements.**
  * Complementing every name of a six (C or D), or of A5 ∪ B5 of one issue, also keeps S's table. This follows from the form: a mixed word of parity b on n names goes to one of parity b + n.
  * But these maps fix every group, so they do not change the action on the outputs.
* **Why the outcome is robust.** The paying count is 2 against 1, so no bijection of the outputs at all matches the verdicts. The tables themselves are no renamings of each other:
  * just after the choice (parts 44, 36, 6, 6 against 58, 16, 6, 6, 6);
  * after the spending (124, 100, 16, 16, 6 × 8 against 162, 40, 16, 16, 16, 6 × 9).

  Parts are kept by every renaming of names and by every complement of names. So "differs" holds under every reading of "renaming": names, groups, or the whole table. The verdict test is the weakest valid one, and the result does not depend on the choice.
* **The readers depend on the record.** The readers are aimed at sixes the record designates (the newest outputs). An observation that needs no names also differs: the chance under the frozen weighting that the first drawn name lies in the largest part is 31/152 against 81/304 after the spending (608 living in both).
* **B508's stop speaks of "the two resulting laws of the observation".** This study compares one supplied route per branch, with every competitor priced. That is a finite case, as the finding says, not a comparison of the laws of free continuation.

### The two branches and the controls (all reproduced exactly)

**The two branches:**
* **The drawn pairs.** Both are legal at 1/17,052. The parts just after are 44, 36, 6, 6 against 58, 16, 6, 6, 6, and the outputs allow 0000, 0001, 0010 against 0000, 0001.
* **The spending.** There are 53 legal payments in each branch, per-issue counts 12/15/13/13 and 12/13/15/13, and all 92 names are spent. The exterior is the same diagram node as at S.
* **The totals.** 0101, 0110, 1001, 1010 against 0101, 0110, 1100, 1111.
* **The verdicts.** Refused, refused, pays, pays against refused, refused, refused, pays. The paying readers cost 1/2,453,699,175,464,275,200 (Q and R) against 1/6,898,426,611,101,625,600 (R). The refusals are (614, 915) at 11 against 5 partners.
* **The second readers.** The five-payment test agrees. Q then R and R then Q are both refused at payment 8.

**The controls:**
* **UP2/UQ2 and the reverse order** give 2 against 1. In UR, Q's reader pays, and it matches UQ by a found group bijection exchanging Q's groups with R's.
* **UP-R against UQ-R.**
  * (562, 579) costs 1/8,514 against 1/11,286.
  * Just after it, both tables are every mixed word of their vectors, and a group bijection carries one onto the other. It exchanges P's companion groups with Q's.
  * Every transposition check holds, so this is a renaming of the table.
  * Every reader is refused in both branches. The parts, counts and spending prices after the spending are equal.
* **UU against QQ.**
  * The counts are equal: 1.5361 × 10²⁶ just after and 6.9711 × 10⁸⁶ after the spending. So the advisor's pre-freeze claim fails.
  * My colour refinement of the groups already separates the two vector sets, so no group bijection exists. With the transposition check, no renaming exists either. My search took under a second where the frozen one took 1,332 s.

### Press 1: a choice the law draws, or one the study supplies?

**Drawn, at a supplied state.** Both pairs are legal at one state, with positive chance under the frozen weighting (1/17,052 each) and under a weighting uniform over legal pairs (1/7,172). They lie in different renaming classes.

But S itself is supplied: the preparation's named price is 4.0 × 10⁻²⁶⁴ and the transfer's 7.1 × 10⁻⁶⁴ (records). The study also selects two of the draw's outcome classes. Under the frozen weighting:
* the draw lands in branch 1's class with chance 100/17,052 and in branch 2's with 400/17,052;
* 304/392 of its chance goes to exterior pairs, which leave the descendants as they are.

### Press 2: what rests on the supplied preparation, transfer and spending

* **The preparation** supplies the six lists. Without "U and P never odd together" the two classes would not differ. It was not varied.
* **The transfer's across copy** supplies the fixed signs on the newest outputs, and so the *paid* difference. But in wT:
  * the tables still differ (parts just after 48, 44 against 70, 22; after the spending 140, 120, 18, 18 against 190, 70, 18, 18);
  * the readers' prices differ under every renaming of the outputs. In wT-UP, U and P cost 1/2,052,344,667,128,313,600 and Q and R 1/3,718,504,638,161,913,600. In wT-UQ, U, Q and R cost 1/12,173,195,717,009,913,600 and P 1/264,771,296,888,313,600;
  * the largest-part chance is 7/30 against 19/60.
* **The spending's across copy** is needed for the paid verdict only, not for the difference itself.
  * In UP-within, Q's and R's readers cost exactly branch 1's prices, and U's and P's 1/4,462,504,443,936,000. In UQ-within, R's reader costs exactly branch 2's price.
  * The largest-part chance is still 31/152 against 81/304.
* **The spending schedule.**
  * Every payment lies inside one group's descendants, a kind that by Lemma 3 carries the groups' parity vectors unchanged. So "every name spent" replaces the names but passes on, by construction, the relation that holds the difference.
  * That is fair to B508's wording: the names are the carriers. But the schedule was chosen so that no erasing pair is drawn.
  * It is one written rule in both branches, yet its named price differs by a factor of 7,090: 6.15 × 10⁻²¹⁷ against 4.36 × 10⁻²¹³.

### Press 3: what "memory" means when one drawn payment erases it

The difference is a difference between two tables that are not renamings of each other. It lasts until a draw makes them renamings. I computed the first free draw after the choice, under the frozen weighting, over every legal descendant pair (`out/erase.json`):

* **Branch 1.** 384 pairs in 12 classes erase the difference, chance 64/1,419 ≈ 0.045. Each is a companion of Q or R with a name of Q's or R's output.
  * 192 of these change no lineage list: a companion of Q with a name of R's output, and the like.
  * So the lists a pair keeps are not the test of erasure. In branch 1 the table also allows exchanging Q's output with R's alone. I checked this on the parity vectors just after the choice, where the table is every mixed word of them. Branch 2's table does not allow it.
* **Branch 2.** Only the 96 pairs of an R companion with a name of R's output erase, chance 16/1,881 ≈ 0.0085.
* **The rest.** Every other descendant draw leaves part sizes that no one-draw continuation of the other branch has. Exterior draws (304/396) leave the descendants untouched.
* **Under coupling.** Under every coupling of the two continuations, the chance that they coincide up to renaming after one more draw each is at most 16/1,881. This is the overlap bound, Σ min(p₁, p₂), of the literature's maximal coupling.

So the finding's "short-lived under free growth" has no computation and no weighting behind it. The one-step erasure chances are small, and the lifetime under free growth is open: whether an erasing draw must eventually come is the advisor's direction 2. The open question is stated in the same form in KEEP-TRIPLES `answers/turnover.md`: "whether such a common erasing cross must occur under indefinite free growth remains open".

### Prior work

`track.py objects` for "drawn choice", "memory of a choice", "survives replacement", "coupling time", "lists only shrink" and "B508", until 2026-12-18 and excluding this study.

* **The closest is KEEP-TRIPLES-20261215-001/11** and its `answers/turnover.md`. There, two jointly changed (prescribed) histories have all their originals spent. The difference survives on two fresh sixes, with lists 00, 10, 01 against 00, 01, the shape found here. One common first use erases it: 452 of 465 offers at the cut.
* **Also related:** RELATION-GROWTH-20261215-001/4 (a first detectable anonymous choice, without replacement). FOUR-RECEIVERS `turnover.md`, "The registered controls", already computed the two companion payments' parts and output lists.

The finding should cite KEEP-TRIPLES once and say what it adds: the two histories are two outcomes of one draw at one state, one written rule spends both, and the reading is paid. With that, "the first case of B508 in which the earlier choice is drawn by the law" can stand.

### Words

No words from a space of two or three dimensions for the program's objects. "Orbits" and "coupling time" are each marked once as the literature's. Two small points:

* "Branch" also names a world branch in the program's modal doctrine (AGENTS.md); "continuation" would avoid the second meaning.
* "The memory is real" uses a word the modal doctrine protects ("co-real"); "present" says it plainly.

### Publication hold

This is an exact finite computation on one supplied state. Nothing here amounts to a method for SAT, factoring or cryptography.

## Position and next step

| Scope | Verdict | Why |
|---|---|---|
| This attempt: referee check of DRAWN-CHOICE | **Status:** Successful | every claim reproduced exactly; three narrowings |
| Local direction: supplied spending after a drawn choice | practically exhausted | a corollary of Lemmas 3–4 once the schedule avoids erasing pairs |
| Broader exploration: G19 memory under free growth | searching | the difference's lifetime under free draws is open |
| Long-term goal: G19 What can growth discover about itself? (B508) | Capability gained (finite case) | a drawn choice outlasts every name alive at it on one supplied route |

**Next step:** Research directions — selected: #1 (the advisor's ranking at the close governs; this is the referee's view of which check comes first)

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
|---|---|---|---|---|---|
| 1 | Lifetime of the difference under free draws (advisor's direction 2) | 3/3 — B508 without a supplied schedule | 2/3 — the one-step classes are computed | carry the class computation of `erase.py` over a few free draws → coincidence chance found, or the classes grow past a stated bound | Selected · awaiting go-ahead |
| 2 | Restate the scaffold rows with the unmarked largest-part observation | 1/3 — wording | 3/3 — numbers in hand | edit the finding's scaffold table → done | Alternative · deferred |

**Corrections:** (to log in `docs/CORRECTIONS.md`; I may not write outside this folder)
* **Narrowing.** "wT: the difference disappears" should read "the paid-verdict difference disappears; tables and readers' prices still differ".
* **Narrowing.** "short-lived under free growth" is not computed. The first free draw erases with chance 64/1,419 (branch 1) or 16/1,881 (branch 2) under the frozen weighting.
* **Narrowing.** Novelty: cite KEEP-TRIPLES-20261215-001 for survival through complete replacement and erasure by one common use.
* **Not a block.** "One of 96 such legal pairs" is branch 2's erasing class; branch 1's has 384 pairs.

**Goals:** G19 (B508): a finite case for a drawn choice, upheld. The lifetime under free growth is unassessed.

**Assumptions:** none new. The referee used the study's frozen weighting and renaming notion, and also tested names with complements.

**Scaffolds:** none added by the referee. The study's own (the preparation, the transfer, the spending rule, the reader) are tested as reported above.
