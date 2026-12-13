# Opposite permissions after actual uses

The main replay starts from the eight-name seed, doubles `(1,2)`, then crosses `(3,9)`, `(4,10)` and `(5,11)`. The initial choices are `X=(6,15)` and `Y=(7,21)`. Each is offered. Either actual choice leaves the rival’s inputs live and its birth refused. Every physical trial conjoins the eight-name knot and forgets the paid inputs. The independent two-orientation check gives the same entire projected relation at each trial. [Frozen test](question.md) · [Checker](check.py) · [Named receipts](control.json)

In each round, the common births are $F=(H_2,J_2)$, $T=(H_3,J_3)$, $W=(H_5,H_6)$ and $V=(J_5,J_6)$. The two new proposals are $(W_1,F_1)$ and $(V_1,T_1)$, numbered $X$ and $Y$ respectively. Only the second is offered after an actual $X$, and only the first after an actual $Y$. We take the offered one and use $F,T$ as the next $H,J$. This gives four actual further uses `YXYX` after initial $X$ and `XYXY` after initial $Y$, followed by another opposite pair of answers. The common births use the same names in both histories. The next proposals use just outputs of those same four common births. [Actual histories](control.json)

Withholding the immediately previous winner and making those exact common writes restores both succeeding proposals, including taking both in either order. Repeating the common births before paying the previous winner gives the identical full named table as paying it first. After taking both successors under withholding, the old winner is refused while its own inputs are still available. These comparisons were made at all five tested menus on both histories. [Matched withholding controls](control.json)

## Every short subset of requests

At the original fork we check all four choices of subset and accept only the empty set and the two singletons. At every later cut we check all four proposed subsets, taking both possible orders whenever that order’s first proposal is legal. Previously accepted prefixes are extended with the same common births. The physical rule agrees with the criterion that a new subset be disjoint from the immediately preceding one. Thus an empty previous subset permits both together, a previous singleton permits only the other singleton or the empty subset, and a previous double permits only the empty subset. Each legal double has the same full named endpoint in either order. [Subset receipts](control.json)

| Further rounds | Prefixes tested at the last cut | Legal profiles | All profiles including initial fork |
| --- | ---: | ---: | ---: |
| 1 | 3 | 8 | 16 |
| 2 | 8 | 21 | 64 |
| 3 | 21 | 55 | 256 |
| 4 | 55 | 144 | 1,024 |

## Three common births and the asymmetric start

For the shorter comparison, the three crossings from the seed double are `(3,9)`, `(4,15)` and `(5,21)`. Choose `(6,10)` or `(7,16)` at the initial fork. In both histories cross `(11,17)`, double `(12,13)` and double `(18,19)`. The two proposals `(1066,1060)` and `(1072,1061)` reverse their permissions under the two actual choices. Withholding the choice permits both in either order. One relabeling exchanges the entire outcomes and the two designated proposals. The reversed answers use the fixed correspondence instead. [Short comparison](control.json)

Three common births are minimal for this opposite pair of answers. With just one common birth every pair of its fresh names is offered. With two common births all surviving new names come from those two knots. Within either supplying knot the remaining names are interchangeable, so an internal pair is offered. All pairs between the two knots have the same verdict in a given history. Two proposals therefore cannot acquire opposite verdicts between histories with only two common births. [Exchange threshold](../../READ-THE-NEXT-SIX-20261212-001/exchange/threshold.md) · [Frozen minimality question](question.md)

For the asymmetric control, start from the released even six `39–44`, prepare the fork with `(39,40)` and `(41,45)`, and take `(42,46)` or `(43,51)`. The complete acting missing lists just after choice have 53,808 and 55,800 words. Both have the same independent spare multiplier, so these full relations differ under every renaming. The six common writes give opposite first menus. Taking the sole offered proposal and making four more common births gives the reversed second menus. Withholding worked at both cuts. [Asymmetric construction](asymmetric.md) · [Counts and actual trials](control.json)

## Reproduction

Run from the repository root with the predecessor checker’s dependencies installed in `.venv`.

```sh
set -eo pipefail
part=research/WHICH-CHOICE-20261212-001/opposed
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/control.json"
```

The one-round pilot took 0.35 s at 45,500 KiB peak RSS under the 512 MiB address-space cap. The full run took 9.90 s at 78,972 KiB under the same cap. The observed forced choice concerns the two supplied proposals in each menu on these prescribed histories.
