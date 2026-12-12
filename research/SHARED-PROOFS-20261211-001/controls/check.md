# Physical releases and the coefficient test

The eight-name law permits every odd word and both constants. The replay starts with one such knot, spends two names to write a second knot, makes four single uses of each, then spends the seed's released pair to write `root.A`. Each tested part has eight physical knots. `A` writes `B` using two of its six fresh names. The pairs of knots `A,B`, `B,C` and `C,D` then write twice each, producing `C,D`, `E,F` and `G,H` in that order. This leaves two names at each of `B` and `C` after four actual single uses. Spending each pair makes a fresh child. The separate pair left at `A` stays available. Trying one of its names with a fresh name of `G` yields a full reading, so that write is refused in each copy.

The writer conjoins the eight-place relation and quantifies out the spent pair after each birth. It checks K1–K3 on the complete list of once-used names at every prefix. A separately compiled literal solver uses a clause for every forbidden eight-name tuple. At the seed it finds 130 allowed words. The canonical `knotlab` check passes K1–K3 there and on the six ordered names of the pinned part described below.

## Ordered pairs and missing readings

In each part, pin the remaining groups of `A,D,E,F,G,H` to weights `1,2,2,2,2,2`. Denote the three ordered pairs by their parities `P,L,R`, with `P` into `A` and `L,R` spent from `B,C`. The sum of the six groups' pinned bits is odd. All ordinary solutions require `P+L+R=1` modulo two. The exhaustive literal table has 56 of the 64 ordered six-bit words, compared with 32 under odd-only. The eight excluded words have `P=0,L=R=1`, with every orientation counted. Either `B` or `C` can be all zero at `000`, with every other knot ordinary. Deleting either leaves the seven other knots connected by shared names.

| `P,L,R` with `P=LR` | Actual ordered representatives | Compatible physical words at the eight knots |
| --- | --- | --- |
| `000` | `00 00 00` | `B` zero, seven odd |
| `001` | `00 00 01` | All odd |
| `010` | `00 01 00` | All odd |
| `111` | `01 01 01` | All odd |

The 34-knot history uses three copies of the part and has four terminal knots. The prelude pins the second knot's residual pair to weight one and the six fresh names at its four crossed knots to weights `1,2,2,2`. Each terminal's six fresh names have weight two. These choices give a missing whole word. Across all seven spent release pairs, the literal projections with the selected exterior pinned yield both equal words on the earlier side and both mixed words on the newer side. The pilot checks the same distinction at three spent release pairs in 16 knots.

From 34 knots, a later doubled use at one terminal spends a pair pinned `10` in the old word. Its new six names have weight two. The old reading survives when measured again on the original list. The new list has a missing word with the same seven separated releases, and the new used pair shows the same two parity classes. An alternative continuation from 34 knots spends three disjoint pairs at each terminal. The three new knots at each terminal have fresh-six weights `2,2,1`, so the original terminal has eight hidden names. These twelve extra doubled uses serve the coefficient control.

| Checked history | Knots | Exterior names | Single changes allowing the chosen word |
| --- | ---: | ---: | --- |
| Pilot | 16 | 68 | All 68 one-bit changes and all 16 physical omissions |
| Three parts | 34 | 140 | All 140 one-bit changes and all 34 physical omissions |
| One later use | 35 | 144 | All 144 one-bit changes and all 35 physical omissions |
| Eight hidden names at each terminal | 46 | 188 | All 188 one-bit changes and all 46 physical omissions |

The literal solver rejects the chosen full exterior word and its complement in every row of the table. Each omission keeps the specified exterior word fixed and deletes only the named physical relation. The JSON records all ordered physical names, every prefix count, and both truth tables' allowed counts.

## Operator on the hidden names

Choose four test bits, one per terminal. The six-bit table supplies actual internal assignments for each part, with the two child products and their product as inputs. At the root, keep its incoming pair `00`, including at the all-one test input. At the other fifteen inputs, the failing knots are exactly the terminals whose bit is zero. At the all-one input, just `root.A` fails. The same statements hold after either continuation. In the 46-knot case the three outgoing pairs at each terminal are held at `01,01,00`, satisfying all twelve new knots on all sixteen inputs. A terminal then fails on one specified eight-hidden-name tuple exactly when its test bit vanishes.

The Boolean multilinear expansion of each actual hidden bit uses only the constant, one leaf bit, a whole two-leaf product, or the whole four-leaf product. This was checked for all 66, 68 and 90 hidden names of the three operator cases. In characteristic two, sum evaluations on the fifteen inputs other than all-one to get a linear functional with value one on the constant one. It kills the generators outside the terminal knots. To test a terminal contribution, pin its indicator's local names to its tuple in the multiplier and reduce the other variables to squarefree monomials. For a nonzero normalized term, the degree of the product is the hidden arity of the indicator plus the degree of that exterior multiplier. The local indicator has a nonzero monomial on its full set of names, and the two factors use disjoint names.

| Physical case | Degree through which all original terms vanish under the functional | Normalized terminal products checked |
| --- | ---: | ---: |
| 34 knots | 3 | 520 |
| 35 knots | 3 | 402 |
| 46 knots | 9 | 41,832 |

For the 46-knot case the functional takes value one on the eight-name indicator at `rootLL.A` for the ordered bits `00010100` multiplied by `x110 x56`. These two actual names carry the sibling's bit and the other two-leaf product. This proves static degree at least ten for the displayed missing word, in either the ordinary polynomial degree convention or the degree convention after Boolean reduction. The finite case concerns one static identity and leaves the minimum degree with reuse open in this control.

## Reproduction

From the repository root, use `.venv/bin/python` with PySAT installed. The address-space cap is 512 MiB. The pilot took 0.48 s and 33,332 KiB peak RSS. The full check took 5.22 s and 158,260 KiB peak RSS.

```bash
/usr/bin/time -f 'pilot %e s %M KiB' timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/SHARED-PROOFS-20261211-001/controls/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/SHARED-PROOFS-20261211-001/controls/check.py
```

The outputs are [pilot.json](pilot.json) and [results.json](results.json). The finite replay fixes one legal ordering, a chosen pinning and its complement, and explicit orientations of the ordered pair bits. The draw weightings and claims about every late missing word have separate proof obligations.
