
## Foundations check (ticket F, entry B543): files `foundation_*`

An independent check of `minimum.md` and `pairs.md`. It was written blind from the frozen `principle.md`, the law as the records state it and the baseline `counts.md`, and it imports none of the authors' modules, `compare.py`, `collection.py` or `check.py`. The review note is [`../review/foundation.md`](../review/foundation.md). Every probability is an exact rational.

| File | What it computes | Result file |
| --- | --- | --- |
| `foundation_law.py` | law module: forward literal tables, the backward evaluator, legal pairs, exact prices, literal twins, the minimum-word decoder | — |
| `foundation_subspaces.py` | every proper subspace of the even words containing the all-ones word, orbits under permutations of names, generation by weight-two words | — |
| `foundation_backward.py` | forward tables against the backward evaluator on random legal histories (seed 20261216) | `foundation_backward.json` |
| `foundation_seedcert.py` | the two-equation seed certificate on every partition and tuple of group sums, 4, 6 and 8 names | `foundation_seedcert.json` |
| `foundation_class.py` | every legal sequence up to the stated lengths, one subspace per class; least weight, decoder exactness | `foundation_class.json` |
| `foundation_formula.py` | the decoder's output against the table from \(E\setminus K^*\), and invariance under \(L^*\), on all states with \(L\ne K\) | `foundation_formula.json` |
| `foundation_criterion.py` | the authors' exactness criterion with locks against the literal decoder | `foundation_criterion.json` |
| `foundation_count.py` | finite ingredients of the count: product formula, \(d\ge2\), viable family size, uniqueness at \(d=2\), private signs | `foundation_count.json` |
| `foundation_private.py` | sign-zero witness on private records after a double of a pair | `foundation_private.json` |
| `foundation_lock.py` | shortest private lock of a paid pair | `foundation_lock.json` |
| `foundation_pairs.py` | the four eight-name tables: least words, offers, the second-draw chance, the separation, the five-payment erasure to 28 names, the four doubles | `foundation_pairs.json` |
| `foundation_bigdecoder.py` | the decoder by enumeration at the first three cuts of the erasure | `foundation_bigdecoder.json` |
| `foundation_compare.py` | further numbers stated by the authors (orbits of first payments, cut-one rows, four-fresh-name histories, reader steps, control steps, six-name seed) | `foundation_compare.json` |
| `foundation_ten.py` | ten names in groups 2, 2, 2, 4 | `foundation_ten.json` |

Commands, each from the repository root with `prlimit --as=8589934592 .venv/bin/python -B`, are listed at the end of the review note. `foundation_class.py` takes about 5 minutes on four cores, `foundation_formula.py` about 6.5 minutes, and the rest under a minute.

## Four-issue check (ticket A, entry B544): files `four_*`

An independent check of `collection.md`, `reading.md` and `controls.md`. It was written blind from the frozen `design.md` and the baseline records, and imports none of the authors' modules, `compare.py`, `collection.py` or `check.py`. The review note is [`../review/internal.md`](../review/internal.md). Every probability is an exact rational. Run each file from the repository root as `prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/<file>`; all together take about three minutes, and `four_compare.py` goes last.

