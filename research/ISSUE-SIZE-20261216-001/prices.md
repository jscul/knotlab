# Cost of the first joint payment after a separate six

Take one starting eight. Use the chronological names in the [frozen design](design.md) for the local trial. To reach an entrance in the original numbering, pay (1,2), (3,9), (4,10), (5,11), (6,12), (7,8), issuing from 9. This costs 1/162807321600 with every slot specified, or 3/134596 for these six consecutive pairs of origins. The last pair has just one partner per name and costs 1/14 despite 278 total offers. Its issue 39 through 44 is a separate six with missing weights two and four. This is one entrance. Many others exist.

Renumber the six locally 1 through 6. In its subsequent **local** history retain all descendant parts, including the sixes and pairs that split off. This integrates out only waiting for service among the other families. For a pair in one part of size c at a local draw on N eligible names, both partner counts are c−1. Both first-name orders give a combined price of 2/[N(c−1)]. Multiply by the number of pairs of the two origins to forget identities within an issue. These are conditional probabilities of actual growth. No resampling after departures is used.

Number the earlier groups 0,1,2,3 by their first slots 31,37,43,49. The four-digit word gives the order of their doubles. All five orders have the same prefix price to the 22nd local payment, with all six originals retired by payment four. They keep different missing tables on the named roster. Earlier origin records differ. Each has 94 eligible names and 3,179 offers, in parts of sizes 2,2,2,2,6,80.

| Earlier doubles | Partners of 41 and 53 | Pair (41,53) | Pay from their two issues | Pair (80,86) |
| --- | --- | --- | --- | --- |
| 0123 | 79,79 | 1/3713 | 4/3713 | 1/3713 |
| 1023 | 1,79 | 0 | 0 | 1/3713 |
| 0132 | 79,1 | 0 | 0 | 1/3713 |
| 1032 | 1,1 | 0 | 0 | 1/3713 |
| 0321 | 79,79 | 1/3713 | 4/3713 | 1/3713 |

The first four vary two earlier assignments separately. In the last row two **successful** assignments are compared by changing just the association of the two groups about to pay. Fix all the surviving names throughout. The full named tables of 0123 and 0321 agree **after** their joint payment. Both still distinguish their earlier assignments before it. The successful full 23-payment local record of origins for one specified order has probability

$$
 \frac{4294967296}{6497181091446782816892303483610593233664030625}.
$$

The [complete prices and witnesses](releases.json) give the named and origin products for every prefix of interest and the competing alternatives. In every trial, each of the sixes starting at 61 and 73 admits all mixed weights before the last test and after the substitute. The substitute keeps both trial names. After the successful trial those two whole sixes become separate. For each of the 64 assignments to each six, fixing it leaves exactly the same nonempty exterior table at weights 2,4, and none otherwise. The issue of the joint payment itself, 139 through 144, admits all five mixed weights. The released outputs are older than that payment.

[Forward projection](release.py) uses the full missing table represented by shared binary choices. It compares every menu and price to the ordinary association and splitting rule in the design. Omitting the associations first loses menu equality immediately after local payment 14. The script adds two to local names internally to use the common origin counter, and reports in local names. One order took 0.13 s and 38,628 KiB including both endings and the initial eight. Five such passes suggested 0.65 s and under 200 MiB. The complete five took 0.34 s and 69,104 KiB. From the repository root run `python3 -B research/ISSUE-SIZE-20261216-001/release.py`.

The [independent backward check](replay/README.md) also priced **consecutive global** payments at the specified entrance from one eight. When the local trial population is 94, the unserved exterior still has 26 names. With 120 eligible names the named positive price is 1/4740, or 1/1185 for those two origins. The later four-payment reader on a copy of the actual new issue succeeds. It also succeeds on the substitute's new issue. That one reading cannot identify this separation.

Review caught an off-path issue in an early draft of the ordinary comparison. The original eight shortened by one double is still the original group. A second double there cannot start a link for an intact issued six. The check now tests (1,2), (3,4), (5,9), (6,21) from the seed, requiring the last original pair 7,8 separate and no pending link. Adding that check left the five registered results byte for byte unchanged (0.35 s and 69,440 KiB).

For the origin record on 0123, the probability from the initial eight **with no outside interleavings** is
$$
 \frac{3}{75376068347256613590386190092372752283709440000}.
$$
One can multiply the six entrance factors, the 23 local prices and the 23 service factors $(6+4t)/(32+4t)$ for $0\le t<23$. This independent check agrees with every global product from the eight for the five orders and both endings. Before review was complete the backward draft omitted the first eight local services from its full-history products. The repaired [receipt](replay/receipt.json) includes these and tests equality with direct multiplication at each original draw. The conditional prices at the trial were unaffected.
