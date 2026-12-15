# Referee check of the keepers with two or four inside births

The singleton claim passed all 18 tests under uniform first name then partner. The first results-table row should say 12 distinct keepers in 11 histories. It contains 15 tests of 15 distinct unordered losses. In two of the three tests with four inside births, withholding a single earlier birth also restores the meeting while the birth that originally separated the names is retained.

| Inside births | Keeper tests | Distinct seed and closure | Distinct seed and losing birth | Distinct losses |
| --- | ---: | ---: | ---: | ---: |
| 2 | 15 | 12 | 12 | 15 |
| 4 | 3 | 3 | 3 | 3 |
| 9 | 3 | 1 | 1 | 3 |
| 26 | 3 | 1 | 1 | 3 |
| All | 24 | 17 | 17 | 24 |

A loss here is identified by seed, losing birth and unordered pair. Identifying by seed and unordered pair alone gives the same counts. The 24 records belong to 15 histories. The 18-loss replay covers 14 of those histories. Its two-inside closures belong to seeds 17, 20, 28 (two separate closures), 29, 36, 44, 45, 75, 91, 93 and 96. The three four-inside closures belong to seeds 77, 81 and 95. The counts for nine and 26 inside births come from the roster only. [Per-event results](small_results.json)

For every small case, the unchanged pair met immediately before the recorded birth, survived it, and separated after it. Withholding the entire designated inside growth restored it, as did withholding just the losing birth. The 18 losses admit 20 restoring singleton tests in all. The extra two preserved every birth except the earlier omitted one, and the losing payment remained legal with its original pair.

| Seed | Closure issued at birth | Earlier birth withheld | Losing birth retained | Pair that still meets |
| --- | ---: | ---: | ---: | --- |
| 77 | 362 | 1,066 | 1,269 | 2,175 and 847 |
| 95 | 158 | 598 | 948 | 920 and 951 |

These are the only restoring subsets inside the tested small closures that retain the losing birth. Earlier births outside those closures were outside the enumeration. The earlier UNAIDED-CONTROL referee tested earlier singleton removals in the cases where withholding the *whole* closure's inside growth retained the losing birth. These two examples come from closures whose whole inside growth includes the losing birth. [Earlier referee census](../../UNAIDED-CONTROL-20261214-001/referee-R1/counts_zero.py)

The referee regenerated the sampled tapes and compared 2,726 distinct archived ordered loss draws through the 15 tested dividing births. Three draws were checked twice because two compared births were in the same history. The claimed closure was independently recovered as a minimal recent candidate in each case. The 96 subsets of inside births at those divisions reduce to 56 closed under use, all with legal retained payments. The exact state engine already used by the authors and an independent incidence evaluator agreed on all 56 resulting partitions of unpaid names by meeting. The results record each subset, its legal or rejected status, and the query readings. This independent check covers every one-birth answer in the small cases. The study's second-engine assertion should be scoped to the selected answers. Its first script compares only its first saved working set per row, and its refinement compares only the selected smallest set. [Reconstruction code](small_replay.py) · [Study first pass](../code/minimal.py) · [Study refinement](../code/refine.py)

The short literal replay checked the full and singleton-withheld tapes at seed 28 birth 6 and seed 17 birth 19, from the eight-name predicate and existential forgetting. The original unprojected clauses confirmed all 18 missing-word assignments proposed for those comparisons. A second literal replay used factorization to speed up the larger checks. The prior referee engine suggests factor scopes and an order. Each split is certified by equality of the literal missing predicate and the conjunction of its existential projections onto those scopes. The two literal methods agreed on the short cases. The projected literal replay also checked seed 44 birth 247 and both earlier singleton restorations in the table, including the full losses and the controls withholding only the losing birth. It certified the legality of the unchanged losing payment in both earlier-singleton replays. Literal coverage was six losses at five divisions. The other 12 losses have exact-state and incidence coverage. [Whole-predicate literal pilot](small_literal_pilot.json) · [Certified factor pilot](small_factored_pilot.json) · [Literal replay of earlier singletons](small_factored_retained.json) · [Factor replay code](small_factored_literal.py)

The exact small census took 1.54 seconds after a four-event pilot, with 88,656 KiB peak RSS. After timing 300-birth prefixes, the two larger literal comparisons completed in 213 seconds with 2,771,216 KiB peak RSS. Shared literal prefixes were reused for their singleton omissions. Each Python invocation used `.venv/bin/python -B`, one CPU, an 8 GiB address-space limit and a shell timeout under ten minutes.
