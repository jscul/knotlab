# The next loss can release a fresh marked fourteen

The fixed loss at birth 35 directly causes `g`, then `g` directly causes `f`, then `f` directly causes a fresh copy `35′`. Withholding `g` alone also restores the loss at `35′`. Withholding 35 alone restores the watched meeting at `g` and leaves the later two watched meetings refused.

## Named history

Use the nine payments through the filter in the [preparation from 35](../../review/extend.md#one-earlier-exterior-loss-supports-every-one-of-the-99-choices). The independent twenty at birth 44 consists of `S=(222,223,224)`, a five `238–242` and two sixes `243–248` and `249–254`. The diagram gives precisely four mixed groups at odd total, with 345,960 missing words. With just 35 omitted, a single fixed exterior admits 461,280 missing words at even total. That section allows `S` all eight words, with counts 57,660, 172,980, 172,980 and 57,660 by weight of `S`.

Pay `(243,244)` and `(245,246)` after the filter. They leave `A=(247,248)` and issue `U=273–278`, `V=279–284`. In the two-stock history, also pay `(249,250)` and `(251,252)` before `g`. Direct diagram equality checks the whole acting relation. Each doubled stock contributes

$$
M(U)M(V)\bigl(M(A)\lor p(U)=0\lor p(V)=0\bigr),
$$

with the same relation on `S`, the five and any undoubled stock, all at one fixed total. Here `M` requires a mixed word and `p` is binary parity.

Pay `g=(222,273)`, then `f=(238,247)`. The first leaves `S`'s opposite pair. The second separates `V` with exactly its mixed even words. Two doubles on `V` at `(279,280)` and `(281,282)` precede the cross `35′` of their first output slots. Its acting relation and paid pair agree with those before the original 35 under one exact fourteen-name renaming.

| Doubled stocks | Acting widths at `g`, `f`, `35′` | `g` birth and watch | `f` birth and watch | `35′` birth and watch |
| ---: | --- | --- | --- | --- |
| 1 | 28, 30, 14 | 47, `(223,274)` | 48, `(239,279)` | 51, `(283,298)` |
| 2 | 36, 38, 14 | 49, `(223,274)` | 50, `(239,279)` | 53, `(283,310)` |

## Literal omissions

A separate raw SAT replay checks every retained named payment from the eight-name seed in both actual histories and all six single-omission histories. In the actual histories each watched meeting is legal immediately before the corresponding payment and refused immediately after. The table gives the outcomes for the same named meetings on the omitted histories. Each entry describes the result after the target payment, with its watch legal before it.

| Earlier birth withheld | At `g` | At `f` | At `35′` |
| --- | --- | --- | --- |
| 35 | Legal | Refused | Refused |
| `g` | — | Legal | Legal |
| `f` | — | — | Legal |

Just before the two final doubles, one fixed exterior supports every mixed odd word of `V` when either `g` or `f` is left out. With just 35 omitted, no odd word of `V` is missing. Both `g` and `f` issue sixes that remain untouched in the actual histories.

The complete diagram comparison recovers all 48 or 64 losses at `g` on withholding 35. Withholding `g` recovers 96 of 132 losses at `f` in the one-stock history and 144 of 180 in the two-stock history. The other 36 pairs in each case involve a name issued by the withheld payment. Withholding 35 recovers zero losses at `f` or at `35′`. At `35′` either of the other two omissions restores all 20 losses.

## Draw weighting and reproduction

For each named draw after birth 35, the receipt charges `2/[s(t−1)]` under uniform eligible first name then uniform legal partner. The acting part has `t` names. For consecutive family services, `s` includes all names of the original family, including every idle separated part. For consecutive global services, `s` includes every name currently eligible from the seed. The probability of `f` in the two-stock history is `1/1369` on the next family service and `1/3774` on the next global service. The receipt gives exact products for both schedules under this weighting, conditional on the prescribed history through 35. [Named histories, all raw watch answers and full marked matches](results.json)

```bash
set -eo pipefail
part=research/PAYING-TWENTY-TWO-20261214-001/reaches/second
/usr/bin/time -f '%e s, %M KiB' prlimit --as=1073741824 -- \
  env PYTHONPATH=tools timeout 55s .venv/bin/python -B "$part/check.py" --pilot
/usr/bin/time -f '%e s, %M KiB' prlimit --as=1073741824 -- \
  env PYTHONPATH=tools timeout 80s .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```

The one-stock pilot took 3.43 seconds with 96,304 KiB peak RSS. The two-history run took 7.32 seconds with 177,208 KiB peak RSS. Reproduction matched the receipt byte for byte in 7.36 seconds. Coverage is the two prescribed preparations and the three single omissions in each. These finite schedules exhibit a compatible next loss and return. A conclusion about the mean under this weighting requires the other legal draws too.
