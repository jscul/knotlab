# A four-single reset from a fresh even six

The seed opening issues the whole independent mixed even six `(39,…,44)` at birth 6. Double `(39,40)` for W `(45,…,50)`. Pay W with a remaining old distinction once and then with the latest receipt three times. This gives the four singles `(45,41)`, `(46,51)`, `(47,57)`, `(48,63)`. The fourth releases `(49,50)` as an independent opposite pair. Redeem it at birth 12 for `(75,…,80)`. To test later use, two disjoint doubles in this new six followed by their cross give the actual old loss `(79,82)` at birth 15. [Named replay](reset.py) · [Exact comparisons](reset.jsonl)

| Earlier single replacement | Four-single return | Unprotected J return |
| --- | ---: | ---: |
| Tested pairs | 1,205 | 823 |
| Required input missing before redemption | 452 | 340 |
| Required pair refused before redemption | 6 | 0 |
| Through redemption with exact independent even issue | 747 | 443 |
| Through redemption with an odd reading, and later watch saved | 0 | 40 |

The census tries every alternative legal pair at every earlier birth, including those with no old loss. Every one of the 747 legal four-single replacements gives the same independent 30-word mixed even issue. The fixed later birth is legal on all 747 and loses the same watch. In the unprotected control, 10 restoring alternatives change the second preparatory double and 30 change J itself. That shorter return is from the same entered even six and uses two doubles, a cross and a redemption. For the named rival `(45,49)`, both J's earlier watch and the later watch survive. [Exact comparisons](reset.jsonl) · [B465 comparison](../../ONE-COMMON-LOSS-20261214-001/reverse/proof.md#two-entrances-from-the-same-loss)

Omitting any of the first three chained singles first fails at the following missing receipt. Omitting the fourth leaves its old slot live and the redemption legal. The output is still independently mixed even. The direct reason is that an odd output would require both equal assignments of the paid pair. Choose the assignment equal to the one idle slot and reverse the other singles at its value. This would make the original W constant in a required filling. The argument applies to a legal change skipping one single as well as to the omission. [Exact comparisons](reset.jsonl) · [General four-single barrier](../../CROSSED-RETURN-20261214-001/free/barrier.md)

## Exterior work and shorter returns

Starting instead from the unprotected J redemption, pay `(46,57)` in its actual exterior sixteen. The fixed old J rival still admits both parities on the next six, including after that payment. The six's family then performs the four singles and redemption. Both tapes give an independent whole even six at birth 17. The fixed subsequent J watch `(109,112)` disappears on both tapes. This control includes one exterior payment when the changed old relation permits odd on the entered six. [Exterior control](controls.json)

The shorter census starts at an independent mixed even six. It enumerates legal local words through five births up to permutations of unused slots of each physical issue. This is a full prefix census for that symmetry reduction. Permuting unused siblings fixes all earlier payers and transports alternative payers as well. At every new detachment of an intact six, the checker reads its complete relation on actual, tries the full odd entrance, and if necessary searches single legal changes within the local list. [Shorter search](short.py) · [Exact census](short.json)

| Local births | Representative words | New independent sixes | Older intact sixes that detach | Detachments admitting odd from the entering odd section | Remaining detachments, all admitting odd from a preceding internal change |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 0 | 0 | 0 | 0 |
| 2 | 3 | 0 | 0 | 0 | 0 |
| 3 | 18 | 1 | 2 | 3 | 0 |
| 4 | 155 | 8 | 9 | 17 | 0 |
| 5 | 1,890 | 95 | 111 | 138 | 68 |

The counts are detachments over representative words. Of the 104 new independent sixes through five births, 42 pay an opposite pair. Every one of the 226 detachments has a rival permitting odd, either through the entering section or through a local change strictly before that detachment. The odd entering section is physically available under the earlier B465 source rival. A direct seeded version of the earliest three-birth new issue also saves the descendant J watch. Thus a shorter local word in this census cannot give the same protection uniformly over entering histories and all single legal alternatives. [Exact census](short.json)

There is a weaker five-birth reset for actual-loss sources. In the main word replace the fourth single and redemption by the double `(48,49)` in the remaining W triple. All five actual local payments have zero old losses. If an earlier change retains them, odd at the output would require both equal assignments at the last double. Match the remaining original W distinction 50 and reverse the three singles at its letter, making W constant. Earlier actual losses can only act before these five payments or outside the already independent entering family. The exact new issue is even. Changing the loss-free first single to `(41,42)` instead admits odd and saves the later watch `(73,76)`. This distinguishes a shorter exclusion for actual-loss sources from the stronger four-single exclusion for every earlier legal replacement. [Five-birth control](controls.json)

## Prices and scope

| Word through redemption | Conditional on the whole even-six family | Conditional global price from the entered six | Global probability from the seed |
| --- | ---: | ---: | ---: |
| Four singles | `1/28222269075` | `1/16514059161600` | `1/2688609740844037570560000` |
| J and redemption | `1/552825` | `1/74131200` | `1/12069102118993920000` |

The family column sums over waiting for births in other actual independent families, while asking for the next named services within the whole originating family. The global columns ask for consecutive named global draws. Both use a uniform eligible first distinction followed by a uniform legal partner. The ledger includes each size and factor. [Exact comparisons](reset.jsonl)

From the root run `python3 -B research/OLDER-CAUSES-20261215-001/replay/reset.py` for the censuses, `short.py --depth 5` for the shorter search, and `controls.py` for the two separate seeded checks. The reset pilot used `--pilot`, taking 0.28 seconds at 24,004 KiB. The main census took 7.62 seconds at 169,080 KiB, the three-birth shorter pilot 0.09 seconds at 24,636 KiB, and the five-birth search 4.56 seconds at 57,464 KiB. The controls took 0.14 seconds at 30,292 KiB. The runs were capped at 2,000,000 KiB. The scope of the independent argument about retained mass is in the [bound audit](bound.md).
