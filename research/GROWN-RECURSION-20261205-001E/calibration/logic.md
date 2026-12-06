# Which old values can support the fixed closing knot?

Use the released group 0 roster through birth 129. On the reading `(46,68,44,58)`, distinction 68 is the holder and 70 is the fresh mediator. Write `p=4`, `h=68`, and `z=70`. The two writes are `NAE(a,b,z)` and `NAE(p,h,z)`, with distinct old donor distinctions `a,b`.

On a complete old state, an equal pair forces `z` to its opposite value. An unequal pair leaves `z` open. Eliminating `z` from the two writes therefore forbids exactly `a=b=0, p=h=1` and `a=b=1, p=h=0`. The first write by itself extends every complete old state.

## The two signs on the released source

For either lost word, let `t` be the common value on 46, 44 and 58, so `h=1−t`. A target state can be removed only when `p=1−t` and `a=b=t`. The intact lost states have `p=1−t`. Every state on the corresponding ancestral word in a literal cut has `p=t`, so the two writes preserve its whole old state for every donor. The old bypass states in every cut have `p=1−t`. Erasing all of them requires both donor distinctions to come from columns forced to `t` on those states.

| Literal omission | Aligned complete originals per sign | Bypass complete originals per sign |
|---|---:|---:|
| Birth 99 | 77 | 126 |
| Birth 65 | 55 | 49 |
| Birth 58 | 8 | 70 |
| Starting knot D | 1 | 49 |
| Introducing knot J | 1 | 59 |

The intact lost states force `t` on exactly `{12,13,26,44,46,58}`. The birth-99 bypass reduces the intersection to **`{26,44,46,58}`**, and the other four bypasses preserve that intersection. Each of the other fourteen target words has an intact realization with unequal `p,h`, so every donor preserves it. The 49 supporting originals per sign already have their opposite-`h` sibling. In every such sibling `p,h` are unequal by the intact birth-99 relation. The same-original reversal witnesses for births 99, 65 and 58 preserve `p=t`, since both copies share original distinction 4. Keeping `h=1−t` therefore preserves both old witnesses for every donor. The forced-column condition is necessary and sufficient for the fixed literal signed comparison after the two writes.

## Existing payer incidence

Three written knots contain two of the four forced columns. Birth 61 wrote `(3,26,46)`, birth 65 wrote `(3,44,46)`, and birth 99 wrote `(25,46,58)`. The bare 65 and 99 omissions remove the latter two paying pairs respectively. Consequently **`(26,46)` is the sole common old pair compatible with the literal source condition**. This uses existing knots only.

## The fixed closing payer forces a refusal

Birth 123 wrote `(4,26,68)`, the sole old supporter of the fixed closing pair `(4,68)`. Let `a` be that old third, 26, and let `b` be the other donor distinction. On the old triple `(p,h,b)`, set `p=h=s` and `b=1−s`. The inherited knot forces `a=1−s`. The donor then forces `z=s`. The closing knot forces `z=1−s`. Thus the two mixed words in this prescription cannot survive the two writes. The unpinned whole-stage check requires both words even if their triple is written.

The sole commonly payable literal donor contains this inherited third, so no donor can complete the fixed two-write repair faithfully. On the sorted old triple `(4,46,68)`, the forbidden words would be `010` and `101`. This follows from the three displayed knots and the source-only forced columns. [Replay](logic.py) · [Exact receipt](logic.json)
