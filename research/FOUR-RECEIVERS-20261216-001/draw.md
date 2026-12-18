# The free draw after the turnover, and the price of the record

**At the collected cut the free draw is blind to the role. After the transfer, once the output of U has been read odd, it is not.** In the second reading registered by [entrance.md](entrance.md#the-free-draw-two-readings-both-computed), one payment is drawn at the cut before any reading. It designates P, Q or R each with chance 15/3772, and the common prescription is then refused exactly for P. Every fraction the advisor predicted for this reading holds. In the first reading, which is adopted, the next payment is drawn after the transfer and after the output of U is read odd. It designates P's output with chance 1/68 and Q's or R's with 5/2924 each, 43/5 times less. The reading of U selected the settings at which P's old sign is even. So P's output became a separate mixed even six, each of its names with 5 legal partners, while Q's and R's outputs stay in a part of 44 with 43 partners each. The draw therefore designates the output on which the prescription will be refused more often than either other output. Without the target's rank name a designation has chance 53/2924, and 43/53 of it is refused. A describer without the matching can see the role in this state, but cannot tell the second history from the first: the second history gives every chance here with P and Q exchanged. The record is a route prepared by hand with one freely drawn payment in it, and every price is exact. [Code](draw.py) · [Output](draw.json) · [Turnover](turnover.md)

## The weighting and the two readings

The weighting is the frozen draw: a uniformly drawn eligible first name, then a uniformly drawn legal partner. A pair $i,j$ has chance $(1/e)(1/d_i+1/d_j)$, with $e$ the number of eligible names and $d$ the numbers of legal partners. Every living name competes, and every living name was eligible in both states below. For each state I enumerated every legal pair from the exact menu, and the chances sum to one exactly. Both readings are on the first history. The second history is checked at the end.

1. **After the transfer (adopted).** The state is the cut, then the sixteen payments of the transfer, then the four-payment reader on the output of U, which pays. The next payment is drawn freely. It designates X when both names lie in the output of X, for X among P, Q, R. The common prescription then finishes the four-payment reader on the designated output, starting from the drawn pair.
2. **At the collected cut (the advisor's reading).** One payment is drawn among all 328 names before any reading. It designates X when both names lie in X. The prescription is written only in "U" and "the target". It reads U odd and then finishes the reader on the target.

## Reading 1: after the transfer, with the output of U read odd

The state has 408 names, all eligible. Its parts are 2×4, 6×7 (the six exterior sixes and P's output), 16×2 (U's companions, P's companions), 22 (the remainder of U's reader), 26×10 and 44 (the 22 descendants of Q and the 22 of R). Each part is a complete menu.

| Outcome of the next free payment | Legal pairs | Chance |
|---|---:|---|
| **Designates P**: both names in P's output | 15 | **1/68** |
| **Designates Q**: both names in Q's output | 15 | **5/2924** |
| Failure: the third issue R, both names in R's output | 15 | 5/2924 |
| Failure: a payment between two outputs (only Q's with R's is legal) | 36 | 3/731 |
| Failure: inside the descendants of U (its output is spent): U's companions | 120 | 2/51 |
| Failure: inside the descendants of U: the reader's remainder | 231 | 11/204 |
| Failure: outside the outputs, the companions: P's companions | 120 | 2/51 |
| Failure: outside the outputs, the companions: Q's and R's companions, alone or with an output | 880 | 220/2193 |
| Failure: outside, the rest of the population | 3,344 | 38/51 (= 304/408) |
| **Total** | 4,776 | 1 |

There is no "double of U's output" here, since the reader spent all six of its names. Its place is taken by payments inside U's other descendants, 19/204 in all. One named pair costs 1/1020 inside P's output, as (531, 532) with 5 and 5 partners. Inside Q's output, as (555, 556), and inside R's, as (579, 580), it costs 1/8772, with 43 and 43 partners. A name of P's output paired with a name of Q's or R's is refused.

**The prescription after each designation.** It finishes the reader from the drawn pair: the next two names of the output are doubled, the fifth name is paid with the first of the first new issue, and the sixth is tried with the first of the second. By symmetry inside one birth the verdict and prices do not depend on which pair was drawn. Two different drawn pairs in each output give the same prices (checked).

| Designated | Second double | Fifth with first | Sixth with second | Verdict | Price after the draw: named, family |
|---|---|---|---|---|---|
| P | (533, 534) 1/1854, part 10 | (535, 609) 1/2704, part 14 | (536, 615) **refused**: 11 against 5 partners, parts 12 and 6 | refused at its fourth payment | 0 |
| Q | (557, 558) 1/9682, part 48 | (559, 609) 1/10608 | (560, 615) 1/11550 | pays | 1/1,186,261,876,800; 1/23,122,804,320 |
| R | (581, 582) 1/9682 | (583, 609) 1/10608 | (584, 615) 1/11550 | pays | the same as Q |

**Without the target's rank name.** A designation of one of the three outputs has chance 15/1020 + 2 × 15/8772 = 53/2924. A share of 43/53 of it is refused, since the designation of P is 43/53 of the whole.

## Reading 2: at the collected cut

The state has 328 names, all eligible. The four receiving issues are one complete part of 24, so each of their names has 23 partners.

| Outcome of the payment drawn at the cut | Legal pairs | Chance | Advisor's value |
|---|---:|---|---|
| **Designates P** | 15 | **15/3772** | 15/3772, holds |
| **Designates Q** | 15 | **15/3772** | 15/3772, holds |
| Failure: the third issue R | 15 | 15/3772 | 15/3772, holds |
| Failure: a double of U | 15 | 15/3772 | 15/3772, holds |
| Failure: a payment between two issues | 216 | 54/943 (= 216/3772) | 216/3772, holds |
| Failure: outside the issues (no companions exist yet) | 3,344 | 38/41 (= 304/328) | 304/328, holds |

**The prescription after each designation.** The drawn pair is the target's first double. Then U is read: (465, 466) 1/4482, (467, 468) 1/5208, (469, 495) 1/5950, (470, 501) 1/6708, all in the receiving part, which grows from 28 to 40 names. The target's reader is then finished. Its four payments have no payment between them that uses the target's names or its reader's births, so the reader's hypotheses hold, with U's reading made between them.

| Designated | Second double | Fifth with first | Sixth with second | Verdict | Price after the draw: named, family |
|---|---|---|---|---|---|
| P | (473, 474) 1/1566, part 10 | (475, 489) 1/2288, part 14 | (476, 519) **refused**: 11 against 5 partners | refused | 0 |
| Q | (479, 480) 1/2610, part 16 | (481, 489) 1/3344, part 20 | (482, 519) 1/4094, part 24 | pays | 1/33,289,514,536,488,052,018,176,000; 1/8,290,650,262,422,528,000 |
| R | (485, 486) 1/2610 | (487, 489) 1/3344 | (488, 519) 1/4094 | pays | the same as Q |

**Without the target's rank name.** A designation has chance 45/3772 and one third of it is refused, exactly as the advisor predicted. Its other checks also hold: every one of the 328 names is eligible, every pair inside the part of 24 is legal, and the prescription is refused exactly for P.

## Is the draw blind to the role?

**At the collected cut, yes.** The three designations have one chance, 15/3772, and so does the double of U, because the part of 24 is a complete menu. Every name in it has 23 partners whatever its issue. The role shows only afterwards, when the prescription is refused for one of the three targets.

**After the transfer with U's output read odd, no.** P's output is designated with chance 1/68, and Q's and R's with 5/2924 each: 43/5 times less.

What changed who can pay is the reading of U. Just after the transfer the 88 descendants are one complete part. Every name of every output has 87 partners, and the outputs of P, Q and R are designated with one chance, 15 × 2/(392 × 87) each. The menu is then unchanged by exchanging the descendants of any two of P, Q, R ([turnover](turnover.md#the-readings-after-the-transfer)). A completed reader leaves exactly the settings at which the read six admitted an odd word. Here those are the settings with U's output odd, hence U's old sign odd and U's companions' total even (turnover, Theorem 5). The collected lists with U odd are 1001 and 1010, so P's old sign is even at every remaining setting. P's 22 descendants then have totals 0. Their output is mixed even at every setting and is tied to nothing. A name of P's output can now reverse only with another name of that six, so it has 5 legal partners. Q's and R's old signs still satisfy $\sigma_Q+\sigma_R=1$, which ties their 44 descendants into one part, so each name of their outputs keeps 43 partners. Under the frozen draw a pair whose names have few partners is drawn more often, since the second draw is uniform over the first name's partners. So the reading of U made the excluded output 43/5 times as easy to designate as either other output.

## What a describer without the matching learns from one draw

A describer who sees this state without rank names can see the role. After the reading of U's output, one output is a separate even six and the other two share a part of 44. The draw itself also points to the role: given that some output is designated, it is the excluded one with chance 43/53. One payment between a companion of U and a companion of another issue shows the same role with no output and no reader ([turnover](turnover.md#the-registered-controls)). What the describer does not learn is which history they are in. The second history's state at every step is the first's with P and Q exchanged, and every chance above has the same value on it with P and Q exchanged (computation, `draw.json`). So every record without rank names has the same distribution on both histories, and one draw, or any number of draws, cannot tell the second history from the first. The named tables of the two histories differ, but only by that exchange. By the first test the two histories are one set of payments in two orders, so their difference is not a distinction that the draw could detect. At the collected cut a single designation tells a describer nothing about the role either, since all three designations have one chance.

## The price of the whole record

Exact consecutive schedules, every competitor counted. "Named" is the product of the named prices. "Origins" multiplies by the number of living pairs with the same payer births. "Family" uses only the 24 receiving names and their descendants, so other draws may come between the payments. That rests on two facts: a payment of two names in different parts is never legal, so outside payments leave the family's parts alone (proof in `review/internal.md`, "Parts never join"); and the family is served again with probability one, which is cited from the issue-size study and not rechecked here. Approximate values are for reading; exact fractions are in `draw.json`.

| Record | Named | Origins | Family |
|---|---|---|---|
| The preparation, seed to cut (first test) | 4.0003 × 10⁻²⁶⁴ | 2.9092 × 10⁻¹⁷⁹ | — |
| The transfer, from the cut | 7.0993 × 10⁻⁶⁴ | 7.8234 × 10⁻⁵⁰ | 2.7668 × 10⁻⁵⁰ |
| The transfer, from the seed | 2.8399 × 10⁻³²⁷ | 2.2760 × 10⁻²²⁸ | — |
| One output's reader, after the transfer | 1/116,740,640,448,432,000 | 1/18,015,530,933,400 | 1/361,693,908,576,000 |
| … from the cut | 6.0812 × 10⁻⁸¹ | | 7.6496 × 10⁻⁶⁵ |
| … from the seed | 2.4326 × 10⁻³⁴⁴ | | |
| U then Q (or U then R), after the transfer | 1/1,214,790,167,692,638,907,584,921,907,200,000 | 1/28,930,188,035,661,458,513,968,000 | 1/18,700,512,026,807,996,708,843,520,000 |
| … from the cut | 5.8440 × 10⁻⁹⁷ | | 1.4795 × 10⁻⁷⁸ |
| … from the seed | 2.3378 × 10⁻³⁶⁰ | | |
| U then P; U, Q, then R; U, P, then R | 0 | 0 | 0 |
| Reading 1 record: transfer, U read, the draw designating Q (any pair inside), the prescription; from the cut | 8.7660 × 10⁻⁹⁶ | | |
| … the same with one named pair drawn (this is the schedule U then Q) | 5.8440 × 10⁻⁹⁷ | | |
| … from the seed, any pair inside | 3.5066 × 10⁻³⁵⁹ | | |
| Reading 1 record designating P | 0 | | |
| Reading 2 record: the draw designating Q (any pair inside), U read, the target finished; from the cut | 1/8,371,203,255,442,195,480,837,324,800 | | |
| … with one named pair drawn | 1/125,568,048,831,632,932,212,559,872,000 | | 1/2,288,219,472,428,617,728,000 |
| … from the seed, any pair inside | 4.7786 × 10⁻²⁹² | | |
| Reading 2 record designating P | 0 | | |

The records designating R have the same prices as those designating Q. The prices from the seed multiply the first test's preparation price, of one exact schedule, by the price of the record. Each is a lower bound for reaching the same tables, since arrival by other routes was not counted (not run).

**Which kind it is.** Each record is a **route prepared by hand**: the preparation, the transfer, the reader and the prescription are supplied. It contains one freely drawn payment, the designation. Every step has a positive exact chance under the free draw, so each paying record is a positive finite route in the sense of an event of positive chance. But it is not free growth. It is also not a line selected at every step: it is finite, its price is exact, and nothing in it is conditioned on an outcome except through the registered readings. The route on P, though prepared the same way, has chance zero at its last trial.

## Check on the second history

On the second history both readings were run with the same code. Reading 1 gives the first history's chances with P and Q exchanged: Q's output is designated with 1/68, P's and R's with 5/2924. Reading 2 gives the first history's chances unchanged. Both are checked in `draw.json`. This is a check of the code and nothing more than the renaming.

## Assumptions and scaffolds

* **Scaffold: the two designation rules** and the prescription written in "U" and "the target", as registered in entrance.md. The prescription starts from the drawn pair.
* **Scaffold: the reading of U by prescription** before the draw in reading 1.
* **Default: the adopted reading** is reading 1, as entrance.md registers. Both are reported.
* **Default: the failure classes.** "A double of U or of its output" becomes "a payment inside U's other descendants" in reading 1, since U's output is spent. "A payment between two of them" is a payment between two outputs in reading 1 and between two issues in reading 2. "Outside" is split into the companions and the rest of the population.
* **Default: symmetry inside a birth** for the prescription's prices, checked on two drawn pairs per output.

## Compute and reproduction

The whole run took 4.4 s and 443 MB peak under an 8 GiB address cap.

```sh
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/draw.py
```
