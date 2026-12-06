# Why the seventh continuation missed the intermediate mark at birth 58

Birth 58 wrote `(6,15,44)` on the actually drawn pair `(6,15)`. The reading `(3,4,44,25)` went from 16 to 14 words by losing `0110` and `1001`. All 12 original inputs for each sign retained the sibling with 44 flipped and the other three values fixed. All seven paid comparisons reached the write on `(6,15)`. The first failing criterion was ancestral restoration. Removing K alone restored both signs, which the rule requires to stay excluded. Removing M and K together also restored both signs, but the original Q restriction alone could eliminate only part of that restoration.

The independent signed counts below are counts of distinct assignments to the 27 original distinctions, per sign. In each row the open cohort is partitioned by whether its Q word is one of the two excluded words. Thus the last column is the cohort that remains when only Q is reimposed. The actual draw used the same paying pair in the paid versions, and the exact original-input sets in those versions agreed with the literal deletions in all three columns.

| Literal deletion | Open | Through the excluded Q sign | After Q is reimposed |
|---|---:|---:|---:|
| M at 24 | 0 | 0 | 0 |
| K at 46 | 7 | 0 | 7 |
| M and K | 12 | 2 | 10 |
| Lower knot D `(4,13,21)` | 1 | 1 | 0 |
| Introducing birth J at 20 | 2 | 2 | 0 |

For the `0110` target sign, the bypass uses the allowed Q word `0100`. For `1001` it uses `1011`. Q and the target share three values, so changing the remaining original distinction 18 gives the only possible bypass for each sign. K alone restores the target through this alternative Q word even though M still excludes the old two words. The joint deletion preserves two genuine Q-mediated inputs per sign alongside ten bypass inputs.

Distinction 44 was introduced at birth 56 by `(6,20,44)` on `(6,20)`. Immediately after its introduction, at 57, and after the nominated birth at 58, each excluded Q sign permitted **both** values of 44 on the **same** original inputs in each of the three required restoring deletions. The counts for each value of 44 were two in the joint deletion, one in D, and two in J. The single M and K deletions both excluded the two original Q words throughout these prefixes. A stronger intact check found that every complete state carrying a lost sign survives by flipping 44 alone. For `0110`, the values on `(6,15,20,44)` before the write are forced to `(1,1,0,1)`. Changing only 44 to zero keeps birth 56 mixed and satisfies birth 58. The complementary argument holds for `1001`. No other knot through birth 58 mentions 44.

Both bypasses were already available in the cut readings at 56 and 57. With Q reimposed there were 19 K-only and 22 joint bypass inputs per sign. Birth 68 `(8,15,44)` ended the K-only return entirely. From birth 68 through the last live birth 93, the joint deletion still admitted one Q-mediated input and one bypass input per sign. Birth 94 `(14,38,40)` removed both joint returns and closed the old Q signs in both the joint and J deletions. Thus the joint return was never exclusive to Q anywhere in the observed interval where it could have supplied this reading. The intact reading had already narrowed at 58, so later prefixes of this same reading could not offer a fresh 16-to-14 loss.

The full live paid window comprised births 47–93. An independent enumeration tested all 200 direct holder and slot readings there. It found three exact losses. The two at birth 74 kept only 39 of 52 and 30 of 41 earlier original inputs per sign, and both D and J admitted bypasses. Birth 58 was the sole exact loss in the window preserving every intact original input. The registered source check stopped this candidate on the ancestral conditions, before any matched fresh-pair preparation at birth 58.

The [independent script](replay.py) builds signed CNF directly in MiniSat and blocks only distinct original assignments. It reconstructs the reached paid comparison rosters from their archived ordered writes and checks the actual payer, roster digests, and signed projections at the candidate. The [receipt](receipt.json) binds the sealed donor, formation, continuation and payment records and preserves exact input identities. This analysis used the saved physical histories and made no fresh draws.
