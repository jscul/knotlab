# How a completed sequence changes the apparent choice

[Design](design.md) · [Proof](operation.md) · [Every factor](prices.json) · [Independent calculation](replay/README.md) · [Review](review/internal.md)

Use **X** for a payment between the two first issues of a round. Use **D** for a double within its first issue. The third payment is the only varying one. The common fourth payment makes the input to the next round. All four choices below are scored without steering the second from the result of the first. After both rounds the [common three payments and trial](design.md) test what the new six can do. No person supplies a letter.

## Two starting points from one beginning

1. Pay (1,2) at eight. Its issue 9–14 admits both parities in the missing words. At a **fixed** exterior only one parity is available. This opening has twelve eligible names, each with eleven partners.
2. Continue instead with (3,9), (4,10), (5,11), (6,12), (7,8). Its last payment makes an even-only six 39–44. Across all 32 names, the complete parts have sizes 2, 24 and 6. These are legal named preparations. The latter complete preparation by origins has probability **3/134596**. Even the first payment, certain by origin, costs 1/28 if literally named.

The permanent-parts control is given the entire initial permission menu at the stated opening, including which names share each part. It pays as growth does but keeps all names resulting from a payment in the paying part forever. It receives the same list of origins for observing the record. No supplied response or stored copy of the logical relation is used.

## What the draw itself can distinguish

A named pair costs the sum of its two reciprocal degrees divided by the eligible population, if allowed. Both processes include every other draw in that denominator. The two first issues of a round exchange roles before the third payment. Each of the 66 pairs among their twelve names is offered at the same price, **regardless of the incoming answer**. At the even opening the first named X and D cost 1/260 each. At the other opening they cost 1/190 each. Even the absolute price depends on the competitors. With all slots allowed, X has 36 choices, D has 15, and a double on the second issue has 15 more. Among just X and D the X share is 12/17. Among all three it is 6/11.

Now require the fourth payment to come immediately. After X at the even opening the remaining two original names must be opposite. They can only meet one another. There are 44 eligible names and that pair costs 1/22. After D each has 17 partners and the same pair costs 1/374. Thus two equally priced named choices contribute **17 to 1** among those particular completed named records. Among X and D by origins the completed ratio is 204 to 5. At the other opening the fourth pair costs 1/276 after either choice. Conditioning on the future can make an earlier choice look responsive. Actual completion does respond.

## What the next issue does

All trial pairs stay alive. None of the checked histories stops. Prices below are conditional on the specified prefix unless the column says whole. At each trial six pairs have the stated birth origins. The primary calculation counts all six candidates, while the independent receipt counts only those offered, zero for XX at even entrance. The [reconciliation](check_a.py) checks that distinction and all 96 positions. The right column is unconditional from the given opening for the full twelve consecutive payments by origin, including the test. The full record from the one knot includes the preparation above as a further factor. The [receipt](prices.json) also includes literal-name prices from the start, plus all matched control prices.

| Entrance | Two choices | After each, is odd possible? | Last named pair | Last by origin | Whole by origin |
| --- | --- | --- | --- | --- | --- |
| Even only | XX | no, no | 0 | 0 | 0 |
| Even only | XD | no, yes | 1/1254 | 1/209 | 1/10195350081242726400 |
| Even only | DX | yes, yes | 1/1862 | 3/931 | 1/58296227506847352422400 |
| Even only | DD | yes, yes | 1/1862 | 3/931 | 1/139910946016433645813760 |
| Both | XX | yes, yes | 1/1540 | 3/770 | 3/3677199585321521459200 |
| Both | XD or DX, each | yes, yes | 1/1540 | 3/770 | 1/2941759668257217167360 |
| Both | DD | yes, yes | 1/1540 | 3/770 | 1/7060223203817321201664 |

In the even-only case the last pair is literally (92,99). Each earlier choice can affect the same trial when the other is X. When the first was D, no choice at the next round can change the positive response. Even after a positive result there can still be other differences. XD and DX give the same positive answer, but their final prices differ. Neither the one answer nor its update describes the whole state.

The permanent parts agree on **all** offer menus on all four histories from the positive opening, and on both histories starting D at the even opening. With initial X at the even opening the first mismatch is the menu before the common fourth payment. The simpler process gives the XX final origin trial 3/931 and the whole record 1/24290094794519730176000. Growth refuses only this final draw along XX. All histories use the same origin protocol. Birth marks are observer information. Within a birth, permuting still-living names preserves both processes and all earlier origin observations. Therefore multiplying the origin prices along a representative history gives the full probability of the specified consecutive origin record. No conclusion about other ways to produce the outcome follows from that price.

## Reproduction

The [calculation](prices.py) uses the earlier exact missing-word operations and the independent permanent-parts control. Its single even XX pilot took 0.03 seconds and 14,060 KiB. Eight paths projected to about 0.24 seconds and under 120 MiB. Under a 512 MiB limit the full check took 0.07 seconds at 19,492 KiB. From the repository root run

~~~sh
r=research/ANCESTRAL-USE-20261215-001
prlimit --as=536870912 -- python3 -B "$r/prices.py" | cmp - "$r/prices.json"
~~~

The theorem is by local composition and symmetry. The exact replays check this measurement on the two stated preparations.
