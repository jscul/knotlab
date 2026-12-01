# Independent referee report on later growth under the meeting rule

**Confirmed with fixes. No Block on the crossing result.**

The sign first appears at round eight on **15 of 232 continuing starts** under the registered newest-choice rule. All 15 contain the same 18-law pattern. That isolated pattern can supply three compatible crossing triples and **can never supply a fourth**, at any finite length. The complete grown stages also have a ceiling of three over the rounds checked. [Stage recount](recount_summary.json) · [All-length proof](pattern.md)

## What holds

**Sample and sign.** The earlier sample drew 1,000 of 7,075 census entries at seed 20261202. Of the 245 newest-choice starts with a sufficient first layer needing a birth by round six, 13 stopped before round seven. The recorded growth engine reproduced all 1,392 later newest-choice stages and the 12 stages of the by-count, changed-release comparison. The independent reader matched all 1,288 archived triple inventories and all four recorded block/pair fields. Reading the omitted 116 stages, on 64–96 distinctions, added 105,285 strict triples. The full count is 724,892. [Sample and growth](panel.json) · [Independent reader](recount_method.md)

A block holds three distinctions, at most one from each raw law. A strict bound triple consists of three disjoint blocks whose majorities allow exactly the six unequal words, with no majority determined by any single law. A sign is two such triples sharing one whole block, with the other four blocks mutually disjoint.

| Round | Newest-choice stages originally read | Original sign stages | Added above 63 | Complete sign stages out of 232 | Pairs per positive stage |
| --- | ---: | ---: | ---: | ---: | ---: |
| 7 | 232 | 0 | 0 | 0 | 0 |
| 8 | 231 | 14 | 1 | 15 | 8 |
| 9 | 220 | 13 | 2 | 15 | 36 |
| 10 | 220 | 13 | 2 | 15 | 96 |
| 11 | 189 | 8 | 7 | 15 | 200 |
| 12 | 184 | 8 | 7 | 15 | 360 |

The same 15 starts supply all 10,500 pairs. The additional round-eight start is five-knot census entry 1565, whose stage has 68 distinctions. [Counts by round and start](recount_summary.json)

**Why the counts agree.** Two start laws are `(a,b,c)` and `(b,u₀,v₀)`. The first two offshoots take *a* and make `(a,u₀,u₁)` and `(a,v₀,v₁)`. At every subsequent level *t*, the laws are `(uₜ₋₁,vₜ₋₂,uₜ)` and `(vₜ₋₁,uₜ₋₂,vₜ)`. All 360 births across the 15 histories have these parents, loose distinctions, takes and fresh distinctions. Growth needs the surrounding start for the first take, since another start law must also hold *a*. The complete round-eight stages are pairwise different up to renaming. [Birth records](births.json) · [Whole-stage comparison](whole_stages.json)

At round eight the 18 laws suffice for the eight named sign pairs. Deleting any one of the 18, even with the rest of the grown stage present, loses at least one of them. At level *r* ≥ 8 the isolated pattern has exactly **2(r−6)²(r−7)** pairs. The factor two chooses the shared block. Three later members can be chosen subject to one forbidden equality. These choices reproduce the identities of every sign pair in all 75 grown newest-choice stages. [Minimal supports](pattern_counts.json) · [Named pair comparisons](pattern_compare.json)

**Why a fourth is impossible in the isolated pattern.** Two independent finite-state calculations exhausted all lengths. Every compatible pair sharing one block has the displayed form. No two distinct compatible triples share two blocks. Each grouping admits at most one triple of each of the two displayed kinds. Any further triple meeting either seed triple would therefore have to be another displayed triple in the same grouping. A third through their sign must therefore use three new blocks. Two further triples disjoint from the original five blocks would have to fit into four remaining slots, which requires at least two shared blocks. Four triples without a sign would need twelve slots. The two calculations reached the same 6,989 and 799 states for the one- and two-shared-block questions. [Proof and controls](pattern.md) · [Fixed-point counts](pattern_fourth_result.json)

The ceiling is attained. At level 12, 96 of 360 isolated sign pairs admit a third, using eight blocks. None of those placements accepts a ninth structurally strict block at that level. A complete nine-block placement exists at level 13. These are properties of the isolated laws. On full grown stages the number of three-triple sets through signs already ranges from two to eight at round ten, even though all have 96 pairs. [Isolated counts](pattern_isolated.json) · [Full-stage counts](crossing_counts.json)

**Crossing search.** A placement uses at most three disjoint blocks per group and puts one block from each triple in each group. At a sign there are exactly two placements up to renaming. Trying both, then every compatible extension, is exhaustive for sets containing that sign. The seed is necessary. In a sign-free family, triples sharing two readings vary in only one group. Distinct such families use disjoint slots. One can set one common reading per family to one in separate groups and all others to zero. Every triple is unequal and the top is 000. Counting all 134,217,728 crossing families confirms the argument. The six unequal top words always lift by making each group constant, so the original pruning test for losing one could never fire. [Proof and exhaustive count](crossing_method.md)

