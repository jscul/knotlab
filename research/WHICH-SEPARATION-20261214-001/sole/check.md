# Two successive losses with one viable rival each

Starting from the eight-name seed, birth 1 pays `(1,2)`. The next four take one of the first issue's distinctions in each of `(3,9)`, `(4,10)`, `(5,11)`, and `(6,12)`. Its last pair `(13,14)` redeems at birth 6 for the independent mixed even six `(39,…,44)`. At each later J, two disjoint old doubles of the current six give A and B, with T the original two remaining distinctions. J pays `(A1,B1)` and the watch is `(T1,A3)`. Each actual J acts on 14 distinctions and loses 20 old meetings. [Frozen plan](../plan/runs.md) · [Replay](runs.py)

## Spending and the two causal links

In the one-rival history, three disjoint doubles spend all six of W. Double A3,A4 and A5,A6, then B3,B4 and B5,B6. Write I for the issue from B3,B4 and pay `(B2,I1)`. This is legal on the actual and named rival histories. On the actual tape each such payment loses 216 old meetings in the exterior of T. At the next J only A2 survives from the previous sixteen. Spend it in its own part after that J, clearing the previous sixteen entirely before the third test. The payment at this earlier clearance also loses 204 old meetings in its own part. Both types of intervening loss were included in the census. [Replay](runs.py) · [Full ledger](results.jsonl)

| Actual birth | Actual pair | Watched pair lost | Source replacement that saves both watches | Whole named draw price |
| ---: | --- | --- | --- | ---: |
| 9 | `(45,51)` | `(43,47)` | First marked payment | `1/260` |
| 21 | `(117,123)` | `(115,119)` | Birth 9 pays `(45,46)` | `1/572` |
| 34 | `(195,201)` | `(193,197)` | Birth 21 pays `(117,118)` | `1/910` |

Each source replacement leaves its own watch and the target watch offered immediately before and after the respective payments. It opens odd as well as even at T's redemption. The actual T always redeems as an independent mixed even six. On the first source replacement, the later clearance `(46,81)` fails on missing 46, after the birth-21 test has already passed. The two links change one source at a time. Literal omission of birth 9 first fails at birth 10 on missing `(57,58)`. Omitting birth 21 first fails at birth 23 on missing `(129,130)`. [Whole literal controls](controls.jsonl) · [Full ledger](results.jsonl)

## All earlier replacements on the two tapes

At each earlier rank, the candidate is any legal pair in the actual paying part. The ledger groups indistinguishable alternatives by permuting unused siblings of one issue while fixing every subsequent paying or watched distinction. The multiplicities sum to every possible replacement. The primitive replay projects onto the changed part after checking that the missing relation factors there. Pieces outside that family retain their actual physical draws. A comparison at the earlier horizon can pass even if an unchanged later operation fails after its scored watch. [Replay](runs.py) · [Full ledger](results.jsonl)

| Tape and target | Same-part rivals tested | Missing input first | Refused input first | Missing watch | Watch lost | Watch preserved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 25-strong-rival tape, J2 | 1,464 | 444 | 0 | 18 | 944 | 58 |
| 25-strong-rival tape, J3 | 6,280 | 1,836 | 567 | 18 | 3,801 | 58 |
| One-rival tape, J2 | 4,689 | 1,368 | 36 | 18 | 3,248 | 19 |
| One-rival tape, J3 | 9,505 | 2,760 | 603 | 18 | 6,105 | 19 |

For each target in the one-rival tape, the only saving substitution at the preceding J is its named `(A1,A2)` rival. Every substitution strictly earlier than that J fails to save the target, including those at the seed entry, the older J and the loss at the fourth entry single. The same holds for every other actual loss between the preceding J and the target. Each target has 18 ways to bypass its own watch loss at its second preparation, a payment that causes no loss on the actual tape. These are the six doubles among A2,A4,A5,A6, and the 12 crosses between those four and either original payer at that second preparation or T2. An example is replacing `(113,114)` by `(118,120)` before J2. Before J3 the corresponding pairs are `(191,192)` and `(196,198)`. Both examples keep the earlier J watch lost and preserve the target watch when the target's actual payers are drawn. [Full ledger](results.jsonl) · [Whole literal controls](controls.jsonl)

In the 25-strong-rival tape, keep the A and B fives untouched through their first target after retiring W. Each preceding J has 25 rivals saving both watches and five more saving the target with its own watched endpoint spent. In this tape 10 changes to the preceding J's second preparation also save the target, with six preserving both watches. For example, pay `(46,48)` at that preparation before the first J. It leaves T redeeming with odd support and saves the J2 watch. The same change on the one-rival tape first fails at the A cleanup on the absent 48. The 25-strong-rival tape also has the same 18 loss-free preparation bypasses immediately before the target. It satisfies uniqueness among earlier **actual losses** and fails uniqueness among **all earlier payments**. [Full ledger](results.jsonl) · [Whole literal controls](controls.jsonl)

## Prices, exterior work and scope

Under uniform eligible first distinction then uniform legal partner, each named unordered pair in a part of size \(s\) at whole size \(N\) costs \(2/[N(s-1)]\). Every actual payer's degree agrees with this menu when computed directly from the primitive relation. The actual consecutive one-rival history through birth 34 costs approximately `1.311095e-89` from the seed. The complete 25-strong-rival history through birth 29 costs approximately `8.029402e-73`. The full exact products, including the alternate replays, are in the ledgers. [Full ledger](results.jsonl) · [Whole literal controls](controls.jsonl)

In a separate check insert the exterior service `(7,8)` after the common entry, then the double `(601,602)` in its issue just after the current source J. The same two links hold on both tapes, with all intervening input identities retained and all prices recomputed. These exterior payments stay in an identical independent family on each replay. The same reasoning applies to arbitrary services outside the entire ready six's family for the named source-rival comparisons. The eight retirement payments and the delayed clearance within the ready six's family are prescribed. This check makes no survival estimate from a fixed loss. [Whole literal controls](controls.jsonl) · [Repeated-construction argument](../continued/consecutive.md)

From the repository root, reproduce with `python3 -B research/WHICH-SEPARATION-20261214-001/sole/runs.py` and append `--controls` for the whole named replays. Under a 2,000,000 KiB virtual memory cap, the canonical pilot took 0.52 seconds, the four-class-per-rank pilot took 1.84 seconds, and the final 1,222-class and 1,878-class censuses together took 18.02 seconds and 532,656 KiB. The whole literal controls took 2.66 seconds and 135,496 KiB. The census stops at J3. [Replay](runs.py)
