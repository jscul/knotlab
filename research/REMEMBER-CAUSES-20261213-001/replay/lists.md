# Two prepared lists and the losses through one departing ten

Five births from the eight-name seed make the separate mixed-even
`Q=33–38`. Two doubles on `Q` and two more inside the first double's
output give the two-four entrance. The cross `G2=(53,45)` uses the
second four. The next four crosses give the two sources `81–86` and
`87–92`. A paid high on each source gives two terminal sixes, and one
double on each terminal prepares its ten before `h`.
[List preparation](../union/stock.md) · [Continuation](../union/paths.md)

| Birth | Slot | Inputs | Two watched meetings |
| --- | ---: | --- | --- |
| `G2` | 10 | `(53,45)` | `(37,59)`, `(38,60)` |
| `h` | 37 | `(42,59)` | `(43,77)`, `(44,78)` |
| Default cross across list 1 | 38 | `(107,153)` | `(108,214)`, `(154,168)` |
| `f` across the triple and list 2 | 39 | `(60,173)` | `(61,77)`, `(62,78)` |
| `g` in the released ten | 41 | `(219,243)` | `(169,220)`, `(170,221)` |

Both meetings are offered just before each listed birth and refused
after it in the actual history. The following table gives their
common verdict after the named slot with one earlier row omitted.
Every comparison has a positive immediate precondition.

| Omitted row | `h` | Default cross | `f` | `g` |
| --- | --- | --- | --- | --- |
| `G2` | restored | refused | refused | refused |
| `h` | skipped | refused | restored | refused |
| Default cross | future omission | skipped | refused | refused |
| `f` | future omission | future omission | skipped | restored |

All these omissions keep the retained births on the same physical
inputs and outputs. Skipping the tested loss itself keeps its
before-birth offers. For a control with a missing input, omitting the
birth that made the first source stops the suffix at slot 15 because
`(81,82)` is absent. Each actual receipt offers a meeting on its first
two names, and those names are unavailable on the tape omitting its
producer. For the fresh comparison at `g`, `(249,220)` is offered and
`(169,249)` is refused. The other named fresh substitutions are in
the results. [Exact physical rows and trials](lists.json)

## Exact separate parts

The complete menu containing `77` has 70 names after `h` and holds all
four tens. The default cross uses an old-four name from one terminal
and a fresh-six name from the other. It detaches all of list 1 into a
24-name factor including the default receipt. That whole factor agrees
on the same names with either `G2` or `h` omitted. The continuing menu
has 50 names after the default and 42 after `f`.

The other ten in list 2, `167–170` and `219–224`, is a separate
432-word factor after `f`. Its missing words are mixed on the four
and the six with odd combined parity. The same factor occurs at this
cut with `G2` or `h` omitted. Omitting `f` instead leaves the ten with
both combined parities available and lets the same watch survive at
`g`. Actually paying `g` separates the opposite pair `(169,170)` and
one sixteen with 27,900 missing words. All 17 names protected for the
`f` omission, and both older receipts, stay unused through `g`.

## Reproduce

Run from the repository root. The single-list pilot took 3.76 seconds
at 66,668 KiB peak resident memory. The two-list replay took 14.67
seconds at 138,836 KiB. Both used the 512 MiB cap. Each paid prefix was
checked by physical conjunction and forgetting, K1–K3, and independent
backward completion. The factor tests compare full projected Boolean
relations. The evidence covers the stated prescribed histories.
[Checker](lists.py)

```sh
set -o pipefail
part=research/REMEMBER-CAUSES-20261213-001/replay
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/lists.py" --pilot >/dev/null
timeout 120s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/lists.py" | cmp - "$part/lists.json"
```