A stronger obstruction holds. A binding needs **two jointly placeable sign-bearing blocks**. On each newest-choice positive stage the only two such candidates share two raw distinctions. On the six changed-release positive stages there is one candidate or all candidates share (9,12). Summing within stages, the search found 28,252 sign pairs and 10,816 distinct compatible three-triple sets through a sign. There were zero compatible four-triple sets anywhere and zero crossing bindings. Of the 75 newest-choice sign stages, the maximum **through a sign** is three on 45 and two on 30. The maximum **anywhere** is three on 71 and two on four. On each of the 81 positive grown stages, a maximum through a sign extends to a full nine-block grouping. All nine lower and three upper readings pass single-law ambiguity there. Each of these groupings realizes all eight top words. [Complete grouping witnesses](crossing_completion.json) · [Structural obstruction](recount_method.md) · [Per-stage maxima](crossing_counts.json)

**Actual stage states.** Only 615 of 1,404 stages admit three disjoint strict bound triples, all under newest choice. Using those triples as the three upper groups, all **240,730,237** choices realize **all eight top words**. On the 81 sign-positive stages, all 280 regroupings of each of 2,441,404 such choices admit an equal top. Allowing arbitrary structurally strict blocks, 34,290,480 sampled grouping examinations also yielded equal-top witnesses. The built 39-law control binds on actual states in ten of its 280 groupings. Crossing triples alone explain zero of those ten. [Actual-state counts, coverage and control](actual_method.md)

For the 35-distinction round-eight stage grown from five-knot census entry 1598, an exact test covers all eight signs and both placements per sign. Whichever four structurally strict disjoint blocks complete the placement, an allowed raw state gives an equal top. Testing the first placement on each of the 14 other starts settled two more. The other 12 reached a search limit. The same test recovered a binding on the 39-law control needing every law. [All 16 placements](fillers_stage.json) · [First placement per history](fillers_first.json) · [Positive control](fillers_control.json)

**Changed release and built controls.** By-count growth on five-knot census entry 1297 gives 31 strict triples and no sign at round six under ordinary release. Holding gives 97 triples and ten signs, all at (9,12,27). The 13 participating rosters each bind by their individually needed laws alone. Round seven has zero signs. Rounds eight through twelve give 883, 2,763, 3,680, 4,556 and 5,860. The single five-knot control has two strict triples and no sign. Two copies sharing one block have 16 triples, eight signs and maximum two through a sign. Their 15 distinctions cannot support a complete 27-distinction grouping. The 36- and 24-knot controls give 128 and eight binding sets, respectively. Each has a maximum of six compatible triples, and every binding set attains it. The latter completes the originally omitted control. [Release witness](release_pair.json) · [Built controls](crossing_controls.json)

## The fixes

1. **Narrowing · Denominators and reading.** In the decision, “on all 62 stages with the sign” and “three triples (33 stages), and two on the rest” pool two settings. Use **“56 capped newest-choice stages, with three through a sign on 29, plus six changed-release stages, with three on four.”** The plain screen finished 47 of 62 and ran zero exact candidate checks. The seeded screen finished all 62. In the goals row and ticket, replace “The second layer still does not form through round 12” and “no second layer through round 12” with **“No set of crossing strict triples binds the top on otherwise free readings on the tested histories through round 12.”** The object entry's 1,288 reads comprise 1,276 newest-choice and 12 changed-release stages. [Decision](../decision.md) · [Goals row](../../../docs/RESEARCH_GOALS.md) · [Ticket](../../../tickets/ONE-BLOCK-20261201-001.json) · [Object entry](../../../docs/OBJECTS.md) · [Archive counts](history.json)
2. **Narrowing · Interchangeability and holders.** Replace “In 88% the two triples have the same needed laws and differ only by interchangeable members of the other blocks” with **“In 2,811,817 of 3,208,272 pairs (87.64%) the individually needed laws agree.”** In 2,391,427 of those pairs, differing holder counts already exclude a raw-law-preserving renaming. On five-knot census entry 1567, round two under the oldest choice, even a renaming of the allowed-state relation cannot exchange the exhibited rosters. The weighting is one per pair per stage appearance across five earlier settings. Of 5,506,517 pairs in total, 3,208,272 share exactly one whole block, and 1,156 overlap on just one more distinction. The largest holder count in that extra overlap ranges from two to 20. Replace “so no single hub explains the overlap” with **“A distinction belongs to every such overlap on 712 of 1,818 contributing stages. On 1,106 the intersection is empty.”** [Decision](../decision.md) · [Counts and counterexample](anatomy_pairs.json)
3. **Narrowing · Minimum binding sizes.** Replace “binding needs four (the parity pattern) or five (holding all nine readings)” with **“Every crossing binding needs at least four triples. Using all nine readings needs at least five.”** There are 54 binding four-triple sets and 378 binding five-triple sets using all nine readings. There are also 324 minimal six-triple bindings on seven readings and 2,754 on eight. [Decision](../decision.md) · [Enumeration](crossing_patterns.json) · [Earlier examples](../../OUTSIDE-TAKE-20261201-001/referee-R1/upper_notes.md)
4. **Not a block · Chain coverage and replay.** The decision's “at any length from 7 to 40 laws” originally covered 7–30, 35 and 40. Add the eight lengths filled by this review. Across all 34 integer lengths the chain gives 55,017 strict triples and zero signs among 3,565,702 one-block pairs. Lengths 7–11 cannot accommodate the five disjoint blocks of a sign. In the control runner, preserve `--four` before importing the seeded screen, which truncates the argument list. [Decision](../decision.md) · [Control runner](../seeded_controls.py) · [Argument handling](../screen_seeded.py) · [Chain recount](anatomy.md)
5. **Not a block · Pattern and title.** Replace “Which sub-pattern it is has not been isolated” in the decision with **“Two offshoots per round give the paired laws above. By themselves they admit at most three compatible triples at any length.”** Replace the method and ticket title “Why grown bound triples never share exactly one block, which every second layer needs” with **“When grown bound triples share exactly one block under the newest choice.”** [Decision](../decision.md) · [Method](../README.md) · [Ticket](../../../tickets/ONE-BLOCK-20261201-001.json) · [Pattern proof](pattern.md)

