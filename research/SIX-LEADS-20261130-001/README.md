# Four weightings that might make six typical: pilots

Epic `SIX-LEADS-20261130-001`, under G1 Space from a law. The owner asked, on the leads of the six-weight study's
hand-off: "Could you take on 1, 2, 4, and lastly 3. Stop work at 10:55 AM PST." A discovery root owned by the ruler
study's scope (commits through `commit_epic.py --id RULER-GROWN-20261128-001` when it closes).

**These are pilots, not frozen studies.** Each was computed outside every frozen population, on fresh seeds 200–215,
or exhaustively on small patches. Nothing here was predicted beforehand. Each lead ends with the design a frozen study
would test. The six-weight study (`SIX-WEIGHT-20261129-001`) has run but is not yet scored; it is handed to another
session, and nothing here reads its outputs.

## Where it comes from

- **The even-count study** (`EVEN-BOUND-20261129-001`, refereed). It proved that the law has no shortcut on a patch
  whose closed distinctions all hold even counts of six or more. So the shortcut check, with faithfulness, accepts every
  such patch and cannot single out six; whatever makes six typical must be a weighting.
- **The three-step check** (`KEPT-RULER-20261128-001`, refereed) kept 20% of its closed distinctions at six and 51% at
  four.
- **The four leads.** The six-weight hand-off proposed four other weightings:
  1. the law's own count of allowed states;
  2. a growth whose selvage stays short;
  3. the uniform weighting over the patches the law admits;
  4. whether odd counts above seven read short at all.

## Words

The words are the six-weight study's ("Words"), with these:

- **The state ratio of a move:** the number of the law's allowed states after a knot is added, over the number
  before. A growth weighted by the law's count of states multiplies these ratios.
