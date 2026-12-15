# Earlier births matched by the number withheld

**Verdict.** Other earlier births restored 17 of 21 comparable meetings in the original four-history check. There were 31 matched comparisons in all. In 10, a queried name was never issued. A separate check covers all three sampled losses for which both keeper removals retain the original dividing birth. Each meeting returns when only one or two earlier births shared by the keeper removals are withheld.

## Original four dividing births

Each earlier birth in the same history has equal weight after two restrictions. Its removal with all later users must withhold a total within 10% of the keeper's total, and the earlier birth itself must fall outside the direct inside growth of every keeper for that loss. Only births strictly before division enter the draw. Dropped users are followed through the division, with the original six names preserved at each retained birth. The controls enumerate that draw. The two history weightings are uniform eligible first name followed by uniform legal partner, and uniform legal pair.

The last two columns give the total removed by each keeper, followed in parentheses by **returns / legal replays with both queried names available / all matched controls**. A zero middle count makes the return fraction among comparable replays undefined. The first two rows refer to different pairs at the same division.

| History draw and seed | Dividing birth | Lost meeting | First keeper total | Second keeper total |
| --- | ---: | --- | --- | --- |
| First name, 36 | 81 | (239, 424) | 46 (1/1/2) | 59 (2/2/3) |
| First name, 36 | 81 | (423, 242) | 46 (1/1/2) | 59 (2/2/3) |
| First name, 60 | 273 | (355, 193) | 74 (3/3/3) | 32 (4/8/8) |
| Legal pair, 6 | 62 | (206, 343) | 33 (1/1/3) | 40 (0/0/2) |
| Legal pair, 3 | 67 | (193, 152) | 45 (0/0/2) | 32 (3/3/3) |

Across these ten loss-and-keeper comparisons, 17/31 matched controls return the meeting, four retain separate names, four omit one queried name, and six omit both. Every retained payment is legal in all 479 one-birth-with-users controls across these prefixes. Reusing controls across pairs and keepers makes 17/31 a descriptive count. The history selection supports no population rate. The other keeper-positive loss in these four divisions, (201, 251) at birth 62, has one keeper and 0/0/3 controls. Including it gives 17/21/34.

| Comparison on the five two-keeper losses | Returns | Both names available | All matched controls |
| --- | ---: | ---: | ---: |
| Exact total removed | 2 | 2 | 5 |
| Within 10% | 17 | 21 | 31 |
| Within 20% | 31 | 38 | 54 |
| Match additional users within 10%, counting the inside births separately | 18 | 22 | 32 |
| Within 10%, earlier birth outside both keepers' complete sets of omissions | 8 | 12 | 22 |
| Within 10%, earlier birth and all its users outside both sets | 0 | 3 | 3 |

All three controls in the last row belong to the 32-birth keeper removal at birth 273. At the other comparison sizes, the data provide no size-matched removals disjoint from both keeper omissions. At birth 273, all three controls for the 74-birth removal omit the dividing birth, whereas the keeper retains it. For the 32-birth removal, six controls retain the division and both names. Two restore the meeting. [Complete per-birth and per-keeper readings](matched_results.json)

## What the keepers remove in common

Withholding just the births shared by the two keeper removals restores all five pairs in the original four dividing births. In first-name history 36, the 46 withheld births of one keeper are entirely included in the other keeper's 59, although neither closure contains the other. Removing birth 73 alone restores both reported two-keeper meetings and retains the dividing birth. In legal-pair history 6, removing births 45 and 58 together restores (206, 343) and retains the division. In legal-pair history 3, withdrawing birth 50 and its user, the dividing birth 67, restores (193, 152).

Across the full census, three losses have both keeper removals retaining the dividing birth. The additional two belong to the same division in legal-pair history 54. The table shows the smallest common omissions sufficient to restore the meetings at those unchanged payments. Every remaining payment is legal, and the queried names survive.

| History draw and seed | Dividing birth | Lost meeting | Births withheld by both keepers | Sufficient shared omission |
| --- | ---: | --- | ---: | --- |
| First name, 60 | 273 | (355, 193) | 20 | Birth 269 alone, with no later user through 273 |
| Legal pair, 54 | 119 | (483, 94) | 14 | Birth 101 and its only user through 119, birth 106 |
| Legal pair, 54 | 119 | (508, 95) | 14 | Births 101 and 106 |

For the two losses at birth 119 respectively, the 20-birth keeper's matched counts are 5/6/6 and 4/4/6. The 25-birth keeper's counts are 1/2/3 for each. For all three losses above, 13/20 matched controls retaining both names and the division restore the meeting. A further two retain the division and omit one queried name. The two losses at birth 117 in the same history supply a comparison in which both keepers omit the division. Its 14 common omissions include birth 117. [Separate follow-up on births 117 and 119](matched_retained_results.json)

The closure tests show that withholding the inside growth and its users can reverse a loss. Overlapping withdrawals allow the same later payment to account for both reversals. The three division-preserving examples therefore leave independent causal contributions from the two closures unestablished. Other changes can restore the same meeting, and these replays do not estimate how often free growth would replace a withheld payment.

## Reproduction

The earlier referee's incidence engine checks each retained payment and reports which names can meet. The controls reconstruct each keeper's inside births separately. Two calculations of all later users agree for every possible earlier birth. All keeper omissions agree with the independently regenerated tapes. The two follow-up prefixes contain 234 additional single-birth-with-users replays, all legal. The timing pilots covered all four original and both additional prefixes. A complete run took about 21 seconds for the former and three seconds for the latter, on one CPU under the 8 GiB limit. [Control program](matched_controls.py) · [Four original prefixes](replay_tapes.json) · [Follow-up prefixes](matched_retained_tapes.json)

From the repository root, for each pair of input and output names below, run the same command. Adding `--pilot` and using a separate output name reproduces the five-control timing check per prefix.

```sh
referee=research/UNAIDED-CONTROL-20261214-001/referee-R1
timeout 20m taskset -c 9 prlimit --as=8589934592 .venv/bin/python -B \
  "$referee/matched_controls.py" "$referee/replay_tapes.json" \
  --output "$referee/matched_results.json"
timeout 20m taskset -c 9 prlimit --as=8589934592 .venv/bin/python -B \
  "$referee/matched_controls.py" "$referee/matched_retained_tapes.json" \
  --output "$referee/matched_retained_results.json"
```
