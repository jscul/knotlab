# Recovering both common exterior counts

The reconstruction matched both normalized common counts on all 464,506 named pairs of the 5,399 reduced descriptions through fourteen names. The isolated tie covers both possibilities on abstract descriptions and on physical histories. [Frozen check](question.md) · [Reconstruction](../transfer/proof.md)

## Literal comparison

The predictor receives only the names and their two measurements $(d,u)$ on every pair. It computes $r=1-2u$, reads the menu components from $d$, groups the representatives in the proof, and tests their correlations to the marked names. For an isolated $r=-1/3$ pair it uses the sizes of the parts obtained from the measured residual-pair rule. With the recovered count $m$, it returns

$$
A/Z=(u-d)/2,\qquad B/Z=(u-d+2^m r)/2.
$$

For $r=0$ both values are $(u-d)/2$. Here $A$ is the common $01,10$ count and $B$ is the common $00,11$ count. The oracle expands the [reduced descriptions](../reduced/shapes.py) into their [literal missing lists](../reduced/test.py). It counts the two orientations separately by flipping both marked letters and intersecting the original and flipped lists in the specified orientation. The predictor receives neither those lists nor their sizes, incidence information or overlap counts.

| Available names | Descriptions | Named pairs checked | Isolated tie with no counted knot | Isolated tie with one counted knot |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 1 | 1 | 0 | 0 |
| 4 | 2 | 12 | 0 | 0 |
| 6 | 7 | 105 | 6 | 0 |
| 8 | 29 | 812 | 12 | 1 |
| 10 | 129 | 5,805 | 80 | 2 |
| 12 | 730 | 48,180 | 434 | 15 |
| 14 | 4,501 | 409,591 | 2,996 | 82 |

All pairs were legal in this census of connected components. For each one the checker also verifies the predicted fresh unequal share and new-to-old missing-count ratio. Its reference counts the fresh words directly from the frozen eight-letter primitive, separately for the two equal and two unequal completions on the spent pair. The reduced descriptions include a superset of the physical components. [Checker](check.py) · [Receipts](results.json)

## The isolated tie and the physical checks

Both specified reduced controls have $d=0$, $u=2/3$ and no third correlate. The 3+3 partition gives $B/Z=0$ and the 2+4 partition gives $B/Z=1/6$. In both, $A/Z=1/3$. The fresh unequal shares are respectively $8/15$ and $12/23$, and the new-to-old count ratios are $10$ and $46/3$.

The physical checks start from the primitive and write the listed births before testing the mark. They then try the marked birth and count the actual missing words and the unequal share of a fresh pair.

| Physical preparation | Marked pair | Residual part sizes in the isolated test | $B/Z$ | New-to-old missing count | Fresh $u$ |
| --- | --- | --- | ---: | ---: | ---: |
| 5 births, passive path | `(19,20)` | 10, 16 | $1/6$ | $46/3$ | $12/23$ |
| 8 births, counted knot | `(7,8)` | 19, 19 | $0$ | $10$ | $8/15$ |
| 18 births, first mark | `(41,42)` | Third correlate | $0$ | $10$ | $8/15$ |
| 18 births, second mark | `(97,98)` | 8, 16 | $1/6$ | $46/3$ | $12/23$ |

All four have the same marked $d,u$ and the same $A/Z=1/3$. The full named measurements recover the distinction in $B/Z$. The finite checks concern the two common counts, the change in total count and the fresh unequal share. [Physical preparations](../transfer/proof.md#both-isolated-pair-alternatives-occur) · [Earlier marked control](../tree/two.json)

## Reproduction

Run from the repository root. The pilot through eight names including the physical controls took 0.37 s at 49,396 KiB peak RSS. The full run took 8.76 s at 49,016 KiB. Both used a 512 MiB address-space cap.

```bash
checker=research/TWO-COUNTS-20261212-001/orientation/check.py
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" --through 8 --control > /dev/null
/usr/bin/time -f '%e s %M KiB' timeout 150s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" --through 14 --control > "${checker%/*}/results.json"
```
