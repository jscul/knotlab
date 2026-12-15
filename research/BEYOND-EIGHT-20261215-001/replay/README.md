# Six-, ten- and twelve-name physical replays

The literal joins and the grouping from \(S,I\) reproduced all the recorded outcomes, including the held-out twelve-name prediction. The two second payments at each arity preserve a single complete part and give different recovered descriptions. [Predictions recorded before the replay](prediction.md) · [Checker](check.py)

## Two payments from one seed

Both histories first spend \((1,2)\). The second spends seed pair \((3,4)\) or the cross \((3,r+1)\).

| Law and second payment | Living groups by size | Recovered joining sites | Missing words | Positive \(S\) |
| --- | --- | --- | ---: | ---: |
| \(O_6\), seed pair | \(2,4,4\) | One-zero \(Q\) with a parity site on the two seed survivors | 264 | 45 of 45 |
| \(O_6\), cross | \(3,3,4\) | An even parity site on the three mixed groups | 252 | 45 of 45 |
| \(O_{10}\), seed pair | \(6,8,8\) | One restriction with six changing seed names and two invariant issue places | 2,031,744 | 231 of 231 |
| \(O_{10}\), cross | \(7,7,8\) | An even parity site on the three mixed groups | 2,016,252 | 231 of 231 |

After two seed payments let \(A\) be the seed remainder and \(B,U\) the issued groups. Both issues must mix. The seed condition is even total parity and \(M(A)\) or \(p(U)=0\). In the seed's local equation use the bits \(p(A)\) and \(y_B=1+p(B), y_U=1+p(U)\), which have even sum. The seed exclusions are the two constant assignments with both \(y\)'s zero. At six, \(M(A)\) is just \(p(A)=1\), so the admitted triple of invariant bits has exactly one zero. The parity equation on the two original seed survivors transmits \(p(A)\). At ten the six seed survivors stay directly attached to their restriction. After the cross, the literal missing relation instead requires all three groups mixed with even total parity. The central equation reads the three group parities by equality.

Take one name from each of the three groups at either arity. The overlapping \(I\) query is true after the second seed payment and false after the cross. At six, using both seed survivors and one issue name instead gives false at the even parity site of the two original names. At ten, using two seed survivors and one issue name gives true at their common restriction. Each case also has the checked four-name pattern \(0,1,1\) at two adjacent branching sites. The exact names, recovered directions and query values are recorded. [Six and ten data](six-ten.jsonl)

## Exhausting the seed

| Law | Payments | Living names | Missing words | Positive \(S\) | \(I\) on overlapping pairs across three groups | \(I\) on disjoint pairs across four groups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| \(O_{10}\) | 5 | 40 | 494,254,172,160 | 780 of 780 | 30 of 30 | 15 of 15 |
| \(O_{12}\), held out | 6 | 60 | 551,723,853,928,104,000 | 1,770 of 1,770 | 60 of 60 | 45 of 45 |

The independent projected tables require all groups mixed, with \(y_i=1+p(G_i)\) forming an even nonzero word. At ten, the five group parities sum to one and the central invariant restriction has degree five. At twelve, the six group parities sum to zero and the central invariant restriction has degree six. In both, the assignment of all group parities odd is excluded. The opposite bits on each restrictive link are \(p(G_i)\) at the branch and \(y_i\) at the center. The decoder recovered \(T_5\) with five eight-name branches and \(T_6\) with six ten-name branches. [Held-out twelve-name data](held-out.json)

Selected numerical effects use equal counting of distinct missing words.

| Case | Same-group pair \((d,C)\) | Across-group pair \((d,C)\) |
| --- | --- | --- |
| \(O_6\), seed pair | \((0,320)\) on \((5,6)\) | \((5/22,380)\) on \((5,7)\) |
| \(O_6\), cross | \((0,344)\) on \((4,5)\) | \((16/63,384)\) on \((4,8)\) |
| \(O_{10}\), seed pair | \((0,1064896)\) on \((5,6)\) | \((125/10582,1081280)\) on \((5,11)\) |
| \(O_{10}\), cross | \((0,1073024)\) on \((4,5)\) | \((7936/504063,1089024)\) on \((4,12)\) |
| \(O_{10}\), exhausted | \((0,300547570688)\) on \((11,12)\) | \((159521/3891520,302628727808)\) on \((11,19)\) |
| \(O_{12}\), exhausted | \((0,300041351511154688)\) on \((13,14)\) | \((24597525/1359742934,300598825339371488)\) on \((13,23)\) |

## Method

For each payment, enumerate the possible four assignments to its two hidden letters. A surviving weight row is missing after the join exactly when all assignments admitted by the new copy are missing on the old side. Counts of ones suffice inside surviving names of one issue because their permutations preserve the written constraints. Binomial coefficients recover the number of words that have each row of weights.

To answer \(S\) and \(I\), reserve the actual marked names, choose their starting bits and test the relevant shifts of the same exterior weight row. Packed integer masks check all possible exterior weight rows together. Grouping receives only the living labels and the resulting Boolean queries. It finds parts with \(S\), then groups with the rooted four-name comparison and identifies sites with overlapping and disjoint \(I\). The grouping is checked against the predicted directions only after it runs. Exact \(d,C\) use the two differing orientations of each selected pair and their multiplicities. Neither the projected formula nor the predicted grouping acts as an input to the Boolean matcher. [Grouping procedure](../../COMMON-SETTING-20261215-001/inverse.md)

The pilot on the six-name seed-pair case took 0.02 seconds. All six- and ten-name cases took 0.13 seconds and 16 MiB. The held-out run took 2.90 seconds and 118 MiB. It used 250,096 missing weight rows and did not enumerate assignments on 60 names. These are finite tests of the inferred descriptions and signs.

~~~sh
timeout 25s prlimit --as=536870912 -- python3 -B research/BEYOND-EIGHT-20261215-001/replay/check.py 6w
timeout 35s prlimit --as=536870912 -- python3 -B research/BEYOND-EIGHT-20261215-001/replay/check.py six-ten
timeout 45s prlimit --as=536870912 -- python3 -B research/BEYOND-EIGHT-20261215-001/replay/check.py 12e
~~~
