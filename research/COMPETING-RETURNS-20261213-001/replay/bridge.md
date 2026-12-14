# Entering two continuing roles from the prepared 24

One loss of the prepared 24 can supply the first two returns. From the
advanced loss at birth 22, write `p=(123,118)` at birth 23, using the first
name of `U` and the first name of the passive five `B`. The payment separates
the mixed-even six `V=129…134` with exactly 30 words in its missing relation. The
old `(127,129)` meeting is lost at `p`. Withholding birth 22 while keeping
`p` restores this very meeting. [Construction](../../PAY-RETURNS-20261213-001/returns/advance.md) ·
[Named results](bridge.json)

Use `B2…B5` as slots 3–6 of `K[−2]` and the remaining names of `U` in
their old slots as `K[−1]`. Double slots 3 and 4 of `K[i−2]` to create
`K[i]`, beginning with `(B2,B3)`, then pay `f_i=(K[i,1],K[i−1,2])`.
Watch `(K[i−2,5],K[i,6])`.

| Payment | Birth | Watched meeting | Individual omissions that restore it |
| --- | ---: | --- | --- |
| `p` | 23 | `(127,129)` | Advanced loss, birth 22 |
| `f0` | 26 | `(121,158)` | `p` |
| `f1` | 28 | `(127,170)` | `p`, `f0` |
| `f2` | 31 | `(157,188)` | `f0`, `f1` |
| `f3` | 33 | `(169,200)` | `f1`, `f2` |
| `f4` | 35 | `(187,212)` | `f2`, `f3` |
| `f5` | 37 | `(199,224)` | `f3`, `f4` |
| `f6` | 39 | `(211,236)` | `f4`, `f5` |

Every watched meeting is offered immediately before its actual payment
and refused afterwards. From `f1` onwards, the corresponding joint
omissions also give offered before and after. With `p` omitted, `f0`
keeps its usual watch offered and loses the earlier watch `(127,129)`.
It still loses 144 survivor meetings in that legal replay.

At birth 24 the replay spends the advanced loss’s receipt on `(135,136)`.
At birth 29 it spends `p`’s receipt on `(141,142)`. Both spends pass the
whole-stage knot test and lose zero survivor meetings. These are their
first uses. A literal omission of either producer stops at its spend on
unavailable inputs, while all other legal payments before that cut stay
fixed. With those two spends held out and all remaining names fixed, the
advanced loss also restores `f0`’s watch. It restores none of the tested
`f1` through `f6` watches. The omitted `p` still leaves `f0` a real loss
on `(127,129)` in that control, with 120 survivor meetings lost.

The pilot checks through `f1`. The full check retains 39 births in the
main order and 37 in the held-out-spend control. This is a finite named
control for entry from the prepared 24. [Shared replay method](check.md) ·
[Checker](bridge.py)

The pilot took 1.52 seconds. The full check took 12.07 seconds at
93,628 KiB peak resident memory under a 512 MiB address-space cap.

```sh
set -o pipefail
part=research/COMPETING-RETURNS-20261213-001/replay
timeout 25s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/bridge.py" --pilot >/dev/null
timeout 45s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/bridge.py" | cmp - "$part/bridge.json"
```
