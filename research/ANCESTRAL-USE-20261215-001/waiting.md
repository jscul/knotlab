# What happens to the response during an interruption?

## Disjoint waiting can change a positive response

An additional check within the waiting question uses the [actual payments](waiting.py) and [all prices](waiting.json). Start with the even six 39–44 and choose D in the first record, a double within A. Its second issue 51–56 and output 63–68 each admit odd. They cannot both be odd together by the [surviving conditions](operation.md). Begin the next repetition on 63–68 with (63,64), which issues 69–74. While its four remaining names and this fresh six wait, pay (51,52), (53,54), (55,75) then either (56,81) or (56,76). Each alternative costs **1/1184** for those literal names on that draw, including all competitors.

The first alternative finishes the positive test on 51–56. This is possible only at odd entrance on that issue, hence only at even entrance on 63–68. The second alternative uses another name from the same birth as 75. At either entrance on 51–56 this works. In the three-payment test the second group can remain mixed even, and the two tested letters on 56 and the remaining first group can be reversed together with that group mixed in both words. Thus the rival leaves odd on 63–68 possible. The initial (63,64) payment works on either parity and uses names disjoint from this test. The conjunction can be evaluated in either order. No later payer is supplied on the basis of the earlier answer.

At this cut all ten waiting names can still meet one another. Their degrees are all 9 after the first alternative and 41 after the second. Complete the same cross version with (65,66), (69,99), (67,68). Its output after full turnover is now 111–116. Test it by (111,112), (113,114), (115,117) and (116,123). The same last pair is alive in both cases. Its price is **zero** after (56,81) and **1/2990** after (56,76), or **3/1495** for all six pairs of those origins. Every prefix payment is legal. The refusal is a property of this pair, with 754 other offers still present. Merely waiting without spending the ten names preserves enough competition for the upper bound. It does not preserve every answer that could have been passed.

This is a specified pair of histories within the [disjoint intervention control](test.md). It was chosen after the first derivation to check the exposed weakness. Its price is conditional at the named draw. We did not search for an optimal example or treat the histories as the fraction of all ways to interrupt. A one-case pilot took 0.03 seconds and 16,488 KiB, suggesting 0.06 seconds and under 34 MiB for both. Both took 0.04 seconds and 18,496 KiB under 256 MiB. Run from the root with

~~~sh
r=research/ANCESTRAL-USE-20261215-001
prlimit --as=268435456 -- python3 -B "$r/waiting.py" | cmp - "$r/waiting.json"
~~~
