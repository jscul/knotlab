# Replacing a missing product or the next pulse

A pulse is the first V block at the specified count. In the intact construction the two subsequent pulses occur at twice and four times that count. In each comparison keep every other physical knot in place. Read one triple by the number of its allowed words. Six means all the mixed words, with both all-equal words forbidden. Eight means all words.

| Intervention | Required product | Next pulse | Pulse after that | Arriving input |
| --- | ---: | ---: | ---: | ---: |
| Intact | 6 | 6 | 6 | 6 |
| Remove one internal knot | 8 | 8 | 8 | 6 |
| Restore the next pulse alone | 8 | 6 | 8 | 6 |
| Restore the missing product alone | 6 | 6 | 6 | 6 |
| Add the already made input instead | 8 | 8 | 8 | 6 |

These are three separate checks with identical answers, using the actual knots of the second construction before any links were lengthened. The points are B at (1,5), A at (2,14) and B at (4,20). The intact finite restrictions hold 11,579, 30,299 and 166,763 knots. No conclusions about later pulses were included in the input. For each intervention, each triple and each of its eight words the question is whether any assignment of the whole restriction permits that word. There are 480 such checks. The last intervention repeats an existing implication with one physical knot, without adding the missing information.

The [registration](rescue_design.md), [independent physical replay](rescue_check.py) and [all words](rescue.json) are here. The smallest check took 0.16 seconds. The full check took 33 seconds under a 2.5 GiB limit. Run from the repository root with `.venv/bin/python -B research/ESSENTIAL-RETURNS-20261211-001/rescue_check.py`. The [symbolic argument](supply/proof.md) covers arbitrary depths. Even after any finite run of replacement pulses, there is no new return past the last supplied pulse. Restoring the product restores the original primary readings. It need not restore the missing constraint on private names.
