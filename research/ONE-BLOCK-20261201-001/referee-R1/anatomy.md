# Six-round pairs, bare chains and controls

**Confirmed with fixes.** The count of identical individually needed laws holds. The proposed interchangeability of the block members fails. The bare-chain zero holds at all 34 lengths after filling eight omissions from the archive.

## Six-round pairs

The population is the earlier completed outside-taking sample of 1,000 out of 7,075 census entries, drawn without replacement at seed 20261202, across five settings and up to six rounds. It has 24,443 form/start/round appearances, including the 452 elapsed-reader cases and 419 missing appearances recovered by the earlier referee. The count pools each unordered pair of distinct strict rosters within one appearance with weight one. There are 5,506,517 pairs across 1,893 appearances. Of these, 3,208,272 pairs across 1,818 appearances share exactly one whole block. Each pair still shares at least one distinction in the other blocks. In 1,156 pairs that remainder overlap contains just one distinction. The supporting appearances represent 550 form/start pairs and 280 distinct census entries. [Prior population and reader](../../OUTSIDE-TAKE-20261201-001/referee-R1/report.md) · [Recount](anatomy_pairs.json)

| Setting | Pairs with one shared block | Same individually needed laws | Share |
| --- | ---: | ---: | ---: |
| Oldest, arity floor | 2,605 | 1,530 | 58.73% |
| Newest, arity floor | 2,947,373 | 2,755,505 | 93.49% |
| By count, arity floor | 26,251 | 24,066 | 91.68% |
| Oldest, at least one fresh | 347 | 3 | 0.86% |
| Newest, at least one fresh | 231,696 | 30,713 | 13.26% |
| Pooled | 3,208,272 | 2,811,817 | 87.64% |

**Narrowing.** In the decision's “In 88% the two triples have the same needed laws and differ only by interchangeable members of the other blocks,” keep “2,811,817 of 3,208,272 pairs (87.64%, pooled across settings) have identical sets of individually needed laws.” Of those pairs, 2,391,427 have different multisets of holder counts within their respective blocks. That rules out mapping the rosters by renaming distinctions while preserving the raw laws, even if laws may permute. In two pairs, the identical individually needed laws suffice for neither roster. [Decision](../decision.md) · [Recount](anatomy_pairs.json)

On the second round from five-knot census entry 1567 under the oldest arity-floor setting, `[1,5,6] [0,4,7] [2,3,10]` and `[0,5,7] [1,6,8] [2,3,10]` each read all six unequal words and have ambiguity in all 48 combined single-law comparisons. Exhaustive deletions give needed laws `[0,1,2,5]` in both. The allowed state with ones exactly `{0,2,3,4}` yields `011` and `001`. Every alignment leaves those readings unequal on that state. Of all 2,592 distinction renamings that map the rosters, zero preserve the allowed-state relation. [Explicit witness](anatomy_pairs.json)

**Narrowing.** Replace “the most-held shared distinction has 2 to 20 holders, so no single hub explains the overlap” with “the maximum holder count among remainder overlaps ranges from 2 to 20, with 3 on 2,725,871 pairs. In 1,106 of the 1,818 supporting appearances, no single distinction belongs to every remainder overlap. In the other 712 appearances at least one distinction does, across 670,058 pairs.” The holder counts use all knots of the relevant stage. Distinctions are compared within one form/start/round appearance. [Decision](../decision.md) · [Holder counts](anatomy_pairs.json)

## Bare chain and controls

