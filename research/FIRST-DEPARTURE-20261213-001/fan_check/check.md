# One internal loss and five separate later losses

The replay starts from the eight-name seed and makes the separate
mixed-even six `39–44`. It then builds the outside cell and the binary
family, with `D` before `C` at each division. The outside high is `e`.
The tree root stays unpaid and the last terminal is reserved. Every
terminal makes its first double before `e`. The reserved terminal also
crosses once to form the tracked five and six. [Construction](../challenge/proof.md)

At height three the outside high `e=(1024,1021)` is the 88th birth after
the seed. It loses `(1014,2373)`, a meeting between the prepared collateral
and the tracked collection. Each input of `e` could meet the tracked
collection before the birth. After `e` the principal menu has 114 names.
It includes the reserve, all seven regular tens, and the unpaid root's
singleton. The checker reads this menu from the entire physical relation.

| Terminals used by `f` | Physical `f` | Watched meeting lost at `f` | New regular tens | Later losses restored by omitting `f` | Later losses also restored by omitting `e` |
| --- | --- | --- | --- | --- | --- |
| 1 and 2, same half | `(1308,1314)` | `(2055,2073)` | 3, 4, 5, 6, 7 | 3, 4, 5, 6, 7 | 5, 6, 7 |
| 1 and 5, across halves | `(1308,2008)` | `(1355,1105)` | 2, 3, 4, 6, 7 | 2, 3, 4, 6, 7 | none |

In both rows the watched meeting at `f` is offered just before the
birth in both histories. Omitting only `e` while paying the same named
`f` restores it. In the actual history, `f` separates each listed ten.
Each has 432 missing words and all 45 internal pairs offered. The
checker compares the whole relation with the product of each ten and
its exterior. The tracked fourteen becomes separate with 5,580 missing
words. The touched terminals and `f`'s output occupy one 24-name part.
The root's prepared `S` separates as another ten. The exact menus show
no newly released standalone six. Each of the seven paid highs has a
private family made of a 28-name part and its opposite `P5,P6` pair.

For each `f` the replay pays the two local rows at every untouched
regular terminal on one continuing tape. Each second terminal double
retains the complete 91-pair menu of the fourteen. The subsequent `g`
loses all ten watched pairs. Withholding only `f` restores all ten
after every `g`, with all other terminal rows retained. Only the
opposite-half targets in the same-half case also restore under
withholding `e`. The other `e`-only comparisons remain defined and
still refuse the watch. Every watched meeting is available immediately
before `g` in its actual and omitted histories. A literal representative
and transposition of the unspent names within their respective physical
knots certify the ten pairs.

The fresh six from `f` can meet its touched terminal and is refused
with a departed ten. It is absent on the `f`-omitted tape. Paying a pair
of `e`'s fresh names before a selected `g` is legal in the actual tape
and in the tape omitting `f`. It keeps the `f`-only restoration and
blocks the `e`-only tape at that exact pair. The fresh-name controls
inside the terminal agree with the difference between its even and
odd entrances. [Named rows and verdicts](results.json)

## Reproduce

Run from the repository root. The height-two pilot checks both types
of `f` and took 5.19 seconds at 105,024 KiB peak resident memory. The
height-three replay took 20.62 seconds at 139,404 KiB under the same
512 MiB cap. Conjoining the actual eight-name knot and forgetting
the inputs agrees with the separate backward-completion calculation
at every reported trial. An initial attempt to project the entire
unordered four-terminal roster in name order reached the memory cap.
The reported runs use these exact stage-by-stage projections. The
evidence is finite and concerns the prescribed named histories.
[Checker](check.py) · [Further physical continuations](hits.md)

```sh
set -o pipefail
part=research/FIRST-DEPARTURE-20261213-001/fan_check
timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --pilot >/dev/null
timeout 150s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```
