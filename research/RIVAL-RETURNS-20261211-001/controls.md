# Which input was doing the work?

**At 4 the meeting alone is enough to change the first use. At 8 and 16 a second choice matters.** Copy A uses 87, B puts 85 into the meeting alone, and C uses 85 in both places. These are [interventions](instrument.md). The first positive advance of the new product uses the actual arrival as its other input in A. The original law refuses the altered meeting in both B and C.

## Four letters

Observe the finishing name a, 125, one earlier input and the **first advance** of the product, in that order. The product remains hidden. The counts below are allowed words. Each constrained case lacks exactly 0110 and 1001. The result is the same with corresponding names in the other start.

| Earlier input observed | A | B | C |
| --- | ---: | ---: | ---: |
| 87 | 14 | 16 | 16 |
| 85 | 16 | 16 | 14 |

For a fixed a call its opposite true. To force the advance, the meeting must supply the product and the other input to the advance must also be available. In B this requires both 85 and 87. Supplying just one with 125 does not force the other, since 65 is missing. In particular no rule lets 87 force its own inputs backwards.

## Begin the reading at 4

Keep H at 4, the guide 125 and one of 87 or 85. Then keep the first two interior R names from each completed interval starting at 4 before the target T. End with H at T+1, the first interior R from T, and H at T+2. Forget a. In the next table a check means precisely one complementary pair is missing and every proper part is free. A dash means every word is allowed.

| T | Input | A | B | C |
| --- | --- | --- | --- | --- |
| 4 | 87 | ✓ | – | – |
| 4 | 85 | – | ✓ | ✓ |
| 8 and 16 | 87 | ✓ | – | – |
| 8 and 16 | 85 | – | – | ✓ |

The assignments that supplied both names in the long reading are now hidden. Copy B can use the substituted input on H straightaway. It needs the old input too when producing the next arrival. In C the new input suffices for both purposes.

## Exchange the other input

Change the first knot of the meeting from 125 with 87 to 123 with 87. Keep the original long list, including 125. **Every word is now allowed** at 4, 8 and 16. Change the observed name 125 to 123 as well and the binding returns. The control uses a previously observed guide. It does not rule out exchanging a guide whose entire succession is hidden.

## Reproduction

The [literal checker](controls.py) enumerates both signs, with the canonical test for each constrained relation and a check of every allowed word. The [saved results](controls.json) give the physical changes, lists and missing words for both versions. The T=4 record includes one extra ordinary advance, since its result is itself observed in the four-letter test. At 8 and 16 the writer has already made it. All old assignments extend through this extra pair of knots. The 0.16 s pilot at 4 suggested seconds to a minute given the longer lists. The six checks took 2.33 s and less than 25 MiB resident.

```sh
PYTHONPATH=tools prlimit --as=402653184 .venv/bin/python -B research/RIVAL-RETURNS-20261211-001/controls.py --pilot
PYTHONPATH=tools prlimit --as=402653184 .venv/bin/python -B research/RIVAL-RETURNS-20261211-001/controls.py
```
