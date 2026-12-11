# The original readings and one extra name

Restoring the original reading `O_T` alone never restores `O_(2T)` after
a product or H-use cut on this replay. Among all single extra names up
through the registered cutoff, the only successful repair of a product
cut reinstates the omitted physical knot through its projection. H-use
cuts can be repaired by sharing a finishing distinction in the cases
below. The old and late readings are those of the predecessor's hidden
products, on the original chronological names of its saved replay. [Instrument](../instrument.md) · [Original readings](../../PRODUCT-HELPER-20261211-001/hidden/proof.md) · [Saved replay](../../PRODUCT-HELPER-20261211-001/referee/replay.py).

## Exact comparisons

At each `T`, make the trace with `Trace.line(m+2, off_branch=True)` where
`T=2^m`. The inclusive cutoff for extra names is the name of
`W=H(T+2,0)`. The prefix consists exactly of physical knots whose new
name is at most `W`. For a proposed repair, conjoin a second intact copy
of this prefix with the damaged late trace. Equalities identify just the
names observed in `O_T` and, where tested, one extra. All other distinctions
in the copy are private to it. Quantifying them away imposes exactly the
old allowed relation on the chosen names, without prescribing any letter.

The intact old and late projections were checked on every word. After
any of these joins, every word of the intact late reading is still
available, since its intact assignment can be used on both copies. It
therefore suffices to test its two previously excluded words. The check
tries each word with both values of the live `a`. It tests both physical
knots of each selected product, its H use and its Q use through `T`.

| T | Old / late width | Cutoff name `W`, five / six start | Eligible extra names, five / six start | Late knots, five / six start |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 7 / 9 | 77 / 78 | 70 / 71 | 157 / 158 |
| 4 | 9 / 11 | 141 / 142 | 132 / 133 | 323 / 324 |
| 8 | 11 / 13 | 291 / 292 | 280 / 281 | 581 / 582 |

The 72 product and H-use cuts free both readings. Restoring `O_T` alone
leaves the late word with all of its initial `S` names zero admissible
at `a=1`, and its complement admissible at `a=0`. The 36 Q cuts leave
the missing words unchanged. Putting any omitted physical knot back
recovers the intact reading. The 19,926 single-extra comparisons gave
38 successful augmentations across 30 of the 72 cuts that released
the late reading. [Chronological names, roles, omissions and sign results](results.json).

The failure with `O_T` alone extends across the original family. Both
`S_T` and `D_T=R(T,1)` are among the initial `S_(2T)` names. The two
excluded late words give those names the same letter. The two old
exclusions require opposite letters on `S_T` and `D_T`. Thus a damaged
assignment allowing either late excluded word already satisfies `O_T`,
whatever its values on the unobserved `U_T,W_T`. Restoring any proper
projection of `O_T` also leaves that assignment available.

## The extra names that suffice

| T | Both physical H-use cuts that can be repaired | Single extra names |
| ---: | --- | --- |
| 2 | At `p=1,2` | Either `a` (name 1) or `b` (name 2) |
| 4 | At `p=1,2,4` | `a` only |
| 8 | At `p=8` | `a` only |

The table is identical for the two starts. Other eligible names in the
H-use comparisons fail, including the extra initial helper in the
six-knot start. For each successful shared-name augmentation, every
member of `S_T` is essential. Keeping `S_T` and the extra, the sufficient
subsets of `U_T,D_T,W_T` are exactly `U`, `UD`, `UW`, `DW` and `UDW`.
Thus one can use either `U_T` alone or both `D_T,W_T` as the remainder of
that supplied interface. This is sufficiency in the remaining physical
context of the tested cuts.

In every size the first knot making `B(1,5)` can be repaired with its
private distinction `d₁`, name 20 in the five-knot start and name 21
in the six-knot start. This succeeds only for the first of its two
knots. `O_T` already contains its two input names, `V(1,5)` and the
initial `A(1,5)`. The interface with `d₁` therefore contains the entire
omitted triple. Keeping only those three names gives exactly the six
not-all-equal words and restores the late reading. Forgetting either
input defeats the augmentation. No extra at the cutoff repairs the
second knot of that product or either knot of any later tested product.

## Reproduction

The small replay at `T=2` with the five-knot start took 0.07 seconds.
The retained run for all six configurations took 1.53 seconds and
25,156 KiB peak resident memory under a 256 MiB virtual memory cap.
The successful extras and proper parts are tested on those six
configurations. The argument for `O_T` alone uses only the exact
excluded-word descriptions and holds for all `T=2^m` with `m≥1`.
[Checker](check.py) · [Results](results.json).

```bash
(ulimit -v 262144
.venv/bin/python -B research/RELATION-RETURNS-20261211-001/extras/check.py)
```
