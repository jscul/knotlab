# Exact weight and class checks

All 16 interior weights agreed between the rational recurrence and a separate calculation that expands the two binomial tails and integrates their product term by term. The row and column at size two are zero. All 100 mixed rectangle differences are strictly positive, including the 64 whose lower bounds touch size two. The smallest is $16{,}384/3{,}380{,}195$ at the rectangle from size 5 to 6 in both arguments. Thus the drop for shortening both arguments by one is at most the sum of their individual drops measured before either shortening. [Registered checks](../answers.md)

| $s\backslash t$ | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: |
| 3 | 5/13 | 19/39 | 347/663 | 6,785/12,597 |
| 4 | 19/39 | 141/221 | 2,927/4,199 | 3,755/5,187 |
| 5 | 347/663 | 2,927/4,199 | 22,609/29,393 | 232,835/289,731 |
| 6 | 6,785/12,597 | 3,755/5,187 | 232,835/289,731 | 1,221,071/1,448,655 |

The margin $6w_{66}-5$ is $27{,}717/482{,}885$, about 0.057399. Using one size-five group in the same expression gives $-17{,}215/96{,}577$. The positive margin is specific to the two size-six groups in this comparison.

## Twelve classes

Of the $3^{12}=531{,}441$ assignments of small, medium or large, 198,878 met all twelve requirements. Each had a large class and a medium-or-larger class differing in U, V and J. The large classes `000`, `01j` and `10i`, with every other class small, give exactly one such pair, `01j` with `10i`.

The requirements for a large `U=0` class and a large `V=0` class can both be dropped. The remaining ten requirements admitted 209,021 assignments and still forced the pair. Dropping any one of those ten admits a counterexample. For example, without large `J=0`, take `00i`, `01j`, `10j` and `11i` large and all others small. With both link projections dropped, take `00i`, `00j`, `010` and `100` large and all others small. Keeping just one link projection still admits three counterexamples for either choice of link. The exact receipts give counts and witnesses for every omission. A separate check fixes the large set and tries the maximal set of medium classes compatible with avoiding the pair.

The pilot varied eight classes and held four medium. It checked 6,561 assignments in 0.004 seconds of calculation, projecting about 0.3 seconds for the full enumeration. The full capped process used 0.33 seconds and 18,408 KiB peak resident memory. These checks concern the finite inequalities and the class implication. Prices, survival and actual uses under redraw belong to the separate process analysis. [Exact receipts](results.json)

```sh
check=research/CHANGING-PARTNERS-20261219-001/checkE
ulimit -v 1048576
python3 -B "$check/check.py" --pilot
python3 -B "$check/check.py"
```
