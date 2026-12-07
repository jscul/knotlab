# Counting both closing payments does not narrow the final distribution about six

**At 65,536 written knots including the seed, doubling the weight of an old closing raised the mean absolute deviation from six from 1.76651 to 1.78119.** This was the registered spread measure, with one vote per tape. It rose in 14 of the 16 matched pairs. More names nevertheless closed with exactly six incident knots, and the mean number of incident knots moved closer to six in every tape. Thus those two observations answer different questions about the distribution. [Frozen comparison](../ROUGH-JOINS-AND-CLOSINGS-20261206-001/instrument.md) · [All paired and pooled readings](result.json)

## What was drawn

The two runs apply the same local permission to the same single seed knot. A fresh write on pair ax has one paying key. An old closing axb has two: ax can pay with old third b, and xb can pay with old third a. The pair ab had never met. The complete new draw has F+2C equally weighted keys for F fresh and C distinct old writes. Every finite physical sequence remains admissible under both weightings. The seed for each new stream is the same SHA-256-derived integer as its archived partner. Their different menu sizes produce different subsequent choices. The pairs shared only their first three to eight written knots before their first difference. Each new tape records which actual payer wrote each closing. [Sampling rule](doubled.py) · [Complete new tapes](samples/index.json)

On ABC, ABD, BCE, ACF, six fresh writes and three old closings are legal. Each old closing would close at four. The chance that the next write closes rises from 1/3 to 1/2. The corresponding mean change of the predecessor’s count N+U/4 changes from +1/6 to −1/4, where N counts singly held pairs and U counts names appearing in just one knot. This is a direct example of how the weighting changes the behavior without choosing a target degree. A literal payer-first reader checked all 5,631 slots across all 580 physical birth sequences with one through five written knots, including renamings. A separate decoder replayed all 1,048,560 nonseed payments in the new tapes. [Exact counterexample and complete small menus](result.json) · [Paid receipts and cohort records](receipts/degrees_and_menus.json.gz)

## The spread among closed names

The following entries give means of the 16 tape-level readings at 65,536 written knots including the seed. The primary difference, doubled minus original, ranged from −0.01274 to +0.03779 across paired tapes.

| Reading among closed names | One slot per written knot | One slot per paying key | Tapes higher / equal / lower with two closing payers |
| --- | ---: | ---: | ---: |
| Mean absolute deviation from six | 1.76651 | 1.78119 | 14 / 0 / 2 |
| Exactly six | 25.925% | 26.696% | 16 / 0 / 0 |
| Mean count | 5.57696 | 5.69409 | 16 / 0 / 0 |
| Mean count minus six | −0.42304 | −0.30591 | 16 / 0 / 0 |
| Root mean square deviation from six | 2.34830 | 2.39568 | 15 / 0 / 1 |
| Standard deviation about the tape mean | 2.30979 | 2.37605 | 15 / 0 / 1 |
| At least 10 | 8.225% | 9.085% | 16 / 0 / 0 |
| At least 12 | 3.467% | 3.874% | 16 / 0 / 0 |
| At least 16 | 0.625% | 0.680% | 13 / 0 / 3 |
| Tape maximum, averaged | 26.75 | 27.25 | 7 / 4 / 5 |

Pooling distinctions instead gives **221,676 closed out of 826,932 names** under one slot per written knot, and **364,127 out of 684,481** under one slot per paying key. The fraction already closed rose from 26.8% to 53.2%. The remaining 605,256 and 320,354 names, respectively, were still on their current selvages. The modal count was four in both populations, falling from 54.74% to 52.18%; the observed maxima were 34 and 32. Every even count from four to each maximum occurred. The set of physically possible finite degrees is the same under the two weightings. Since only four lies below six, the identity E|d−6| = E(d−6) + 4 Pr(d=4) also explains the apparently conflicting comparisons: the fall in the fraction at four only partly offset the increase in the mean. [Complete histograms, per-tape ranges and counts](result.json)

