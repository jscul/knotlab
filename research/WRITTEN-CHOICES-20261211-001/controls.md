# What breaks if we simplify the test?

The three exclusions in the [direct test](uses.md) guard against different mistakes. The table gives actual written pairs in the five-knot version. The entries in the first column denote requirements removed **one at a time**, keeping all other tests in force. These are legal pairs doing other work. They are wrong answers to the question of which pairs record selected products.

| Requirement removed | Extra answer h,x | What really happened |
| --- | --- | --- |
| At least one input of the unmarked maker of h is a completed product | 131, 129 | P and the selected X made Q at 4. The relevant input of P is G made from two original thirds. |
| Neither directly made the other | 283, 281 | Q at 8 advanced with P, one of its own inputs. |
| Neither satisfies L | 145, 147 | H at 7 advanced with the third interior R. R itself satisfies L although both its making inputs satisfy L too. |

The first error preserves the selected product 129 but attributes it to the wrong pair. Looking only at the set of names could conceal this failure. The direct test without these changes gives just (29,65), (77,129) and (149,279) at the end of the five-knot comparisons. The six-knot start gives their counterparts. The [record](controls.json) retains all the other extra answers too.

## Alternative producers

Away from the selected meetings, make the Q at (4,26) either by meeting or by advance. These are two permitted ways of reaching the same target. Make all other prior writes the same, including the other potential inputs. Then advance this Q. In the five-knot comparison its helper is 343 after the meeting and 353 after the advance. At the pending and finished stages of that last advance the recovered requirements are identical. In the second start the names are 344 and 354. The two ways also differ in which extra pairs the weakened test accepts. No conclusion relies on a unique possible producer for every target.

## Reading the two earlier lists from scratch

With neither list supplied, the test on the earlier H makers gives the following names and missing words in the five-knot case.

| Names in order | Missing words |
| --- | --- |
| 1, 9, 21, 29 | 0110, 1001 |
| 1, 9, 21, 65, 75, 77 | 011110, 100001 |

The same missing words occur in the six-knot case. The [checker](controls.py) tests every word on the literal not-all-equal knots and checks the corresponding relations in knotlab. Each passes K1–K3 and has minimum width equal to the list length. The names were recovered from shuffled triples. For scoring, the separately produced lists and the written roles come from the earlier writer. Right before the claim at 8 in the five-knot start, the recovered set is 5, 21, 65, 129. The single claim adds 279 before its output exists. Neither starting reading changes. [Why the reader recovers both](recovery.md)

A pilot of one history took 0.68 seconds, projecting under 3 seconds for four. The full check took 1.63 seconds at 25,840 KiB peak resident memory under a 384 MiB cap. It checked 358 and 359 distinct writes after the first knot, counting common prefixes once within each start. The writer supplies the histories, and the registered reader checks legality before each write. The recovery test itself sees just the current knots. Run from the root and compare the result with the saved JSON.

```sh
prlimit --as=402653184 env PYTHONPATH=tools .venv/bin/python -B research/WRITTEN-CHOICES-20261211-001/controls.py
```

## Comparing the two independent checks

The [reconciliation](compare.py) starts each test anew. Across the 16 [primary stages](referee/review.md), it checks the complete pairs, their orientations, sets, pending losses and actual offers against the [other calculation](replay/replay.md). All agree. The primary test counts two starts, two orders, two returns at 8 and 16, and two stages at each return. Dropping pending claims misses exactly the new selection in all eight pending cases. Requiring the sets alone to agree would be weaker than the test used here.

A further check reads all the saved stages before, during and after the intended claims at 4, 8, 16 and 32 with the simultaneous decoder. It also checks 4,578 writes against the original law, counting repetitions across the four histories through the finish at 32. The decoder already recovers the first product and its starting input at the unfinished claim on H₂. The full starting lists use later finishes.

The shortest successions of making uses from H to its selected product have lengths 9, 12, 30, 42 and 114 at 2, 4, 8, 16 and 32. These agree with the [formula](proof/proof.md#controls-on-the-exclusions). Allowing original thirds adds the false pair (5,19) in both five-knot histories and none in either six-knot history. At count 4 in both starts the claim on G and Q is present and the shortest succession has length two, giving a false match if that length is allowed. The three-generation test does not try to follow these successions.

The first 150 writes took 0.22 seconds. Allowing for rescanning growing records, the full check took 21.21 seconds under a 384 MiB cap at 38,364 KiB peak resident memory.

```sh
prlimit --as=402653184 env PYTHONPATH=tools .venv/bin/python -B research/WRITTEN-CHOICES-20261211-001/compare.py
```