| File | What it computes | Result file |
| --- | --- | --- |
| `four_law.py` | law module: a state as a product of parts, each part's table over classes of whole births (all zero, all one, mixed even, mixed odd); the two-filling update; legality by definition; menus, exact prices, origin multiplicities; finest decomposition into parts | — |
| `four_histories.py` | both registered histories from the seed, 80 payments each, with every step's parts, eligible names, degrees, named and origin prices | `four_histories.json` |
| `four_literal.py` | the class tables against literal tables of missing words: the opening (all words to 24 names, sampled at 28) and 40 random legal schedules (seed 20261216); menus by three tests; full one-letter erasures | `four_literal.json` |
| `four_reorder.py` | the reorder of the first history, renamed by birth rank, against the second: schedule identity, table identity on all parts, independence of all 405 exchanged pairs, the tables under rank names with P and Q exchanged | `four_reorder.json` |
| `four_sat.py` | backward check by a satisfiability solver on the system of rules: the receivers' sign lists on both histories and the table identity on 120 sampled words (seed 16122026) | `four_sat.json` |
| `four_ancestry.py` | payers of the four receiving payments and their births back to the seed, by rank and by lineage | `four_ancestry.json` |
| `four_readers.py` | single readers, U then P, U then Q, U then R with every competitor; the first menu difference; double prices after U is read odd | `four_readers.json` |
| `four_ordinary.py` | the ordinary rule with links (own reading of ISSUE-SIZE's design), with and without links and splitting, from the seed and from the actual parts | `four_ordinary.json` |
| `four_stages.py` | the stage statements: parts after payments 5 and 10, the three conversions, the guard at the first cross, the 448 vectors, the seed in four doubles, the two separate beds, the eight payers' factor, reading products | `four_stages.json` |
| `four_extra.py` | complete menus at every state; one sign left free (skip) with readings; the newest issue collected last and the two-draw record, by rank and by lineage | `four_extra.json` |
| `four_free.py` | one sign left free by skip and by replace, with the last trial's price | `four_free.json` |
| `four_kinds.py` | the two-holder kind of four-issue table (exactly one odd) | `four_kinds.json` |
| `four_variants.py` | the authors' five schedules for the criterion, a sixth and an eighth of this check's own | `four_variants.json` |
| `four_sat_eighth.py` | solver check of the eighth schedule and of the two-holder schedule | `four_sat_eighth.json` |
| `four_nine.py` | rank and lineage varied separately: nine runs | `four_nine.json` |
| `four_deeper.py` | one more conversion generation in both lineages | `four_deeper.json` |
| `four_compare.py` | number-by-number comparison with the authors' saved result files | `four_compare.json` |

### Foundations check, second pass (the advisor's answer to the author): files `foundation_*`

| File | What it computes | Result file |
| --- | --- | --- |
| `foundation_facts.py` | the three facts behind the merger-chance bound (sign zero, a changeable name, changeable internal partners), checked literally on every private record of pieces with 2 to 6 opening names | `foundation_facts.json` |
| `foundation_sixname.py` | the third piece of the six-name three-pair seed: lock criterion, merger offers and their chance, the stored and the advisor's tapes | `foundation_sixname.json` |
| `foundation_seeds6.py` | every six-name complement-closed even seed of least weight two, one per class: excess, partners, pieces, agreement at \(d=2\) | `foundation_seeds6.json` |
| `foundation_config6.py` | every piece configuration of those seeds: least number of ones, partner test for singletons, all-paid shapes | `foundation_config6.json` |
| `foundation_secondpass.py` | three pair doubles on T2, the twelve-word and nine-pair seeds, column statements at the seed, the ten-name lock clause, the sign-one wording | `foundation_secondpass.json` |

The review note's section "Second pass: the advisor's answer to the author" gives the commands and results.

### Foundations check, third pass (the revised notes): file `foundation_thirdpass.*`

| File | What it computes | Result file |
| --- | --- | --- |
| `foundation_thirdpass.py` | the new numbers of the revised `minimum.md`, `pairs.md` and `outside.json`, recomputed independently. It covers the root check and the Lemma 4 table under the authors' reduction (exchange of living names of one birth), plus the exact chance of each kind of first lock under the frozen draw; also the eighteen-word seed walk, first depths of partnerless names for all 155 six-name classes, the 174 class comparisons, the ten-name witness, the two tapes of Proposition C2, and second payments after the twelve-word seed | `foundation_thirdpass.json` |

## Turnover check (ticket B, entry B544): files `turn_*`

An independent check of `turnover.md`, `draw.md` and the entrance files (`entrance.md`, `entrance_advice.md`, `entrance_check.py`). It was written blind from the frozen `test.md`, the first test's notes with their check, and the copy record with its decision. It imports none of the authors' modules, none of the earlier thread's files, and never `entrance_check.py`. It imports `four_law.py` (to rebuild the collected cut, and as one of two engines after it) and `four_ordinary.py` (the ordinary rule), after checking `four_law.py` against literal tables in `turn_check_small.py`. The review note is [`../review/output.md`](../review/output.md). Every probability is an exact rational. Run each file from the repository root as `prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/<file>`, `turn_cut.py` first and `turn_compare.py` last; the commands and times are at the end of the review note.

| File | What it computes | Result file |
| --- | --- | --- |
| `turn_lib.py` | literal tables of missing words; the requirement moved backwards (exact test of single words); the system of rules from the original eight as a satisfiability query | — |
| `turn_block.py` | the requirement moved back to the collected cut over classes of whole births, block by block, composed through the collected lists; two lineages joined by one payment; legality by the two-words criterion | — |
| `turn_common.py` | the cut, the schedules, the composite engine on the family, supporting words | — |
| `turn_check_small.py` | the literal engine on the seed (126, 1,920, 27,900); `four_law.py`, the backward evaluator and the system of rules against literal tables on 104 random states (seed 20261216) | `turn_check_small.json` |
| `turn_cut.py` | the collected cut of the first history: parts, complete menus, the six lists, 68 words checked from the seed | `turn_cut.json` |
| `turn_onefamily.py` | (iii) the copy on one literal six of each sign, both choices of the third payment, every word of 22 names; the block engine against these tables | `turn_onefamily.json` |
| `turn_transfer.py` | (i) the sixteen payments, both engines; (ii) the lists, three ways, with supporting words checked from the seed; (iii) the actual state's table on each issue's 22 descendants at eight exteriors against the one-issue tables | `turn_transfer.json` |
| `turn_readings.py` | (iv) the readings; (vii) parts and pairs after U's output is read; (ix) the free draw in two readings and just after the transfer | `turn_readings.json` |
| `turn_variants.py` | (v) the other third payment, one copy at a time; (vi) the copy applied again to the outputs | `turn_variants.json` |
| `turn_companions.py` | (viii) one payment between companions of two issues, four pairs of names each, both engines; companion payments before the readings | `turn_companions.json` |
| `turn_ordinary.py` | the ordinary rule with links handed the law's parts after the transfer and after U's output is read | `turn_ordinary.json` |
| `turn_theorem.py` | the composition on every set of sign lists for two and three intact sixes, with and without an exterior (supplied starts); argument `a` or `b` with the kinds to run | `turn_theorem_a.json`, `turn_theorem_b.json` |
| `turn_starts.py` | full one-letter erasures of those supplied starts | `turn_starts.json` |
| `turn_lemma.py` | the class lemma on random representatives of every block used | `turn_lemma.json` |
| `turn_extra.py` | the second history; the last-birth control; parts after single readings; menus under exchanges of issues; readers on C; the ordinary rule from the cut; the five-payment counterexample; unions closed under going below | `turn_extra.json` |
| `turn_extra2.py` | vectors under the within choice; totals after the second replacement; complete menus after U's reading; family prices of the draw's second reading | `turn_extra2.json` |
| `turn_compare.py` | number-by-number comparison with `turnover.json`, `draw.json` and `entrance_check.json` (844 matched, 0 disagreements) | `turn_compare.json` |
