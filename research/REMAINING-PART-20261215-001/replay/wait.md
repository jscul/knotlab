# Physical check of the wait with departing triples

Replay one and two repetitions of the ten-payment wait from the standard seeded J. Check the complete source relation, the actual and matched source watches, every named payment and its whole-family price. Check that the same untouched candidate stays in the continuing part, and exactly two physical triples leave at each specified division. Test the named final fourth and a rival that keeps the original first use of the candidate. Use a timed pilot and a 2 GiB cap. [Waiting construction](../scale/wait.md)

## The ten-payment wait

The standard source is \(J=(45,51)\) at birth nine. Its full prepayment relation has 5,640 missing words on 14 names. Its daughters are the opposite pair (43,44) and the ordinary even part of 16. The exact reproducible seed prefix and all issue names are in the ledger. [Literal results](wait.json)

Each named departure separates the intact even Z issue and the independent part of 24. The latter contains two physical triples from X and Y and the three new sixes that their singles produced. Both triples had used exactly three single payments and had never paid a double. The entire 30 shares the candidate's part immediately before departure. The two source loops have no additional loss inside the wait.

| Repetitions | Whole-family services after J | Continuing sizes after departures | Raw shares | Corrected shares at departures |
| ---: | ---: | --- | --- | --- |
| 1 | 14 | 26 | \(6/55\) | \(12/275\) |
| 2 | 24 | 26, 36 | \(6/55,\ 6/65\) | \(12/275,\ 6/455\) |

Every prescribed actor size equals \(16+10j+4l\) at local prepayment rank \(10j+l\), including the four finishing services. The family size is \(18+4i\) at rank \(i\). The conditional prices are \(6.93289\times10^{-40}\) and \(3.84865\times10^{-73}\), respectively. Exact products are in the ledger. They sum out work outside the whole original J family. The full-system price of the exact seeded order is also recorded.

After round \(j\), indexed from zero, \(j+3\) provisional triples drop to \(j+1\). The original ten-payment sequence does give a harmonic sum of raw shares. With the smaller denominator, the corrected share is
\[
 \left[\frac{3(j+3)}{55+10j}-\frac{3(j+1)}{25+10j}\right]_+.
\]
The numerator over the common denominator is \(60-30j\). Only the first two corrections are positive.

## The added clearance

For the [eleventh-service variant](../price/routes.md) the first round is unchanged. After every later departure, the just freed old W name pays one member of that round's old H triple. Its other two names leave as an opposite pair. This service does not touch the first H tail, the first E, the next W or the candidate. It is an explicit extra fourth single. There is zero corrected share at the clearance itself, since the H triple it uses is excluded from the provisional roster for this draw.

| Repetitions | Whole-family services after J | Departures | Additional clearances | Corrected shares at departures | Conditional named price |
| ---: | ---: | --- | --- | --- | ---: |
| 2 | 25 | 10, 20 | 21 | \(12/275,\ 6/455\) | \(1.59100\times10^{-76}\) |
| 3 | 36 | 10, 20, 31 | 21, 32 | \(12/275,\ 6/455,\ 102/3619\) | \(3.85665\times10^{-116}\) |

From the second round four provisional triples drop to two at departure, then the clearance leaves just the first old H triple in the continuing part. The opening sizes in those later rounds are 26, 38, 50 and so on. At opening size \(c\) the verified formula for the corrected share is \(12/(c+39)-6/(c+9)=6(c-21)/[(c+39)(c+9)]\). Its terms are positive and have a divergent sum. For the untouched candidate of five the corresponding \(\delta_*\) is \(11/50\) of this corrected share under the stated coefficients. Both named schedules include all their actual costs. The divergence concerns the size of the sum along legal prepared waits.

## A genuine final fourth

In all four comparisons, changing just \(J\) to (51,52) saves (43,49) at the source and (49,70) at the later fourth. The actual A five is untouched during the entire wait. The last four payments spend the remaining name of the source's W, then make three singles on A. The fourth A single, counting the actual source, loses (49,70). The same watched distinctions survive through every replay. The alternative (45,52) keeps the original A use. It is legal through the full suffix and loses both watches as on actual. No work beyond the recorded tape is required.

The literal replay checks both reverse payer orientations at every row. A separate physical replay checks all part menus immediately before and after each departure. At the seeded source and at the divisions, the complete missing relations also factor exactly as claimed. The two-panel pilot took 1.70 seconds at 93,372 KiB. All four panels took 6.52 seconds at 209,704 KiB under a 2 GiB cap and a 75-second limit. A capped repeat reproduced identical bytes, and separate arithmetic verified the prices and the departing shares. These finite checks concern the specified templates. The probability of arbitrary future waits remains a separate question. [Reproducer](wait.py)

~~~sh
.venv/bin/python -B research/REMAINING-PART-20261215-001/replay/wait.py
~~~
