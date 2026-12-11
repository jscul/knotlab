# A second route from the written knots to the missing words

The [coordinator's replay](crosscheck.py) constructs just the ancestors required through the next H use at T = 2, 4, 8, 16 and 32, separately for the five- and six-knot starts. It uses the pulse arithmetic to **propose** ten finite histories. For every physical write after the first it hands the unordered earlier knots to the [independent reader](finite/reader.py), with no proposed roles. All 4,101 proposed pairs were on offer. The reader's final assignment was unique for each history and gave every proposed input pair its intended output. This tests a choice of histories. The [proof for every fair history](supply/proof.md) does not assume that order.

## Which observed letters suffice to force another?

At fixed a, with b opposite a, start each observed signal with just its own singleton set. For an implication from two signals to a third, take all unions of a set from each input, add the resulting sets to the output and discard strict supersets. The order of the physical introductions makes this a single pass. The resulting sets are exactly the inclusion-minimal sets of observed true letters sufficient to force each signal. This follows by induction, since a true conclusion is either given or has both inputs derived. All other signals can be left false and the private names completed. The [logical argument](logic/proof.md) explains why the two unequal settings include everything that the two equal settings allow on these observations.

The code uses one bit per observed name in the order H(1), then the earlier products with up to two interior R per interval, then H(T), the product at T and H(T+1). In the [audit data](crosscheck.json) the indices in “supports” start at zero. Singleton self-supports are left out. The sole nonsingleton support for H(T) is the full earlier list. For H(T+1) the two minimal sets use the last product with either H(T) or all of H(T)'s earlier support. No other measured signal has a nonsingleton support.

With the product letter already among the observations, cutting its own producer keeps this table. Cutting its **use on H** removes one of the two successive requirements, freeing all words. The check distinguishes 40 such uses over the ten histories, including repeats across histories. With only the positive H advances returned to the common E in the six-knot comparison, no nonsingleton supports remain on the same observations. E can be left false when a and b differ. The script separately tests 30 return comparisons with equal a,b, including the Q repair and the two terminal repairs. These comparisons use the [exact projection of the physical writes](logic/proof.md).

The [second calculation](projected.py) evaluates those minimal sets on every word and its complement. It sends the resulting exclusion clauses to the canonical knot checker and requires the complete allowed count, the stated missing words, full proper projections and the correct minimum width. This checks the projected relation. A separate [literal replay](referee/review.md) checks the physical constraints directly through width 13.

| T | Knots, five-start | Knots, six-start | Names read | Allowed | Missing words |
| --- | --- | --- | --- | --- | --- |
| 2 | 65 | 66 | 5 | 30 | 00110 and 11001 |
| 4 | 129 | 130 | 7 | 126 | 0000110 and 1111001 |
| 8 | 279 | 280 | 10 | 1,022 | 0000000110 and 1111111001 |
| 16 | 505 | 506 | 13 | 8,190 | 0000000000110 and 1111111111001 |
| 32 | 1075 | 1076 | 16 | 65,534 | 0000000000000110 and 1111111111111001 |

[Checker output](projected.json). The first four sizes were registered. The fifth tests the proved pattern one step further. Neither check assumes independent histories. Under a 768 MiB cap the T = 2 reader pilot took 0.19 seconds for both starts. The full reader and support check took 13.43 seconds and used less than 17 MiB. The projected check through width 10 took 0.13 seconds. Through width 16 it took 1.86 seconds and used less than 52 MiB. Run from the repository root.

```sh
R=research/PRODUCT-HELPER-20261211-001
prlimit --as=805306368 -- .venv/bin/python -B "$R/crosscheck.py"
PYTHONPATH=tools prlimit --as=805306368 -- .venv/bin/python -B "$R/projected.py"
```

## Checking the longest case directly

The [combined check](bridge.py) passes all 581 knots of the referee's physical replay to the independent present-pattern reader. It recovers all 293 signal names in their intended roles. It also uses a different solver on the physical knots of the coordinator's two T = 32 histories. With no shared letters fixed, the solver tried every one of the 65,536 words on each. It missed just the two words predicted above. For each of six products it removed each of the two physical knots of its H use, then in separate checks each of the two knots of its creation. In both starts, all twelve use omissions released both missing words and all twelve creation omissions left both missing. An omission can only add allowed words. [Results](bridge.json)

With the same 768 MiB limit, the check through ten names took 0.09 seconds. At 16 it took 11.35 seconds and used less than 24 MiB.

```sh
prlimit --as=805306368 -- .venv/bin/python -B research/PRODUCT-HELPER-20261211-001/bridge.py
```
