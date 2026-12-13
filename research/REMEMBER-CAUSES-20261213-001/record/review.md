# Independent challenges and replays

## The matched histories

The 37-payment prefix in [the two-exchange proof](../exchange/proof.md#two-disjoint-exchanges-after-the-very-same-prefix) allows the following direct test. All four physical tapes start on the same seed. Payments 10 and 37 lose the specified old meetings. Apply the exchanges once and extend by identity on new names. The checker compares the complete allowed functions for every matched cut 37–40, the actual input pairs at each later step and the final refusal of $(237,189)$ at payment $(231,3)$. It then replays from the seed, leaving out just one marked payment at a time, without permuting the replay relative to its own physical tape. Both tests start with the meeting offered.

| Pair at 38 | Pair at 39 | Restored after withholding 10 | Restored after withholding 37 |
| --- | --- | --- | --- |
| 75,76 | 129,130 | No | No |
| 75,76 | 183,184 | No | Yes |
| 21,22 | 129,130 | Yes | No |
| 21,22 | 183,184 | Yes | Yes |

The [checker](exchanges.py) uses the physical replay engine and the older whole-relation comparison, independently of the path calculation. A single-case pilot took 2.70 seconds. All four cases took 8.51 seconds and 116,100 KiB. Run from the repository root.

    prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/REMEMBER-CAUSES-20261213-001/record/exchanges.py

The two construction authors checked one another's proofs. In the [fixed writing tree](../exchange/proof.md#exactly-which-highs-a-pair-can-read-in-one-fixed-tree) the restored supports require either a common meeting point of the three branches or a connecting path between disjoint paths. Only the marked positions in that segment can matter. The bound $1+k+\binom{k}{2}$ for $k\ge2$ concerns **that immediate test on one fixed tree**. Varying the earlier writing can give every answer. At the final cut of the $9k+32$ construction the three remaining doubles spend the last potentially unmatched six. The $18k+32$ variant also restores identity after each paired round.

The independent check of [sixteen payments per choice](../merge/proof.md) verified the two openings, the omitted parity equation, the common exterior and the count of 656 outside offers at the first private comparisons. Equality of the weights **within the stated finite list** follows by transporting all pairs and their degrees, not by assuming the histories are equiprobable. The [nineteen-payment version](../replay/check.md) has a different first pair type. Its computation checks the answer vectors without inferring equal weights from them. The [continuing case](rolling.md) protects old receipts through the compared cut, then spends retired parts in age order. The second daughter is issued before the last pair from the previous six disappears. The previous six has been spent in full by the next measured loss. This timing and the first retirement were checked separately.

## Waiting and already prepared work

* The [independent check](../shared/review.md) found a real limitation on using the two-class exclusion. The opposite participant can carry the restoration. The [new price](../union/bound.md) was then reviewed separately, including the two auxiliary states, simultaneous depletion of another supplier during a change, the sign of the adjustment and the arithmetic certificate. It accommodates the other witness at every width for one prospectively chosen four in the interior.
* The [shared count](../shared/proof.md) was challenged independently on the last expiry, the sum of the stopped moments, the common necessity of mixing before the omitted payment and the possibility of several reports of the same output. The proof requires a single future observation for a physical entry when joining its reports. The [32-payment test](../shared/reuse.md) exhibits actual duplication.
* A separate review of [many lists](../union/stock.md) checked the two physical payments inside one continuing menu, retention of prior work and the removal of an entire list at fixed effective parity. The [extension](../union/paths.md) uses seventeen untouched names to witness a change of entrance, applying the actual intervention at each later loss. It is essential to count a **positive** number of further links. With zero such links only the first loss is being counted. The reviewer also checked the decrease with waiting time when accounting starts before preparation.

These are independent checks within this project, together with finite executable controls. Neither the general growth result nor the probability arguments were machine-formalized.

## Extending the survival tests

The supplier calculation was checked independently for role identification, the two subsequent services, the case of a split between those services and the use of the five before expiry. The separate probability comparison was checked with the seventeen common names retained for a positive test and dropped for an upper estimate only. The mixed returns use the actual physical omission even when a simpler virtual history supplies the same future table. Two different orders of building the new six are recorded. Only the first is part of the 43-payment physical test.

The observer proof was checked both by splitting the weights on alternative histories and by a fair tape independent of the draws. The two-cause obstruction uses all descendants in its local waiting count. It was checked at 512 and 513 pairs of fours by rational inequalities. The [small replay](../replay/two_live.md) checks the controlled loss and its omitted history. The large instance uses the algebra for arbitrary length, with no enumeration of its joint words.