All 34 lengths from 7 to 40 of the pattern `(f[t−1], f[t−3], f[t])` give zero pairs with disjoint remainders, among 55,017 strict triples, 103,415,728 distinct roster pairs and 3,565,702 pairs sharing one whole block. The first five lengths cannot hold the sign's five disjoint three-distinction blocks. Each of the other 29 lengths has pairs sharing exactly one whole block. The 40-law case has 6,271 strict triples and 583,239 exactly-one-block pairs. The study's archive contains only lengths 7–30, 35 and 40, and its counts match on all 26. Credit the coverage of 31–34 and 36–39 to this replay. This checks the fixed pattern at finite lengths. It excludes the bare chain by itself as a source of the sign within this range. The range leaves open what the chain can do in a grown stage with additional laws. The earlier finding about growth's first layer on this same bare pattern covers lengths through 30. The study of a step two layers up on earlier bare chains uses a different input pattern and a different reading. [Archive](../out/chain_sign.json) · [Complete replay](anatomy_chain.jsonl) · [Earlier same-pattern first layer](../../OUTSIDE-TAKE-20261201-001/referee-R1/kind_chain_counts.json) · [Earlier different chain](../../TWO-UP-20261130-001/referee-R1/report.md)

| Built control | Strict triples | Pairs with disjoint remainders | Most compatible through a sign pair | Binding sets |
| --- | ---: | ---: | ---: | ---: |
| Five-knot control | 2 | 0 | 0 | 0 |
| Two copies sharing one block | 16 | 8 | 2 | 0 |
| 36-knot twice-stacked stage | 1,224 | 960 | 6 | 128 |

The double five-knot control gives a positive sign at 15 raw distinctions, the least their five blocks can occupy. A complete grouping of nine blocks would need 27 raw distinctions. The separate 36-knot case exercises the positive outcome of the free-readings test. Its 128 binding sets each contain six triples. They are sets of crossing triples, with a set counted once even if several groupings realize it. The 24-knot stage and lengths beyond 40 were outside this replay. [Recount](anatomy_controls.jsonl) · [Five-knot control source](../../OUTSIDE-TAKE-20261201-001/referee-R1/first_layer_method.md) · [Twice-stacked raw laws](../../TWO-STACK-20261130-001/out/six.json)

## Replay

From the repository root run `bash research/ONE-BLOCK-20261201-001/referee-R1/anatomy_replay.sh`. The anatomy check counts fresh from the earlier complete strict-roster and raw-stage records. All-roster strictness and needed-law sets in that six-round recount use the earlier reader's saved output. The counterexample, the bare chains and the three controls are read from raw laws with an independent implementation. [Replay](anatomy_replay.sh) · [Pair counter](anatomy_pairs.py)

For each chain length, an eight-state transfer relation on the last three distinction values decides every six-zero prescription. For the built controls, direct Boolean-feasibility queries decide these prescriptions. A join on legal zero pairs returns a disjoint block triple exactly when all 27 ways to set two members of each block to zero are impossible. An independent feasibility query checks that none of these candidates permits `000`. Complement gives `111`. The remaining checks test the unequal words and single-law ambiguity explicitly. The transfer and direct feasibility methods give identical candidates on the 12-law chain. For the upper controls, all overlap-compatible sets extending the sign are checked for simultaneous placement and assigned free reading values. The established sign requirement covers any binding set. [Equal-word reader](anatomy_rosters.cpp) · [Strict reading and control checks](anatomy_controls.py)

The six-round pilot used 4,000 appearances, taking 3.42 seconds, followed by the full recount in 14.49 seconds. The chain pilot used 12, 27 and 40 laws. The largest pilot spent under one second building candidates and under ten seconds checking 6,271 candidates and their pairs. Peak resident memory stayed below 115 MiB. Runs used one compute process at a time and a 2 GiB virtual memory cap.

## Intuition to test

The exact exchange behind a raw-law-preserving swap is equality of the two distinctions' lists of holding laws. Swapping two such distinctions preserves each raw law individually. The test finds this form of renaming in only 78 of the 2,811,817 equal-needed pairs. The cheapest further check is to mark these exchanges and then consider which additional equal-holder pairs allow a permutation of the holding laws. Distinct observation-level symmetries could remain when a relation admits other presentations. [Incidence comparisons](anatomy_pairs.json)
