# Literal seed checks of the two directions

[check.py](check.py) starts at the eight-name seed. It conjoins the physical knot at each birth, forgets the two paid names and tests the named meeting by a simultaneous two-letter flip in the complement of the resulting allowed relation. It checks each pair before payment. The tables marked whole in the code are checked by taking their product with the projection on **all** actual outside names and comparing the result to the complete physical missing relation. On the parity-changed seed it checks that one fixed outside supports the entire opposite-total section. The unaltered and changed tests retain every common physical input and every fresh slot. The roster size and the paying name's exact partner count enter the printed global price at every birth.

| Opening and comparison | Final birth | Surviving old watch | Actual after | Changed after |
| --- | ---: | --- | --- | --- |
| Continue within \(J\)'s sixteen | 12 | 55, 63 | Lost | Saved |
| Reissue the post-first-birth seed and make four crosses | 20 | 85, 111 | Lost | Lost |
| Give the three-name group one extra old possibility in a five plus triple | 17 | 67, 71 | Lost | Saved |
| Reach \(X_3\) from a change at \(J\) | 14 | 83, 76 | Lost | Saved |
| Reach a bare two-triple loss by changing \(X_3\) | 29 | 73, 79 | Lost | Saved |
| Shorten a guarded pair using its first survivor | 23 | 74, 136 | Lost | Saved |
| Resolve the same guard by touching its intact six instead | 23 | 74, 136 | Lost | Saved |

All seven watches can meet before the tested final payment on both histories. In the last three comparisons the changed \(X_3\) also saves its own earlier lost meeting. The second row's failure for every \(J\) rival on that route is a [separate proof](proof.md#replaying-every-actual-seed-history-and-the-limit-of-that-replay). The full terminal kind of that row is reached in the first row. The five plus triple and the bare two-triple are downstream examples whose own loss has no successor.

[continuing.py](continuing.py) independently starts at the seed and prepares one pending condition in an ordinary part. It tests returns to a second loss under the cases in the [late-type proof](guards.md#returning-from-these-types).

| Number of old names in the pending condition | Source cross | Later birth | Old watch restored by the single change |
| ---: | --- | ---: | --- |
| 3 | Two outside triples | 12 | 59, 63 |
| 3 | A triple and a member of the old three | 11 | 59, 63 |
| 3 | A triple and a member of the intact issue | 11 | 32, 64 |
| 4 | Two outside triples | 12 | 53, 57 |
| 4 | A triple and a member of the old four | 11 | 53, 57 |
| 4 | A triple and a member of the intact issue | 11 | 32, 58 |

For every row the old watch meets before both final payments, then is lost actually and saved on the changed history. The single change also saves the earlier loss of a triple survivor's meeting with the same ordinary older name in both histories. Each listed actual price includes all competing births from the original seed, as does each hypothetical rival price. For example, at the 23-birth pair of guard comparisons the actual named price is \(1/2351106626093089958941269216799290000986131660800000000\), compared with \(1/20385370336878358246460806511046164869231411200000000000\) on the single changed route. These are prices of specified complete histories. They do not aggregate competing causal paths.

From the repository root:

~~~sh
(ulimit -v 900000 && python3 -B research/ONE-COMMON-LOSS-20261214-001/reverse/check.py)
(ulimit -v 900000 && python3 -B research/ONE-COMMON-LOSS-20261214-001/reverse/continuing.py)
~~~

The two-history pilot on \(X_3\) took 0.05 s at 22,080 KiB; the fourteen complete replays took 0.43 s at 74,280 KiB. The six-history pilot with three old names took 0.11 s at 37,240 KiB; the twelve complete forward replays took 0.18 s at 48,300 KiB. The same literal implementation supplies both checks, with distinct tapes and named controls. The general proofs of the covered families use no census cutoff.
