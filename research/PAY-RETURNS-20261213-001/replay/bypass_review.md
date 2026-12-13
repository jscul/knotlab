# Literal review of the return that passes the two-link cutoff

I reconstructed the [bypass](../returns/bypass.md) on named physical
rows at width `r=2` and with zero, one and two additional ordinary
losses before releasing `Q′`. Every retained row passes K1–K3. In
each positive comparison I withheld just the predecessor and kept
all other payments in their original order, including the real uses
of older receipts. [Physical update used in the check](check.md)

| Link or release | Slot on the checked order | Watched pair or new six | Actual survivor losses | Restorations in the predecessor omission |
| --- | ---: | --- | ---: | ---: |
| `h → G` | 23 | `(49,124)` | 68 | 68 |
| `G → e` | 25 | `(100,121)` | 72 | 60 |
| `e → p0` | 29 | `(125,133)` | 100 | 88 |
| `p0 → p1` | 33 when delayed | `(125,175)` | 128 | 116 |
| `p1 → p2` | 37 when delayed twice | `(125,199)` | 156 | 144 |
| Double releasing `Q′` | 33, 37, 41 | `201–206`, `225–230`, `249–254` | 0 | |

All displayed watches are offered immediately before the actual
loss and refused immediately after it. Each corresponding omission
restores the displayed watch at both cuts. In the trials from
`e → p0` onwards, I fixed the restored slot of the partner six
opposite the last unspent member of its five, and fixed the preceding
opposite pair in its actual sector. The watched flip works at those
pins. At each release `Q′` is an independent mixed-even six. With its
last parent omitted all 32 mixed-odd words work at a single named
exterior. The first two doubles and a cross inside `Q′` then give an
actual 20-meeting loss. That same omission restores all 20, including
the watched flip both before and after the cross at the same exterior.

The earlier comparisons stop at actual uses of their absent receipts.
For example, omitting `h` while retaining the tape stops on `(87,88)`,
omitting `G` through `p0` stops on absent `141`, and omitting `e`
through the release of `Q′` stops on absent `153`. In the delayed
versions the older `p` receipts are spent as specified. The older
omissions are undefined, while the last parent's omission stays
defined through the final test. The preparatory singles, expiry
payments and final releasing double each remove zero old meetings.

## Scope of the ordinary-triple estimate

`G` crosses two full sixes. From `e` through every delayed `p` on this
route, the two inputs come from a mandatory mixed triple and a
distinct mandatory mixed six. I checked the complete actual missing
relation of their part immediately before each of these losses. It
is the product of the separate mixing predicates with one fixed total
parity. Thus each of these parents qualifies for the `551/1155`
bound on all its direct successor loss births, including successors
outside the ordinary-triple class. From a fixed ordinary parent,
conditioning at each paid successor gives the usual geometric upper
bound on paths that keep an ordinary parent at each successive step.
The harmless releasing double does not add a loss to such a path.
[Ordinary-triple bound](../../REBUILD-SPLITS-20261213-001/mark/proof.md)

The next loss which starts a new wider preparation inside `Q′`
again crosses two sixes. Consequently the ordinary-triple estimate
controls an arbitrarily long delayed segment of the bypass. Closing
a bound across repeated cycles also requires charging the new
nonordinary step and accounting for which returns are reached.

The pilot through `e` took 0.39 seconds. All three named replays and
the single omissions took 3.12 seconds at 70,140 KiB peak resident
memory under the 512 MiB cap. The longest tape had 44 births, including
the final three-payment probe inside `Q′`.
