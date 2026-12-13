# Complete named comparisons and next-draw prices

The [physical checker](check.py) starts with the eight-name seed. For every retained birth it conjoins the eight-place physical relation and forgets its actual input names, then checks that the complement agrees with universal completion on the spent pair. The single omitted payment is skipped at its original slot. Every later receipt keeps its original names. In an independent read of the resulting missing tables, fixing the first restored input to zero or one gives the two sets of common words. They reverse under global complement, and their intersection equals the entire actual relation projected off the untouched six. The checker compares the four-flip test in the zero-oriented set to the actual receipt-and-forgetting test before and after the final birth. This is a same-study finite check using the [established physical replay code](../../WHICH-CHOICE-20261212-001/combination/replay.py).

At the one-mark seed opening the loss in slot 21 spends $(118,90)$, removing $(74,81)$. After ten more payments, all six receipt names remain, both watched names remain, and both histories have the same entire relation on the same 132 names. The negative omission's two full sections agree. In the positive case they differ. Slot 32 spends $(27,3)$, removing $(81,75)$. This is restored only in the positive omission. Every old surviving disappearance at rows 22 through 31 was tested against the same intervening payments with slot 21 withheld. Neither history had a direct successor during those ten rows.

At the cut preceding slot 32, 2,126 unordered payments are allowed. To test **all** next payments, group eligible common pairs by the producing birth or births of their inputs. The unspent names of any one maker can be permuted freely on both tapes. Its original relation treated the six positions symmetrically, and the later payments never singled out those surviving names. The untouched original seed letters obey the same symmetry. The producing groups thus cover all safe pairs in 100 classes. Pay one representative of each class on the actual and omitted tapes, compare the entire new menus against the old actual menu, and weight by class size and the actual first-name degrees. A payment using the omitted receipt is ineligible for restoration and remains in the probability denominator.

| Number of old lost meetings restored | Number of distinct next payments in the positive history |
| ---: | ---: |
| 36 | 36 |
| 60 | 144 |
| 68 | 36 |
| 76 | 9 |
| 80 | 78 |
| 156 | 36 |

The positive history has 339 qualifying next payments, giving $339/2126$ under uniform unordered legal pairs and $4471/24794$ under uniform eligible first names followed by a uniform partner. The negative history has zero qualifying payments at the same complete actual menu. All 132 available names are eligible. The [proof](proof.md) extends the negative result to arbitrary further continuations. The finite count is specific to this cut.

For two marks, slots 21 and 42 spend $(118,90)$ and $(244,216)$, removing $(74,81)$ and $(200,207)$. The complete actual relations coincide across all four words at slots 31, 52 and 53. The common target in slot 53 spends $(27,3)$ and removes $(207,201)$. For each word both original watches survive, every intervening row in each single omission is legal, and the two answers to the final test equal the two chosen bits. The complete actual-versus-omitted comparison at every payment in each mark's own ten cleanup rows found zero direct successors there. On the alternate seed opening through a separate even six the two marks are in slots 27 and 48. All four words again pass their individual omission and complete-state tests at the common final slot 59.

The one-mark pilot took 1.72 seconds and 51,652 KiB of peak resident memory. The complete one-mark next menu and earlier menus took 11.69 seconds and 78,912 KiB. The two-mark histories with earlier menus took 22.89 seconds and 80,912 KiB. The alternate two-mark opening took 13.51 seconds and 70,888 KiB. Each run had a 512 MiB address-space limit. Run from the repository root:

```sh
PYTHONPATH=tools .venv/bin/python -B research/RENEW-CAUSES-20261213-001/information/check.py --earlier-menus --next-menu
PYTHONPATH=tools .venv/bin/python -B research/RENEW-CAUSES-20261213-001/information/check.py --size 2 --earlier-menus
PYTHONPATH=tools .venv/bin/python -B research/RENEW-CAUSES-20261213-001/information/check.py --even-opening --size 2
```
