# The first losses after a successful departure

In the four-terminal replay, use the cross-half `f=(1208,1508)` and the
departed terminal 2. Pay its second double and `g=(1272,1278)`. The
watched meeting at `g` is lost on the actual tape, restored when only
`f` is omitted, and still refused when only `e` is omitted. Every
comparison offers the watched meeting immediately before `g`.
[Prepared family replay](check.md)

The actual `g` leaves a separate sixteen with fives `A=1273–1277`,
`B=1279–1283` and receipt `D=1284–1289`. The checker extracts this factor
from the full physical relation. Its 27,900 missing words are exactly
the words mixed on each group with even total parity.

## Two draws avoiding the receipt

All 45 first pairs outside `D` were paid literally. Each retains every
old offer on surviving names. In the projected factor, the 20 doubles
are equivalent under within-five permutations and exchanging the two
fives, with `D` fixed.
The 25 crosses form the other such class. The checker pays every one
of the 91 second pairs outside `D` after a representative of each
class. Thus the two representatives cover all 4,095 ordered two-draw
histories. Every retained write passes K1–K3 and no second write removes
an offer on surviving old names. Each resulting 24-name menu offers all
276 pairs, including pairs with the fresh six. After a first double the second
trials include three pairs within its residual triple `S`, 18 crosses
between `S` and its six `U`, and 15 pairs within `U`.

## Third-draw sharpness and continued losses

Cross `(1273,1279)`, `(1274,1280)`, then `(1275,1281)`, holding `D`
untouched. These births remove 0, 0, and 76 surviving old offers from
the sixteen's descendants. The meeting `(1276,21000)` is possible
immediately before the third cross in all four physical histories.
Paying the third cross loses it on the actual tape. Omitting just `g`
restores it, while keeping `g` and omitting either `f` or `e` leaves
the refusal. Each comparison keeps all the later rows on their actual
names and passes K1–K3 at each retained write.

A second continuation crosses the original `A` first with `B`, then
with the first six it just made, then with the second. For the next
round take the five surviving names of the second and first outputs
as `A` and `B`, respectively. The third cross `h` uses neither a name
of an earlier loss's receipt nor an input whose name would be absent
under an earlier omission. The watched groups are the two surviving
names of `A` and the four surviving names of `B`. Their unspent names
are interchangeable within their producing knots. Each row reads
eight offered meetings immediately before `h` in every tape.

| Loss | Actual input pair | Representative watched pair | Only single omission restoring all eight |
| --- | --- | --- | --- |
| `h1` | `(1275,22006)` | `(1276,1280)` | `g` |
| `h2` | `(22009,22024)` | `(22010,22002)` | `h1` |
| `h3` | `(22027,22042)` | `(22028,22020)` | `h2` |

The actual tape and every other single omission of a preceding listed
loss give zero offers after that row. The tests keep the same physical
input and output names through every retained birth. Together with the
prepared-family replay they give one checked sequence
`e → f → g → h1 → h2 → h3`, with only the adjacent earlier omissions
restoring the selected refusals. [Named outcomes](hits.json)

## Reproduce

Run from the repository root. The pilot used 5.58 seconds and 85,932 KiB
peak resident memory. The census and all three renewed comparisons used
10.88 seconds and 94,080 KiB under the 512 MiB cap. [Checker](hits.py)

```sh
set -o pipefail
part=research/FIRST-DEPARTURE-20261213-001/fan_check
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/hits.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/hits.py" | cmp - "$part/hits.json"
```
