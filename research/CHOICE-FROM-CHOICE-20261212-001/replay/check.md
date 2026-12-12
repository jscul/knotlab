# Either first decision makes the next two offers incompatible

Both choices of X pass the registered test in the preparation made with two earlier crosses. After X, either Y or Z can be written and the other is then refused. With X postponed, any two of X, Y and Z can be written in either order. The third is refused, including X when it is last. In the preparation made with two earlier doubles, all the tested orders can be written in full. [Frozen instrument](../instrument.md)

## Matched names and orders

The original six Q is `39–44`. Each branch follows the wholly available S on the side opposite X. Y always spends `(165,171)` and Z always spends `(189,195)` in the new preparation on that S.

| First choice | Inputs to X | S followed after X | Inputs to the old alternative | Old alternative name spent by the next preparation |
| --- | --- | --- | --- | --- |
| On B | `(81,87)` | `105–110` | `(105,111)` | `105` |
| On D | `(105,111)` | `81–86` | `(81,87)` | `81` |

The checker tests each first offer separately. The old alternative is refused after X in the earlier-cross preparation and remains available after X in the earlier-double preparation. Postponing X keeps both of its names unspent. The next preparation uses the first name of the opposite S, so the old alternative becomes unavailable in both preparations. Its other input is still available.

| Preparation | X already written, both orders YZ and ZY | X deferred, all six orders |
| --- | --- | --- |
| Earlier crosses | First written, second refused | First two written, third refused |
| Earlier doubles | Both written | All three written |

The replay reserves `123–128` for X, `129–206` for the thirteen further preparations, and `207–218` for Y and Z. In all four branches, moving X from before those thirteen births to just after them gives the same 34 unordered physical knots and the identical full relation on 140 available names. Equality also holds at the matched successful prefixes using X and later offers. In the immediate orders, the untouched opposite S has only even missing words after X and again after either second decision in the earlier-cross preparation. In the earlier-double preparation it has missing words of both parities at those cuts.

## Fixed exterior and independent flips

At the deferred cut, the checker reads the six named inputs in X, Y, Z order from the full missing-word relation. Every other available name has one fixed value in each saved exterior. An individual trial requires two missing words differing by flipping its two inputs. Taking two trials at one setting requires all four combinations of the two independent flips. The three-trial condition requires all eight combinations at one setting. This replay selects its own exteriors from the projected relation. Its literal words differ from the words at the separately fixed exterior. [Independent fixed-exterior calculation](../exterior/check.md)

In each earlier-cross branch the saved exterior has 13 missing words on the six inputs. It supports all three two-trial choices. For XY, XZ and YZ, examples of words supporting all four combinations are `010111`, `011101` and `110101`, respectively. At this same setting no single missing word has all three one-flip neighbors, and the eight combinations never occur together. The deliberately wrong rule that treats three separate offers at this setting as a joint offer predicts three writes. The full physical replay refuses the third. In each earlier-double branch the saved exterior has 14 missing words, with all eight combinations present and exactly eight words that have all three one-flip neighbors.

## Physical checks and limits

The checker adjoins the eight-place knot and forgets the two inputs for each of 230 physical trials. The 18 refusals all occur in the earlier-cross preparation. It records four checks of the unavailable old alternative separately. On every physical trial, the missing words lie in one parity class and the all-zero word is allowed, giving K2 and K3. K1 distinguishes the written births from the refusals. For each branch the checker also rebuilds the projection from the raw knots at four selected cuts. The first and second thirteen-birth preparations, the choice of opposite S and the two named trial pairs are supplied. The replay ends at the second choice. [Executable replay](check.py) · [Exact receipts](results.json)

Run from the repository root. The pilot used the earlier-cross preparation and X on B. It took 2.29 s at 188,880 KiB peak RSS. The full run took 10.29 s at 320,672 KiB peak RSS. Both used a 512 MiB address-space cap.

```bash
checker=research/CHOICE-FROM-CHOICE-20261212-001/replay/check.py
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" --pilot > /dev/null
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" > "${checker%/*}/results.json"
```
