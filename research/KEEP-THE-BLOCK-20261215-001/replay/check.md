# A causal release can change physical blocks

## A replay from one knot

Use the following physical payments from the eight-name seed. New distinctions get the next six names at each rank.

| Rank | Paid names | Role |
| ---: | --- | --- |
| 1–4 | (1,2), (3,9), (4,10), (5,11) | Ordinary groups |
| 5–8 | (15,16), (17,33), (34,39), (35,40) | Growth entirely within one branch of the original block |
| 9 | (41,42) | Double leaving old pair (43,44) and new six 57…62 |
| 10 | (12,21) | Source loss e, issuing 63…68 |
| 11 | (43,45) | Old-R release f, issuing 69…74 |

The two affected pairs are `(13,22)` at e and `(57,63)` at f. Both are available immediately before their respective losses. Changing only e to `(58,59)` preserves the source pair and the same target pair. The original f and all fresh labels are retained. Literal omission of e leaves the target's distinction `63` missing. The f payment itself remains legal on that omission.

The unreduced incidence path of f runs through the block from rank 8, from holder 6 to holder 7. It does not contain the block formed by e at rank 10. Before f all 46 names of the active part can meet; the other part is `(13,14)`. Afterwards the already issued six `57…62` is mixed even and independent. The fresh issue `69…74` and the five untouched names of the paid six `45…50` remain on the newly merged private block. The source's rank-10 block was never merged on this payment.

The private five can carry the change to another genuine loss without returning to the source block. Continue with `(46,51),(47,75),(48,81)`. The actual last payment at rank 14 loses `(49,22)`. Changing only f to `(23,27)` preserves f's watch and the later watch. Literal omission of f also restores the later watch because each later payment uses its original names and no output of f. All 945 possible alternative payments at e were checked for a direct bypass to this fourth. Zero pass both watches on the fixed continuation. The three actual steps after f cost 1/1118, 1/1316 and 1/1530.

This extends the earlier [seven-service old-R example](../../ESCAPING-CAUSES-20261214-001/late/proof.md#a-sharp-example-for-a-double-already-live-at-the-parent). In the seven-service control f uses the source block and puts its even six aside on a different block. Here f itself and its continuing companion use the private block. Both cases have the same type of separation in the current permission relation.

## The whole draw at the block-changing cut

Remove the source block at the stage after e. Its branches carry 3, 26, 5, 6 and 6 names of the 46-name acting part. The 26-name branch contains both R names and all six U names, leaving 18 eligible older-R partners in that branch. The global total is 48 eligible names, including the detached pair. Every pair in the 46-name part has weight $2/(48\cdot45)$.

| Next payment | Pairs | Whole-draw mass | Those saving the fixed watch with the fixed e rival |
| --- | ---: | ---: | ---: |
| R single with one of its 18 same-branch exterior names | 36 | 1/30 | 36 |
| R single with one of the 20 exterior names in other branches | 40 | 1/27 | 38 |
| Other draw, including the detached pair | 960 | 251/270 | Outside this comparison |

The two remaining other-branch payments spend the watched distinction `63`. The auxiliary rate of the same-branch payments is exactly $4\cdot18/45=8/5$. These are probabilities of the next draw at the prepared cut. The seed preparation and all later selected draws have their own positive products of exact probabilities in the replay.

The controlled variant changing e to `(44,58)` has a different partner restriction. It leaves the old name `43`, the five remaining U names and the six outputs of e in an independent odd-total twelve. The literal relation is exactly that total with both groups mixed. The outside partner `45` cannot meet the R payer in this rival. Substituting `(43,64)` at f uses e's own issue instead, and both the source watch and the original target watch `(57,63)` pass. For the internal U double rival used in the block-changing example, the remaining four U names and e's issue form a mixed odd-total ten after the actual f. Both full predicates were checked directly.

## Following private work and fresh openings

| Checked continuation | Physical block result |
| --- | --- |
| FIRST-USE rank 9 into each clean fourth at 12 and 15 | The path at 9 merges source and guard blocks. The continuing groups, each later clean fourth and their fresh issues stay on the merged block. |
| First U single after one private E double, paying the new E descendant | The path also absorbs E's private block. The two later clean fourths at 13 and 16 stay on the merged block. |
| First U single after one private E double, paying an old E survivor | The old E holder retains its private block. The rank-15 R release uses the source block. Its separated even six then has a fresh third loss on other blocks at 18. |
| Earlier source before the double | The matched loss at 8 is genuinely reached from the source at 5. The first U single merges the source and guard blocks. |
| Redeeming the separated R pair after FIRST-USE 9 | The redemption at 10 adds a block at one old holder. The common two doubles and cross give the verified loss at 13 without using the original tracked block. |

In the off-block example, one or two disjoint private U doubles before f still allow a causal link. The watched distinction on the U side now comes from the first private issue. There are six and one strict e rivals respectively among all 945 alternatives. The specified entire suffixes after e cost 1/1375920 and 1/2041865280. With three disjoint private U doubles the actual older-R payment still separates the watched pair. All 945 alternative payments fail the strict test, including rivals that have consumed an original U input needed by the common suffix. These finite tests do not require an unchanged current part on the two histories.

The independent even six left by the off-block f also supports the three-service opening. Pay `(57,58),(59,60),(75,81)`. The last cross loses `(61,77)`. The same f change or literal omission saves it. None of the 945 e rivals bypasses f there. This opening uses neither the original source block nor the private block of f's own paid branch. It is a separate route from the genuine private clean fourth above. Other routes through fresh openings and unbounded waiting remain outside the literal checks.

## Reproduction

The script tracks the unreduced physical paths by original holders and tests its incidence update against the earlier tree propagation. A double at one holder starts a new block while preserving that holder's other incidences. A payment on distinct holders merges exactly the blocks on their path. The script checks all tested permissions by literal projection and independent native replay engines, with the same named inputs and watched pairs. Whole-part permission and the unreduced physical block are recorded separately at every checked birth.

```sh
ulimit -v 2097152
python3 -B research/KEEP-THE-BLOCK-20261215-001/replay/attached.py --output research/KEEP-THE-BLOCK-20261215-001/replay/results.json
```

The named pilot took 0.80 seconds and the whole next-draw menu pilot took 1.72 seconds. The full run took 11.07 seconds and used 186,536 KiB peak memory. [Full tapes, paths, competing draws and rival counts](results.json)
