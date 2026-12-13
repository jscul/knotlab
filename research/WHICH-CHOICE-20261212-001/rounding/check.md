# Precision on the short comparisons

Use the [exact tree counts](../../TWO-COUNTS-20261212-001/tree/trees.py) on the two histories, counting every named pair. Keep all common names fixed, including each new output by birth and position. There are two bijections on the remaining two private names. For each, the [results](cases.json) list the largest differences, the number of unequal entries and the count at each positive or zero number of fractional bits up to four. Round to the nearest multiple of $2^{-b}$, ties upwards. The unit is one distinct missing word.

| Control | Names per history | Joint, left / right | Different entries at one fractional bit, by matching |
| --- | ---: | --- | ---: |
| Eight births from the seed | 40 | Yes / no | 336 or 300 |
| Two preparations on the released six | 56 | Yes / no | 0 or 58 |
| Asymmetric preparation | 60 | No / yes | 304 or 264 |
| Three doubles, prior choice versus an independent birth | 56 | No / yes | 193 either way |
| Interrupted second birth, same comparison | 56 | No / yes | 193 either way |

In the second row matching 43 with 42 and 51 with 46, all 1,540 named pairs agree on **both** half-rounded entries. There are 317 unequal exact exchange losses and 66 unequal exact disagreement fractions. At two fractional bits, 209 entries differ. The half-grid collision survives rounding ties to even. At zero fractional bits the tie convention already matters. Differences at finer resolutions need not increase monotonically because grid boundaries move.

The last two rows spend the same number of inputs on the two sides. In place of the earlier decision on the right they spend an independent pair. Those two options commute. They compare exact table precision across a matched-size control and do not count as competing decisions. For the distinct withholding test keeping all inputs, see the [renewal results](../renewal/check.md). All five controls check both orders of the two final proposals. None of the exact tables clashes with [all-history recovery](../../OLD-MEETS-NEW-20261212-001/general/proof.md). [Independent physical replay](../review/precision.md)

Run from this directory with `timeout 15s prlimit --as=268435456 -- python3 -B cases.py | cmp - cases.json`, using the same command with the option `--pilot` after the filename for the seed only and omitting the comparison. The pilot took 0.03 s. All cases took 0.10 s at 15,084 KiB peak.
