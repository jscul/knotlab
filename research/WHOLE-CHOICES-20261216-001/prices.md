# Which payment uses the joint difference?

Here are the two entrance types as **controls**. Supply a separate six with the mixed even words missing (E), or a separate six with the entire odd class missing (O). Ignore its old birth ranks at first. Number its six members 3 through 8 and each successive local birth from 9. Every subsequent local service includes **all** descendant parts of that six. The actual draw is a uniformly eligible first name followed by a uniform legal partner. At T eligible names the next pair in a complete part of size c costs $2/[T(c-1)]$. When origins alone are observed, multiply by all choices of the slots of those origins. Every outside competitor within this local observation counts. A refusal is a zero price with the two names still available.

## Replace the six and read twice

Pay (3,4), (5,6), (7,8) for the three whole new sixes A,B,C beginning at 9,15,21. All original names are spent. There are 18 living names and all pairs can pay, on both preparations. Read A by paying (9,10), (11,12), (13,27), (14,33). Next read B by (15,16), (17,18), (19,51), (20,57). The last pair needs both reads to succeed.

| Local payment | Part sizes before, E | Part sizes before, O | Named price E | Named price O |
| --- | --- | --- | --- | --- |
| 1 to 3 | 6 then 10 then 14 | same | 1/15, 1/45, 1/91 | same |
| 4 to 7 | 18 then 22 then 26 then 30 | same | 1/153, 1/231, 1/325, 1/435 | same |
| 8 | 6,6,22 | 12,22 | 1/85 | 1/187 |
| 9 | 6,10,22 | 16,22 | 1/171 | 1/285 |
| 10 | 6,14,22 | 20,22 | 1/273 | 1/399 |
| 11 | 6,6,12,22 | 22,24 | 0 | 1/529 |

The first different menu and named price on this schedule occur at payment eight. Already there a payment between B and C works only on O, with 36 possible pairs and total price $36/187$. That uses the result of the first read and does not require the second full read. Staying with the two registered tests gives a first refusal at eleven. There 20 has eleven partners and 57 has five on E. They cannot meet each other. On O each has 23, including the other.

With the opening six pooled and subsequent origins visible, the probability of the prescribed record through ten is $256/494991306434625$ on E and $256/2652645719098375$ on O. Through eleven it is zero on E and $1536/1403249585403040375$ on O. These are unconditional probabilities from the separate six in its own local order. Interchangeability within a birth holds throughout. Each of the six choices of two different issues in order has the same result. The successful payment observes no letter value.

[Forward projection](readers.py) checked both finite input relations with the canonical checker and listed every actual missing word at 18 names. It finds 28,800 words for each sign pattern 100,010,001 on E. On O it finds 27,000 words for 000 and 30,720 each for 110,101,011. These counts describe support. They do not weight the draw. [All local prices](readers.json)

## Earlier history and competition

In the [70-payment preparation](../KEEP-THE-BLOCK-20261215-001/paired/check.md), E consists of slots 393 through 398 from one issue. O consists of 62,200,212,218,242,248 from different earlier issues. They already occupy **different independent parts** in a population of 288. Swapping the two groups as wholes in the presentation cannot transmit an earlier choice into the same parent pairs. Keeping earlier origins also gives a diagnostic at the very first payment. For a specified pair of slots the global price on either is 1/720. On the actual birth marks it is 1/48 for an E double by origins, but 1/720 for the specified two O origins. This is why the pooled six control is separately identified.

For the same consecutive 11 **global** draws after the cut multiply each named local price at step j, starting at j=1, by $[6+4(j-1)]/[288+4(j-1)]$. The outside 282 names still compete. The final named price on O is 1/3772. The full consecutive origin price from that cut on O, with actual birth origins retained, is $1/297625830224597422874726400000$. Multiply once more by the price of reaching the registered cut for that complete path from the original eight. [Independent calculation of all 70 earlier draws, subsequent prices and refusals](replay/README.md). None of these prices is the probability among all routes of finding two qualifying groups.

## Simpler explanation

Give the [ordinary rule](../ISSUE-SIZE-20261216-001/design.md) an unlinked separate six with all slots siblings. Under either preparation that is the same ordinary input. By the second collection payment the last two original names are separated, while the logical comparison still has a single part of size 14. Its third local pair would cost 1/7 in the ordinary process instead of 1/91. Even supplying the same single part of 18 names in three identical unlinked groups on both trials would give identical future laws in that comparison. Give the ordinary rule O's six distinct singleton birth groups on the supplied separate six instead. All three collections now pay, leaving 18 names together. In the first read, the double starts a link, the second double cancels it and separates the older pair. The next specified cross is refused, three payments into that read. This control with the actual old origins also fails to reproduce O. Neither comparison asks the ordinary process to produce O from its own start.

One ordered pair of readers on both sides took 0.29 s at 18,248 KiB including both canonical checks. Six such choices suggested under two seconds. The six choices together took 1.16 s and 32,212 KiB. The additional check of the earlier cross and the ordinary singleton control left the previous prices unchanged (0.30 s pilot, 1.17 s and 33,688 KiB complete). Run `python3 -B research/WHOLE-CHOICES-20261216-001/readers.py` from the repository root.
