# One root high changes prepared descendants

Start from the actual mixed-even six `39–44` in the full earlier-cross preparation. Each cell uses both of its outputs D and C as sources for the two next cells. Every nonroot high is paid before the root high. A cell's inputs are its own source names or names born in its own preparation. The two matched histories use exactly the same physical rows in the same order, with the sole omission at the root high. Its receipt is untouched throughout. [Frozen test](../frontier.md) · [Executable replay](check.py)

The checker compares every pair of distinct terminal sixes before the root high, immediately after it, and at the omitted slot. It then pays a further high on **each** of those terminal sixes in one continuing history, with the same subsequent inputs in the omitted history. Each of those later cells has 36 meetings across its actual C and D immediately before its high. Its high removes all 36 in the root-paid history, and all 36 remain in the root-omitted history. [Named histories and pair trials](results.json)

| Height | Original terminal sixes | Offers removed at root high | Later actual losses requiring that root payment |
| --- | ---: | ---: | ---: |
| 1 | 2 | 36 | 2 |
| 2 | 4 | 216 | 4 |
| 3 | 8 | 1,008 | 8 |
| 4, early order | 16 | 4,320 | 16 |

At height four, all 120 pairs of original terminal sixes lose their 36 meetings at the root high. The sixteen later highs all have the same matched `0,36` reading. The final relations have 1,148 names with the root paid and 1,144 with it omitted. [Height-four stress check](stress.json)

In the height-one omitted history, after both terminal highs the two restored comparisons each permit a meeting. Paying a representative of each of those comparisons jointly still fails in either order. The root receipt itself accepts an internal pair on the paid history. That same trial is unavailable on the omitted history, where both input names are absent. The main matched suffix uses neither. [Joint and receipt controls](results.json)

## Other orders and one lower low

One order pays each nonroot high as soon as its own preparation finishes, before preparing its descendants. The other finishes all preparations and then pays the nonroot highs in reverse generation order. Both place the root high last in the prepared tree. The raw row sets and exact whole relations agree at the matched cuts, through the later highs on all terminal sixes. [Order checks](results.json)

Changing the high on the root's D child to low leaves every pair of terminal sixes within that subtree able to meet after the root payment. This leaves 36 such meetings at height two and 216 at height three. The subsequent highs on those terminal sixes preserve their C–D meetings on both root histories. On the other subtree each later high still gives a loss when the root was paid and leaves 36 available when it was omitted. [Lower-low control](results.json)

Every actual birth is checked by conjoining the eight-name rule and forgetting both inputs, with a separate two-orientation calculation. The height-one comparisons physically test all 36 pairs. At larger cuts each watched six is wholly available, so its six names are exchangeable while the rest of the raw record is fixed. A representative trial fixes the verdict of every pair of names on the two sixes. These are finite matched histories under the supplied order. [Checker](check.py)

## Reproduction

Run from the repository root with the predecessor's dependencies in `.venv`.

```sh
set -eo pipefail
part=research/FREE-CAUSE-20261212-001/branch_check
/usr/bin/time -f '%e s %M KiB' timeout 75s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 240s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
/usr/bin/time -f '%e s %M KiB' timeout 125s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --single-height 4 | cmp - "$part/stress.json"
```

The height-one pilot took 1.12 seconds at 66,324 KiB peak RSS. The standalone check through height two took 9.58 seconds at 75,188 KiB. The full height-three run took 55.03 seconds at 130,448 KiB. The early-order height-four check took 67.36 seconds at 162,036 KiB. Every run used the same 512 MiB address-space cap.
