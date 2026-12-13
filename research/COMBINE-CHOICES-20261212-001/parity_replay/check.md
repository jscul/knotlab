# Physical replay of the running parity

We replay the 33-birth marked round from both actual opening decisions. We then replay both next inputs on each first-round history, covering all eight two-round histories. At each birth the checker conjoins the eight-name knot and forgets the paid inputs. An independent calculation intersects the two required backward orientations of the paid pair and checks equality of the whole resulting relation. Every actual payment passes K1–K3. The common inputs, their fresh names and the candidate pairs are identical across the matched histories of each round. [Recipe](../parity/recipe.md) · [Checker](check.py) · [Recorded trials](control.json)

## Copying, combining, and paying

The first destination receives $a,b$ and the second receives $1-a,1-b$. Both receipts from each source are actual legal births, including the first use of that source. Reversing the four receipts gives the identical full named relation. All four single-round cases also pass that test without the extra marker double, and their final answers agree with the marked cases. Moving the new input choice before the source preparations and marker likewise preserves the full relation. [Copy receipts and reordered controls](control.json)

The first two preparations compute $a\land b$ and $(1-a)\land(1-b)$. The selected deliveries use their complements at the last preparation. Only the proposed payment for $a\mathbin{\oplus}b$ is offered there, and it is actually paid. The second round uses that result as $a$ with a new $b$. Flipping any one input reverses the sole offer across all four comparisons for one round and all twelve comparisons for two rounds. [Exact permission tables](control.json)

| Opening value | First $b$ | Paid result after one round | Paid result at second $b=0$ / $1$ | Tens at second $b=0$ / $1$ |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 / 1 | 0 / 1 |
| 0 | 1 | 1 | 1 / 0 | 1 / 2 |
| 1 | 0 | 1 | 1 / 0 | 0 / 1 |
| 1 | 1 | 0 | 0 / 1 | 1 / 2 |

## Withheld payments

When the new $b$ receipt is withheld, the two successive copies can use contradictory source values, with the other source’s deliveries fixed. We physically take both contradictory choices in both orders. This also works when the previous round’s final payment is withheld and the new input and its two deliveries are fixed. With the relevant upstream payment present, the mixed-source pair fails. [Contradictory-copy controls](control.json)

We withhold each delivery to the last preparation separately and then both, keeping all four last-preparation births fixed. If the one retained delivery targets $H_3$, both final proposals become jointly legal in either order. If it targets $J_3$, only the zero proposal is offered. Withholding both restores joint permission in both orders. Thus one omission can be masked when the actual two deliveries have opposite values, as on an equal-input history. [Delivery omission receipts](control.json)

## Counting tens

After every new input payment and after paying each round’s result, the complete meeting parts have exactly one qualifying ten for each $b=1$ so far. Each such part is independent. Its entire missing list is the product of mixed four- and six-letter conditions restricted to odd total parity, giving 432 words. We check that relation and the product with the exterior directly. The parity of the ten count reads the running value from the zero opening. From the one opening, the same count uses the initial value as an XOR offset. [Observed part sizes and marker names](control.json)

## Reproduction

Run from the repository root with the predecessor checker’s dependencies installed in `.venv`.

```sh
set -eo pipefail
part=research/COMBINE-CHOICES-20261212-001/parity_replay
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=1073741824 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 180s prlimit --as=1073741824 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --depth 2 | cmp - "$part/control.json"
```

The single-round pilot took 0.63 s at 55,196 KiB peak RSS. The four first-round cases with controls took 12.34 s. The full check took 42.80 s at 96,772 KiB under the one GiB address-space cap. These are finite checks of the supplied two-round histories.