**Prediction and credit.** The check was exploratory. Its first committed method accompanies its results, and the 63-distinction ceiling came from the earlier reader. The six-round absence, necessity of the sign, changed-release round-six witness and two-copy control belong to the earlier outside-taking review. The twice-stacked review distinguished the crossing and within-group readings. The parent-taking review had already shown that a shared-block flag alone overcounts. The later registered-rule sign and its round counts are the study's result. The isolated pattern and its all-length ceiling are referee findings. [Object-index searches](history.json) · [Outside-taking review](../../OUTSIDE-TAKE-20261201-001/referee-R1/report.md) · [Twice-stacked review](../../TWO-STACK-20261130-001/referee-R1/report.md) · [Parent-taking review](../../HOLDER-LAW-20261201-001/referee-R1/report.md)

## What was not run

Later newest-choice growth on the other 6,830 census starts, and full growth histories beyond round twelve, were not run. The changed-release comparison covers one selected history. An exhaustive arbitrary nine-block search on all grown stages was not run. Sampled groupings and unfinished placement searches leave that question open. The all-length ceiling applies to the isolated paired laws.

## How it was checked

From the repository root, run `bash research/ONE-BLOCK-20261201-001/referee-R1/replay.sh`. The new strict reader starts from raw laws and agreed with literal truth tables on 71,828 eligible rosters across 30 controls. Separate programs check crossing placement, actual top words, and the all-length pattern. The growth replay reuses the recorded `pm.py`. Six-round pair anatomy uses the earlier saved rosters and needed-law lists as data. Its counterexample was checked from raw states. Substantial computations began with timed pilots. [Replay commands](replay.sh) · [Lower reader](recount_method.md) · [Crossing reader](crossing_method.md) · [Actual-state reader](actual_method.md) · [Arbitrary-filler search](fillers.py) · [Pattern proof](pattern.md)

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| Closed exploratory check | **Status:** Confirmed with fixes | All archived inventories match and all wide stages are read |
| Paired-law pattern | Settled | Its compatible crossing sets have size at most three |
| Actual grown stages | Partly settled | All within-group choices allow eight top words |
| G18, comparing growth laws | Obstruction learned | Crossing binding needs jointly placeable sign-bearing blocks |

**Next step:** Research directions — selected #1 for a separate study.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Seek two disjoint sign-bearing blocks under a changed rule | 2/3 | 3/3 | Compare matched histories → first jointly placeable pair or sample end | Selected · deferred |
| 2 | Test other sources of actual-state binding | 2/3 | 2/3 | Exhaust one unresolved nine-block case → a binding or equal-top witnesses | Alternative · deferred |

The first direction tests a condition all 81 sign stages fail. The second has a positive control and a larger search space. This referee assignment ends with the closed-study review.

**Corrections:** Three narrowings and two coverage, wording or replay fixes above.  
**Goals:** The proposed G18 wording scopes the obstruction to the tested histories and reading.  
**Assumptions:** Unsigned not-all-equal laws and the registered crossing reading on otherwise free readings.  
**Scaffolds:** Choice of the newest eligible distinction, release treatment, selected first-layer starts, round bound and supplied block grouping.
