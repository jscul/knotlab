# Does the law ever make a second kind of relation? Results

Under the [frozen design](instrument.md). Proof: [how a part can read a closed set](proof/interface.md). Code:
[`code/second.py`](code/second.py). Raw: [results/](results/).

## The theorem

Every closed set of every history is read by the rest of its part through one bit, the parity of its unpaid names,
whatever the order of births and whether its root paid two names of one six or crossed two sixes. The proof is linear
algebra on the knots: both sides of the two names that join a closed set to the rest are connected systems, so each
side fixes the parity class of those two names, and a missing word leaves no room for a constant exception on either
side. So there is no second kind of closed set under this law, under any weighting. The frozen design expected only a
partial result (the case of a root inside one six); the general case was proved after the runs started. It is a case
of a theorem already in the program's record, [One parity bit per holder and incident block](../ODD-EXCEPTIONS-20261211-001/messages/proof.md),
cited only at the close.

## The search (consistent with the theorem)

| Weighting | Histories or samples | Surveyed closed sets | Read through two classes | Through three or more | Brute-force checks agreeing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Uniform name then partner | 5 of 2,000 births | 1,197 | 1,197 | 0 | 1,109 of 1,109 |
| Same-six one half of the time | 5 of 2,000 births | 9,626 | 9,626 | 0 | 4,198 of 4,198 |
| Cross root, inside chance 0.5 | 300 samples of 40 births | 7,830 | 7,830 | 0 | (none needed) |
| Cross root, inside chance 0.8 | 300 samples of 40 births | 6,374 | 6,374 | 0 | (none needed) |

No surveyed closed set was read through one class or through three or more. Four histories stopped early at the
implementation's size limit (plain seed 503 at birth 580; same-six seeds 511, 512, 513 at 1,222, 1,855, 1,614), and 6 and
14 of the cross-root samples; their surveys up to the stop are included.

## The predictions

| Prediction | Outcome |
| --- | --- |
| P1 every surveyed closed set read through exactly two classes | Held (25,027 of 25,027; 24,621 of them meet the frozen rule of at least one birth inside, the other 406 are early cross-root observations) |
| P2 brute-force counts agree with block counts | Held where run (5,307 of 5,307); the cross-root runs did not expand, against the frozen design; the referee expanded all 12,221 small observations, 6,914 of them cross-root, and all agreed |

## Referee (R1): confirmed with fixes

An independent referee ([report](referee-R1/report.md)) confirmed the theorem for **nonempty** fibers and every count
(25,027 replayed; 59,661 further observations in fresh histories, all with two classes). Its fixes are taken in above:
the theorem is about nonempty fibers; 406 targeted observations preceded the first birth inside; the cross-root runs had
skipped the frozen expansions, which it ran (6,914, all agreeing). It also showed what the theorem leaves: inside a
closure the law does read finer. Four surviving names of one six, read alone, have three nonempty fibers (900, 1,924
and 1,920 missing completions for a constant, a mixed even and an odd word): a knot's own letters are read through
parity and "all 0" or "all 1". Tracking a six's descendants after a crossed payment keeps the two-fiber bound; choosing
only some names within one issued six can break it.
