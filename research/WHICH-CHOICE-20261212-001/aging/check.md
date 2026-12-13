# Exact matched measurements after replacing every six

The two physical starts take $X$ and $Y$ at the ordinary released even six, run the registered 13-birth cleanup, and spend the opening spare opposite pair. Each start then has 20 intact sixes, including the four remaining opening groups. We keep one correspondence by producing pair and position through every generation. All marked letters belong to the latest generation. The extra control holds the original $V,W$ intact while performing four more full $X$ replacements, first on $T$ and then on each new $V$, before the first uniform generation. All 84 extra births per branch pass the exact offer test. [Registered comparison](question.md) · [Extra control](extra.md) · [Physical cleanup](../spending/check.md)

## Complete named comparisons

The checker uses exact integer propagation on the physical incidence trees. At the starting cut its path counts agree with the direct Boolean relation on every pair of supplying sixes and within every six. At generation one it also agrees with the full predecessor holder table. Permuting the three child groups of any one uniform replacement, and permuting names within a final six, preserves the physical reading. Thus we count one representative for each final within-six pair, each possible level of the most recent common ancestor within a root, and each pair of distinct roots. We check the multiplicities against the complete number of unordered pairs. The same correspondences and representatives apply to both histories. [Incidence method](../../TWO-COUNTS-20261212-001/tree/check.md#complete-history-cover) · [Exact checker](check.py)

| Schedule | Uniform generations | Available names | Named pairs covered | Largest $d$ gap | Largest $u$ gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 1 | 360 | 64,620 | 0.186479 | 0.00188646 |
| Original | 2 | 1,080 | 582,660 | 0.134678 | 0.000483001 |
| Original | 3 | 3,240 | 5,247,180 | 0.0925953 | 0.000132278 |
| Four extra $X$ replacements | 1 | 1,368 | 935,028 | 0.104853 | 0.000916416 |

The gaps are displayed as decimals. The stored fractions satisfy the proved bound at every tested size. Enumerating the initial mixed words and the three-child parity rows also reproduces the even, odd and single-flip counts through three generations. The exact one-child marginal change is strictly less than $1/3$ in each case. The single-flip fraction’s multiplier is at most $47/48$. [Proof and bound](proof.md#counts-through-one-replacement) · [Exact counts](control.json)

## Distinct permissions and finite rounding

All four measured comparisons give the same answers. The specified cross between descendants of $V$ and $W$ has $d=1/2$ after $X$ and $d<1/2$ after $Y$. The two proposals through the middle descendant of $W$ each have $d<1/2$ on both sides. After actually applying either first proposal to the incidence tree, the other has $d=1/2$ after $X$ and $d<1/2$ after $Y$. This verifies both orders with one matching of all four final names. [Named proposals and exact exchange losses](control.json)

Nearest rounding to multiples of $1/2$, with midpoint ties to the even index, makes the entire two-table comparison equal at original generation three and at generation one after the extra replacements. The exact permissions still differ there. Nearest rounding to multiples of $1/4$ leaves 26,244 differing $d$ entries in the first case and 2,916 in the second. At the earlier original generations even the $1/2$ grid still separates the tables. The receipts also give counts for finer grids and keep these finite tests separate from the arbitrary-age bound. [Rounded difference counts](control.json)

## Leading signs in the extra control

Before uniform replacement, weight each admitted parity vector by $z$ per odd root. A separate pass on the physical incidence tree computes the highest degree and its exact coefficient on both sectors of every root. Dividing the odd leading weight by the combined leading weight gives its limiting odd share as $z$ increases. The continuation after three extra replacements has limits $20/37$ and $20/77$, the sole matched pair on opposite sides of $1/2$. After four, its limits are $20/41$ and $20/81$. Of the 76 matched sixes then present, 33 are below $1/2$ in both starts and 43 are above in both. [Frozen prediction](extra.md) · [All leading degrees and coefficients](control.json)

## Reproduction

Run from the repository root with the predecessor checker’s dependencies installed in `.venv`.

```sh
set -eo pipefail
part=research/WHICH-CHOICE-20261212-001/aging
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 120s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --extra | cmp - "$part/control.json"
```

The generation-one pilot took 0.79 s and peaked at 69,792 KiB RSS. The full run took 1.23 s and peaked at 70,616 KiB RSS under the 512 MiB address-space cap. The base checks stop at generation three, and the extra comparison stops after its first uniform generation.