- **Admissible:** read faithfully, with no shortcut at three or four steps.
- **A one-odd patch of depth r around k:** one distinction at a cycle of k, with every distinction fewer than r steps
  from it closed at six. It is built by the literature's construction of a cone, k sectors of the six-regular weave
  glued around one distinction (the literature's names, used here once).

## Lead 1: the law's count of states as the weighting

**Pilot.** We took every patch up to 11 knots, each once up to relabelling (the even-count study's enumerator), and
every one-knot move on it that keeps a patch. Each move's state ratio was counted exactly by truth table.
(`pilots/pilot13.py 12`; `pilots/pilot13_summary_n12.json`, `pilots/pilot13_n12.json.gz`; the run to 11 knots,
`pilot13_summary.json` and `pilot13_n11.json.gz`, agrees to three places.)

| Count of knots at the closing | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Closing moves | 34,832 | 28,415 | 18,561 | 10,275 | 4,772 | 1,764 | 489 | 94 |
| Mean state ratio | 0.752 | **0.862** | 0.819 | 0.836 | 0.831 | 0.835 | 0.838 | 0.843 |
| The ratio for a closing with nothing else around it, L_k / F_{k+2} | 0.800 | 0.875 | 0.846 | 0.857 | 0.853 | 0.855 | 0.854 | 0.854 |

Moves adding a new distinction (137,302) have mean ratio 1.594.

**Reading.**
- Weighted by the law's own count of states, a closing at four carries the most weight of any closing: 0.862 against
  0.836 at six. Even counts carry more than their odd neighbours (four over five, six over seven), but the excess falls
  as the count grows.
- Every closing carries less weight than a move opening a new distinction, by a factor of about 1.9. So this
  weighting favours the selvage over closing, and four over six.
- Six is not typical under it.

**An exact link (intuition, not evidence).**
- Close a distinction's path of k − 1 knots into a cycle of k, with nothing else around it. Its co-knotted
  distinctions' allowed states go from Fibonacci F_{k+2} to Lucas L_k, both counted with the distinction fixed.
- L_k = φ^k + (−1/φ)^k, and the negative eigenvalue gives even counts the excess.
- This is the parity of the literature's three-colouring, seen in a transfer matrix. The pilot's means sit a little
  below these values, since the rest of the patch adds constraints.

**Design to freeze.** Grow by the disc rule with each proposal weighted by its state ratio, counting states exactly,
on patches small enough to count. Predictions: four stays the most common closing count, and closings at four carry
the largest mean ratio. In the pilot nine's mean (489 moves) sat above eight's, so the parity is tested only for four
to seven.

## Lead 2: a growth whose selvage stays short

**Pilot.**
- The free-growth loop with one change: the third distinction is drawn among those sharing a knot with the chosen
  pair, with probability equal to the closing bias, and otherwise a new one. Closings then come often and the selvage
  stays short.
- Arms: faithfulness only, and the three-step check, at seeds 200–215, closing biases 0.9 and 0.6, to 80 knots;
  then both checks at closing bias 0.6. Each arm draws its own random stream, so the arms are separate samples, not
  paired growths.
- The code and outputs are `pilots/pilot2.py`, `pilots/pilot2.jsonl` and `pilots/pilot2_summary.json`.
- On every pattern, the six-minus-count terms off the selvage and the three-minus-count terms on it summed to six, as
  Gauss–Bonnet requires (a check).

| Arm, closing bias | Growths past four knots (stopped early) | Closed share of distinctions | Closed distinctions at four / six / mean count |
| --- | --- | --- | --- |
| Faithfulness only, 0.9 | 3 (0) | 0.88 | 44% / 10% / 5.69 |
| Faithfulness only, 0.6 | 10 (0) | 0.25 | 49% / 17% / 5.20 |
| Three-step check, 0.9 | 7 (3, at 11, 21 and 23 knots) | 0.51 | 67% / 13% / 4.74 |
| Three-step check, 0.6 | 7 (0) | 0.19 | 57% / 15% / 4.82 |
| Both checks, 0.6 | 7 (0) | 0.17 | 62% / 15% / 4.84 |

**Reading.**
- With 88% of the distinctions closed, the mean count is 5.69, near six. But four is still the most common count and
  six holds 10%, with counts up to 17 balancing the shortfall.
- The sum rule fixes the mean, not the most common count. Adding the three-step check lowers the mean (4.7 to 4.8) and
  raises four's share. Adding the four-step check changes little: it made 32 refusals in 4 of 7 growths, and four
  stays at 62%. At closing bias 0.9, three of seven such growths stop before 80 knots because every proposal is
  refused.

**Design to freeze.** The three arms grown in pairs from one random stream, on seeds outside these, scoring whether
four is the most common count and whether the checks lower the mean count.

## Lead 4: do odd counts above seven read short?

**Pilot.**
- One-odd patches of depth 2 (k = 5 to 11), depth 3 (k = 6, 7, 9, 11, 13) and depth 4 (k = 6, 7, 9, 11), all read
  faithfully.
- Every pair three or four steps apart was read for a shortcut by the kept-ruler study's reader, an exact test for
  bonds of four and five.
- Pairs five or six steps apart were read only for bonds of at most five. A bond of six would also make a shortcut at
  five steps, and it was not read.
- The code and outputs are `pilots/pilot4.py`, `pilots/pilot4_radius2.txt`, `pilots/pilot4b.py`,
  `pilots/pilot4b.jsonl` (depth 3) and `pilots/pilot4c.jsonl` (depth 4).

| k | Depth 2: shortcuts at three / four steps | Depth 3: bonds of at most five at three / four / five / six steps | Depth 4: the same |
| --- | --- | --- | --- |
| 5 | 5 of 30 / 0 of 10 | — | — |
| 6 | 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| 7 | 0 / 7 of 42 | 0 / 7 of 196 / 0 / 0 | 0 / 7 of 420 / 0 / 0 |
| 8 | 0 / 0 | — | — |
| 9 | 0 / 0 | 0 / 0 / 0 / 0 (288, 342, 306 and 189 pairs) | 0 / 0 / 0 / 0 (531, 630, 720 and 693 pairs) |
| 10 | 0 / 0 | — | — |
| 11 | 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 (693, 880, 1,100 and 1,122 pairs) |
| 13 | — | 0 / 0 / 0 / 0 | — |

**Reading.**
- Among odd counts, five reads short at three steps and seven at four steps. The first bonds read hold the odd
  distinction. Nine, eleven and thirteen show no bond of at most five at any count of steps read, with up to three
  rings closed at six (depth 4 for nine and eleven). The seven's shortcuts number 7 pairs at every depth.
- So the law's ruler, to bonds of five, sees odd counts only up to seven. A cycle of nine would need a bond of six or
  more to read short, which was not read.

**Two odd counts together.**
- Take a six-regular weave patch of depth 3 and flip one interior pair: two knots {a, b, c} and {a, b, d} become
  {a, c, d} and {b, c, d}. This turns four counts of six into 5, 5, 7 and 7, the literature's two 5–7 pairs.
- The result is read faithfully and reads short heavily: 10 of 161 pairs at three steps and 56 of 140 at four. At five
  steps, 2 of 94 pairs lie in a bond of at most five. At depth 4 the figures are 10 of 323, 67 of 339 and 2 of 305.
- The first bonds read hold one of the two fives. So two fives with every co-knotted distinction closed are enough,
  as in the kept-ruler study's refusals. (`pilots/pilot4d.py`, `pilots/pilot4d.json`.)

**Design to freeze.** Extend the reader to bonds of six and seven at five and six steps, on one-odd patches of depth 3
and 4 around 9 and 11, and on patches with one seven and no five.

## Lead 3: the uniform weighting over admissible patches

The reversible growth's question is whether the counts move toward six once short cycles kept early can be undone.
Its stationary weighting, with symmetric moves and the law's checks as the only refusals, is uniform over the
admissible patches of each size.

**Pilot.** For small sizes that weighting can be listed exactly. The same enumeration as lead 1 gives, for patches of
n knots, each once up to relabelling, the closed distinctions by count (`pilots/pilot13_summary_n12.json`).

| n | Patches | Faithful: closed at 4 / 5 / 6 / 7 | Admissible: closed at 4 / 5 / 6 / 7 | Admissible: share at 4 / 6 | Weighted by states: share at 4 / 6 |
| --- | --- | --- | --- | --- | --- |
| 9 | 782 | 130 / 51 / 16 / 5 | 90 / 23 / 15 / 5 | 67% / 11% | 65% / 12% |
| 10 | 2,805 | 501 / 194 / 71 / 19 | 320 / 65 / 60 / 17 | 68% / 13% | 66% / 14% |
| 11 | 9,971 | 1,772 / 721 / 263 / 84 | 1,048 / 214 / 203 / 65 | 67% / 13% | 65% / 14% |
| 12 | 37,161 | 6,830 / 2,824 / 1,103 / 353 | 3,754 / 709 / 791 / 225 | 67% / 14% | 65% / 15% |

**Reading.**
- Admissibility removes closed distinctions at five most (2,824 to 709 at n = 12, three in four), then at four
  (nearly half) and seven (about a third). It removes about a quarter at six and a tenth or less at eight and above.
  At n = 12 six passes five among admissible patches.
- Four still holds about two thirds of the closed distinctions under this uniform weighting. Six's share rises slowly
  with n, from 11% to 14%.
- At these sizes no patch has a shortcut at five or more steps that it lacks at three or four. A closed six needs six
  knots around it, so patches this small hold few, and the pilot does not settle larger sizes.

**Design to freeze.** A reversible chain on admissible patches of N knots, with symmetric add-and-remove moves and
Metropolis acceptance, for N of 30 to 80. Check it against the exact listing at N ≤ 12, and score whether four stays
the most common count and whether six's share keeps rising with N.

## What the four pilots say together

None of the four leads makes six typical:
- The law's count of states weights closings at four most (lead 1).
- Under a short selvage and under the uniform weighting over admissible patches, four is the most common count of a
  closed distinction, and six holds 10% to 17% (leads 2 and 3).
- The law's checks, to bonds of five, see odd counts only up to seven (lead 4).

The law's own refusals and counts favour even counts over odd, and remove closings at five most. They remove
closings at four too, nearly half among small patches. But four still leads, since the growth offers it first and the
law keeps it most often per closing. Six became typical only under the even-only rule, which refuses every closing
below six by hand.

## Not run

- Bonds of six and seven at five and six steps (lead 4).
- Paired arms in the local growth, and the four-step check at closing bias 0.9 (lead 2).
- The weighted growth itself (lead 1).
- The reversible chain at sizes beyond the listing (lead 3).
- Weighting patches by their number of labelled copies rather than once each.
- The listing to 13 knots: started, and stopped before its enumeration finished, at the owner's stop time.

## Scaffolds (pilots)

- The local proposal rule (lead 2), seeds 200–215.
- The one-odd patches and their depths (lead 4).
- The uniform weighting over patches up to relabelling, and the bound of 12 knots (leads 1 and 3).
- Admissibility as no shortcut at three or four steps.