| Written knots including the seed | Mean absolute deviation, original | Mean absolute deviation, doubled | Matched pairs with an increase |
| ---: | ---: | ---: | ---: |
| 256 | 1.6972 | 1.8137 | 13 / 16 |
| 1,024 | 1.7331 | 1.7997 | 10 / 16 |
| 4,096 | 1.7537 | 1.7877 | 12 / 16 |
| 16,384 | 1.7464 | 1.7829 | 16 / 16 |
| 65,536 | 1.7665 | 1.7812 | 14 / 16 |

## What changes with the age of a distinction

Birth cohorts group nonseed names by the number of written knots when each name appeared. The percentages below pool names within each weighting. The deviations give one equal vote to each of the 16 tape-level means and include only the cohort members already closed at the final measurement.

| Birth cohort | Already closed, original | Already closed, doubled | Mean absolute deviation, original → doubled | Paired tapes higher / lower |
| --- | ---: | ---: | ---: | ---: |
| First sixteenth of writes | 85.3% | 99.6% | 2.4476 → 2.3082 | 0 / 16 |
| First quarter | 66.0% | 95.4% | 1.8741 → 2.0569 | 16 / 0 |
| Second quarter | 30.5% | 73.5% | 1.5206 → 1.5328 | 14 / 2 |
| Third quarter | 9.8% | 38.1% | 1.7833 → 1.5596 | 0 / 16 |
| Fourth quarter | 0.9% | 5.9% | 1.9639 → 1.8478 | 0 / 16 |

The first sixteenth is a subset of the first quarter. Among names introduced within the first 256 written knots, 3,136 of 3,253 had closed under the original weighting and 2,696 of 2,697 under the doubled weighting. Their mean tape deviations were 3.2794 and 2.3557. All 48 original seed names were closed under both weightings. These measurements show how a fixed finite horizon changes the mixture of ages and closures. The mixed comparisons do not determine a limiting degree distribution. [Cohorts and original histories](receipts/degrees_and_menus.json.gz) · [Independent closing-event reconstruction of 1,280 histograms](verification.json)

## Step balls and survival

The sixteen histories at the first four sizes and histories 00–03 at the final size use the archived panel of three seed names, twelve grown names, eight interior names and eight on the current selvage. At the final size, the maximum co-knotted step count to the nearest selvage on the four original tapes was 4, 3, 4, 3. On their doubled partners it was 10, 7, 7, 8. At a seed name, the median across tapes of the tape median radius-eight ball fell from 19,756 names to 1,858.5. At the sampled grown names it fell from 726.5 to 445.5. Comparisons of random roots use the same selection procedure separately on each resulting roster. [Matched step-ball records](steps.json)

Counting each enrolled root within each stratum, the number of eligible fits wholly short of the selvage with ball size at most one quarter of the roster was zero at every size under the original weighting. Under the doubled weighting, eligible counts at 256 through 65,536 written knots were 0/496, 0/496, 1/496, 9/496 and 7/124. At the final size six seed readings favored exponential growth over the registered finite range and one interior reading favored quadratic growth. None of the 48 sampled grown readings supplied a complete fit window. These finite fits leave the asymptotic question to the separate proof, which establishes almost-sure exponential lower growth for every center under the doubled law. [Boundary and saturation checks](steps.json) · [Proof for the doubled law](../ROUGH-JOINS-AND-CLOSINGS-20261206-001P/double_closing.md)

Every finite stage retains a fresh opportunity, so both laws can continue on every schedule. For a fixed open name, at most eight paying keys touch it and the total menu is at most 3(n+2) at n written knots. A protected sequence of at most four local races closes the name with conditional probability at least 1/12,288 per trial. Hence every name closes at finite age almost surely. A finite set of closed names eventually lies off the same surviving selvage, leaving only one component with infinitely many names upon deletion. [Changed weighting and one-end proof](retirement.md)

Run `python3 -B panel.py`, `python3 -B step_compare.py` and `python3 -B verify.py` from this directory. The draws, full paying-key checks and degree measurements took 46.1 seconds, peaking at 215 MiB. All sixteen tapes reached all five sample sizes. [Panel](panel.py) · [Step comparisons](step_compare.py) · [Independent cohort verification](verify.py)
