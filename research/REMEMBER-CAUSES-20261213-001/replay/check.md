# Identical named present states with different answers about earlier losses

One legal birth `(1,2)` from the eight-name seed makes `Q=9–14`. Its
missing relation requires separate mixing on `Q` and `3–8`, with odd
combined parity. A common nine-birth high uses `Q`. Reserve one of its
children, `27–32`, and use the other for the subsequent marked cells.
The seed's 130 allowed words pass K1–K3 in KnotLab. [Frozen test](../instrument.md) · [Nine-birth cell](../../FREE-CAUSE-20261212-001/cost/proof.md#one-decision-on-an-intact-six)

Each marked cell has one actual high followed by ten births. Two of
these spend `S2,S3,T2,T3`, making `U,V`. Choice `0` pays `(S2,T2)` and
`(S3,T3)`, while choice `1` pays `(S2,S3)` and `(T2,T3)`. In each of
`U,V`, double the first and second pairs to make `X,Y`, cross `X1,Y1`,
then pay the old fifth name with `X2`. The checker verifies that the
surviving descendants of each filtered six have odd total parity in
every actual and omitted history. Each completed cell has the same
available names and the same complete allowed relation under both
choices. All later labels, including the high being tested and its
receipt, are fixed by their producing slots.

## Two marked losses

In the 49-birth histories the marked highs are at slots 19 and 38,
on `(93,90)` and `(207,204)`. They actually lose meetings `(91,107)`
and `(205,221)`, respectively, on all four tapes. The final payment
`(27,3)` removes `(189,195)`. The four complete allowed relations
agree on the identical names at slots 29, 48, and 49, including
immediately before and after this final payment.

| Choices | Only birth 19 omitted | Only birth 38 omitted |
| --- | --- | --- |
| `00` | refused | refused |
| `01` | refused | restored |
| `10` | restored | refused |
| `11` | restored | restored |

Each entry concerns `(189,195)` after the retained final payment.
Every comparison offers that pair immediately beforehand. In the
actual histories, the last two sixes admit parity pairs `00,01,10`
before the final payment and only `00` afterwards. A restoring
omission admits `01` and `10` afterwards as well. Every omitted high
is exactly one removed knot with every other retained row unchanged.
A trial on two names of its own receipt is offered on the actual
tape and unavailable when that high is omitted.

## Three marked losses and the renaming control

All eight 68-birth histories also match on identical names. Their
whole relations agree at slots 29, 48, 67, and 68. The earlier lost
meetings are `(91,107)`, `(205,221)`, and `(319,335)` at slots 19, 38,
and 57. The final payment still uses `(27,3)`, and now loses `(303,309)`.
All 24 single-omission histories keep the exact named suffix. The watch
is offered just before the final payment in every comparison. The eight
answer vectors run from `000` through `111`, with `1` for restoration.
[Two-choice receipts](results.json) · [Three-choice receipts](stress.json)

For the `01` tape, reversing the six names of every receipt across the
whole raw history preserves both omission answers and the entire
final relations under transport, in the actual and omitted tapes.
In the four main tapes, the first payment of a changed pairing uses
one physical supplier for choice `1` and two suppliers for choice `0`.
A pure renaming of a complete history preserves that count at its
birth slot. The match of the four present relations therefore leaves
different answers to the same interventions on the same earlier rows.

## Reproduce

Run from the repository root. The one-choice pilot took 1.84 seconds
at 57,960 KiB peak resident memory. The two-choice replay took 10.72
seconds at 88,364 KiB. The three-choice replay took 43.12 seconds at
143,720 KiB. The 512 MiB cap applies to each run. The checker adds and
projects the physical knot at every retained prefix, tests K1–K3, and
compares against the backward completion. It checks whole-relation
equality by exact Boolean decision diagrams. [Checker](check.py)

```sh
set -o pipefail
part=research/REMEMBER-CAUSES-20261213-001/replay
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --bits 1 >/dev/null
timeout 120s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
timeout 150s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --bits 3 | cmp - "$part/stress.json"
```
