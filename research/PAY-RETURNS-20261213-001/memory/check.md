# Named comparisons from the eight-name seed

The [checker](check.py) uses the [original named tapes](../../RENEW-CAUSES-20261213-001/information/check.py). It replays each birth by conjoining the physical relation and forgetting the two spent names, with the complementary two-completion formula as a cross-check. For each marked loss it skips just that birth, verifies its original disappearing watch and its two restored-input sections, pays the same $f$ and tests the old refusal. It stops that omission exactly when a retained payment requests one of its missing receipt names. The new tests start a separate literal omission at $f$ and another at the last $g_j$. They never substitute a new supplier name. This is a same-study replay using the established physical update, with the [symbolic derivation](proof.md) providing the result for general $k$.

| Seed opening and bits | Common $f$ and first spending of each old receipt | Restored watches after all $g_j$ on omitting $f$ | After the $f$ receipt's first use |
| --- | --- | --- | --- |
| Direct, both one-bit histories | Row 32 pays $(27,3)$, next spends $(129,130)$ | $(81,213)$ and $(75,231)$ at row 39 | Spend $(195,196)$. At row 43 withholding the last $g$ restores $(231,255)$. |
| Direct, all four two-bit histories | Row 53 pays $(27,3)$, next spend $(129,130)$ and $(255,256)$ | $(81,345)$, $(207,363)$ and $(201,381)$ at row 64 | Spend $(321,322)$. At row 68 withholding the last $g$ restores $(381,405)$. |
| Through an independent mixed-even six, both one-bit histories | Row 38 pays $(63,41)$, next spends $(165,166)$ | $(117,249)$ and $(111,267)$ at row 45 | Spend $(231,232)$. At row 49 withholding the last $g$ restores $(267,291)$. |

At each matching cut the complete actual named tables agree over the different bit words. In all eight histories every proposed $g_j$ was paid, with its watch present before and absent after. Both names in each original marked watch and in $f$'s watch were still available at the final test. For every distinct pair of restored watches, the missing table has no word supporting both flips even singly at that same word. Physically trying the first two watches in either order on the omitted tape accepts the first payment and refuses the second.

At the cut after the old expiries the actual leaves have only the all-even parity vector. The $f$ omission has all-even and all vectors with a single odd position. At every realized exterior of each parity pattern, the table contains the full product of the corresponding mixed slices. A second exterior $P,Z$ cross removed every odd leaf section. Doubling in the first expiry's new six kept the single-odd sections. The same three local payments in the first leaf distinguished the resulting negative and positive omissions. The [five-draw price](price.md) used complete actual menus on one representative in the positive one-mark history.

A separate positive one-mark preparation starts inside an even six released by the actual loss $(43,45)$. Withholding that payment opens a full odd entrance section. The later retained $f$ again left just the all-even pattern on the two leaves even on that omission. The meeting $(135,267)$ was available before its local cross and lost after it in both histories, with the earlier loss's physical receipt still untouched. This checks the upstream no-shortcut control.

Run from the repository root with a 512 MiB address-space cap.

```sh
ulimit -v 524288
PYTHONPATH=tools .venv/bin/python -B research/PAY-RETURNS-20261213-001/memory/check.py
PYTHONPATH=tools .venv/bin/python -B research/PAY-RETURNS-20261213-001/memory/check.py --even-opening
PYTHONPATH=tools .venv/bin/python -B research/PAY-RETURNS-20261213-001/memory/check.py --size 2
```

The final runs took 7.99, 7.18 and 67.77 seconds, respectively. Peak resident memory was 105,812, 102,856 and 307,412 KiB. These checks cover one and two marks, and a third causal generation in one selected leaf.
