# A grown sender that physically rules out the other delayed input

Before each public payment we double the two receiving groups in slots 5 and 6, and grow their new sending sixes at the prescribed depths. The next comparison uses slots 1 and 2 of only one original sending six. At the delayed input both terminal sixes are still present, and the pair from just one of them can be paid. This uses the original round's receiving slots for zero and one. [Frozen comparison](../direct/question.md) · [Checker](check.py) · [Exact trials](control.json)

| Raw choices | First three reports | Ordinary fourth payment | Sole delayed input paid | Final payment |
| --- | --- | --- | --- | --- |
| `1100` | `100` | `0` | `1` on `(20926,50000)` | `1` on `(54864,54608)` |
| `0110` | `010` | `0` | `0` on `(20792,50128)` | `0` on `(54736,54480)` |

At each clean cut after the third public report there are 148 births beyond the seed and 600 available names. The delayed pair is tested after the fourth raw input and its actual intermediate payment, at 192 births and 776 available names. Both pairs use available names. The same two final proposals are compared in each history. Each finished history has 948 available names. [Recorded choices and counts](control.json)

The separate older sender has 22 names on `1100` and 26 on `0110`. Its whole table factors from the rest, and a terminal name can meet every other member of the part. At the use, the active sender's table projects to the stated successive parity conditions. After the use its old guarded pair is an independent opposite pair, its intervening fours are mixed, and its remaining terminal five is mixed. Either equal assignment on the original sending six's slots 5 and 6 still extends to missing words before use and removes the physical permission. Every terminal name is interchangeable within its six at the comparison, and using slot 2 gives the same two legality verdicts as slot 1. [Delivery proof](../direct/delivery.md) · [Sender identification](../direct/identify.md) · [Projected tables and conditional trials](control.json)

## Withholding and ordinary-input controls

Withhold the first public payment in each history and keep every subsequent physical row exactly as recorded in the intact history. Both immediate uses from the kept side still succeed, and either rival could also serve each immediate use. At the delayed fork both old proposals now work individually and jointly, in either order, with the same four names and targets. Paying the originally kept proposal reproduces the same final payment with 944 available names. The complete roster comparison confirms that the sole removed row is the first public payment. [One-row omissions](control.json)

From each prepared delayed fork, try the ordinary triple letters `(40388,50128)` for zero and `(40387,50000)` for one. These use the same target slots as the old proposals. Both can be paid individually, and either payment refuses the other. In the actual delayed path all three triple names `40387,40388,40389` are still available at the final payment. [Same-target controls](control.json)

The replay uses a decision diagram for the entire named relation, ordering the variables of each chain next to its original sending six. It conjoins the birth rule, forgets its inputs, checks K1–K3, and compares the whole result to the independent two-orientation calculation. The checked paths follow the supplied order and correspondence. The present-state preference and its behavior under changing matches are established in the separate proof. [Preference proof](../direct/proof.md)

## Reproduction

Run from the repository root with the predecessor checker's dependencies in `.venv`.

```sh
set -eo pipefail
part=research/COMBINE-CHOICES-20261212-001/direct_replay
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=1073741824 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 180s prlimit --as=1073741824 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/control.json"
```

The pilot took 3.03 seconds at 69,972 KiB peak RSS. The full check took 73.78 seconds at 93,556 KiB peak RSS. Both used the one GiB address-space cap.
