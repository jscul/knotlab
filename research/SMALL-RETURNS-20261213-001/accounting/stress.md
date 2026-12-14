# What changing the two prices buys

**Statement.** Start at any actual loss acting on a whole part of ten or twelve. Follow every direct loss at either size and every one reached through **one** other loss acting on a whole part of eight or any even size from fourteen through twenty-four. Also admit any one larger intermediate from the two-millionth family payment on. All intervening physical work is retained. Under uniform eligible name then uniform legal partner, the mean total price of the distinct returns is less than $0.986747$ times the starting price. Price ten at $13/20$ and twelve at one. The drawing does not read these prices.

**Calculation.** Use [both passes of the conditional bound](../passage/proof.md) with the new target prices. Start afresh in each [calculation](stress.py). The first pass retains the unit price per payment in all unresolved work. The second uses the maximum of one and the first-pass prices, including the price at each split that could serve as an intermediate. Clear every price-dependent cache at that change. Every intermediate uses its own new omission. Several ways to reach one endpoint still give only one return. The estimate may charge additional copies. Several physical small losses can occur before the return tested.

| Largest early intermediate | Price at ten | Maximum price in the second pass | Bound from ten | Bound from twelve |
| ---: | ---: | ---: | ---: | ---: |
| 24 | 1 | 2.08950786 | 0.64299335 | 1.04934810 |
| 24 | 0.65 | 1.82844532 | 0.55878763 | 0.95279980 |
| 26 | 0.65 | 2.12439652 | 0.64641619 | 1.06844955 |
| 26 | 0.55 | 2.06991779 | 0.63154972 | 1.04914092 |
| 26 | 0 | 1.93243246 | 0.59175671 | 1.00291817 |

The first row is the [equal-price comparison](../passage/proof.md). At the other four rows the maximizing initial splits put the source receipt in an eight, leaving six or eight others together. These maxima bound the bill over a larger set than the actual histories. The maximizing splits need not achieve those bills.

For all remaining late intermediates, use the [independent tail calculation](../parts/passage_review.md#independent-tail-calculation). Every endpoint costs at most one. With $z=1999999$ the additional cost is bounded by
$$
  12/z + (48+64/z)/\sqrt z < 0.033947157 .
$$
The inequality can be checked by squaring after subtracting $12/z$. This is a uniform estimate, with no simulation to that cutoff. Thus for the second row the respective ratios are less than $0.911900$ and $0.986747$. At each reached small endpoint the same conditional bound applies, with earlier work fully retained. Iterating and dividing by the smallest endpoint price bounds the expected number of distinct endpoints after $j$ passages by $(20/13)(0.986747)^j$ at either start. This tends to zero. It rules out a continuing line made of these passages even if chosen afterwards. The [independent check](../parts/passage_review.md#width-twenty-four-with-different-endpoint-prices) reproduced both prices.

**A limit on this calculation.** At twenty-six, even making the ten free leaves the computed twelve-to-twelve bill above one. With twelve priced at one, increasing ten from zero through one can only increase this upper estimate. The first pass uses nonnegative costs and a fixed unit residual. In the second pass the intermediate charges and their common ceiling cannot decrease. The residual rank coefficients are nonnegative. Every mean, minimum, maximum, addition and upward rounding preserves order. So changing just these two prices with this normalization and these same twelve levels of calculation cannot pay for all early twenty-sixes. This is a failure of one upper bound. It gives no lower estimate of how often real losses renew. The first size unproved by that extension is twenty-six. Even many consecutive smaller intervening causes would need a separate argument.

The depth-three timing check at width twenty-four took 2.92 seconds. Each full depth-twelve calculation took 14 to 16 seconds with at most 33 MiB resident under 512 MiB. The depth controls only how many conditional steps are examined explicitly. The rest are priced, not discarded.

~~~sh
for args in '100000000 24' '65000000 24' '65000000 26' '55000000 26' '0 26'
do
    timeout 90s prlimit --as=536870912 -- python3 -B research/SMALL-RETURNS-20261213-001/accounting/stress.py $args
done
~~~

For the zero-ten control, the [directed checks](limit.py) give $1.00291810$ downward and $1.00291817$ upward on the same split of the twelve into two eights. These bracket the formula itself. The downward number is **not** a lower bound for a physical return rate. Each residual subtraction is checked against the number of already depleted sites. See the [independent monotonicity check](../parts/passage_review.md#width-twenty-six-and-the-ten-name-fee). These checks took about 17 seconds per direction.

~~~sh
for direction in down up
do
    timeout 75s prlimit --as=536870912 -- python3 -B research/SMALL-RETURNS-20261213-001/accounting/limit.py "$direction"
done
~~~
