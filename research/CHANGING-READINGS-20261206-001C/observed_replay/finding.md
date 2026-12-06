# Independent replay of the two observed joint births

The two qualifying closings were ordinary held-pair draws on the recorded stratified histories. The stratified sampler had already copied a parent on each history. It also chose the second history's earlier higher reading from a one-offer guide. The exact recipient closing, both lower releases, and the matched fresh comparisons all survive when that earlier guided birth is omitted and the retained accepted offers replay on their original paying pairs. [Full independent replay](replay.json.gz)

| Stratified family | Closing clock | Knot on its actual paying pair | Ordinary mass of this raw offer | First matched anchor |
| --- | --- | --- | --- | --- |
| 004 | Raw 103, birth 32 | (26,29,30) on (26,30) | 3/13750 | (1,5) |
| 006 | Raw 41, birth 24 | (7,27,28) on (7,28) | 3/11840 | (0,5) |

The replay recovered all 144 actual raw proposals, including the branch choices, resampling parents, exact proposal masses, and old-name or fresh-name status. Independent CaDiCaL checks recovered 32 accepted, 59 refused and 12 repeated offers on 004, and 24 accepted, 16 refused and one repeated offer on 006. Both paths use distinct lower layers from the sealed weighted frame. [Older family 004](../../../artifacts/WEIGHTED-PASSING-20261205-001A/WEIGHTED-PASSING-20261205-001A-E001_sampling/families/stratified/root-4.json.gz) · [Older family 006](../../../artifacts/WEIGHTED-PASSING-20261205-001A/WEIGHTED-PASSING-20261205-001A-E001_sampling/families/stratified/root-6.json.gz)

## Two lower knots in each reading

Both four-distinction readings admit all 16 words before the close and the 14 other words after the loss of `0011` and `1100`. Every three-distinction projection stays open. At fixed public `00`, all four settings of the two private measured distinctions occur before the close, and only their `11` is missing afterward. The public `11` setting gives the complementary result. [Exact projected words and witnesses](replay.json.gz)

| Family | Public and private measured names, in that order | Separately grown parts by birth | Distinct lower knots and the output each releases |
| --- | --- | --- | --- |
| 004 | (7,26) and (0,25) | (11,18) and (19) | (7,16,26) releases 29, (7,17,26) releases 30 |
| 006 | (7,16) and (1,4) | (1,2,6,10) and (8,15,16,23) | (7,16,24) releases 27, (7,16,18) releases 28 |

For `0011`, both physical joining distinctions are forced to 0 in their respective isolated parts. Each individual lower cut lets its own joining distinction become 1 while the other stays 0. That return satisfies the actual closing knot. The complementary return forces the uncut part to 1 and releases the cut part to 0. Both cut trajectories retain every exact actual payer. The same fresh anchor works for the actual close and its projection-neutral counterpart on the intact trajectory and on both lower cuts. [Paid stages and crossed cuts](replay.json.gz)

For either sign, the intact before-state has nine complete original inputs in 004, and the two cuts restore the word on 11 and 28 original inputs respectively. In 006 these counts are 40, 36 and two. Within each case and sign, all three cohorts are pairwise disjoint. The measured original values in the word agree across the three comparisons. [Complete-original cohorts](replay.json.gz)

## Earlier sampling choices and payment

- **004.** Its two conditional draws at raw 19 and 97 were in the complements of their old guides, and both were refused. Every accepted birth on its path came from an ordinary draw. The old initial reading at raw 66 and birth 23 wrote (4,26,30). It is the sole donor of the actual closing payer (26,30). Omitting it already loses the actual (4,30) payer at birth 25. [Raw ancestry and omission](replay.json.gz)
- **006.** The initial complement branch accepted (0,5,11) at raw 4 and birth 3. Omitting that birth loses the actual (5,11) payer at birth 9. The old higher guide at raw 27 contained only (7,14,30) on (7,30), so that branch drew it with conditional probability one. Birth 16 appears in the original second part. Removing it, removing the old initial reading at birth 10, or removing both still leaves a fully payable accepted history, both signed lower returns, and the matched fresh comparisons. With both omitted, the parts use births (1,2,6) and (8,15,23). These omission replays hold the retained accepted spellings fixed. [Raw ancestry and omission](replay.json.gz)

The closing-step masses are conditional on their actual prebirth stages. The observed archive carries the older split and clone weights. This replay makes no new random choices beyond reproducing the recorded ones.

```bash
.venv/bin/python -B research/CHANGING-READINGS-20261206-001C/observed_replay/check.py
```
