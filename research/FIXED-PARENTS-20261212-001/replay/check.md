# Different partners change the future of the same six

All six ordered pairings pass all nine births in both preparations. In the preparation made with two earlier crosses, the four ways of crossing Q with A lose the 36 meetings at birth 4 and again at birth 9. Both orders that double Q and A retain every tested meeting. The preparation made with two earlier doubles retains every tested meeting in all six orders. The literal knot making B spends `(41,42)` in every record. [Frozen comparison](../instrument.md)

## Physical trials

XY denotes the preparation with two earlier crosses and XX the preparation with two doubles. Every record starts with `(39,40)`, `(41,42)`, `(45,46)` and ends with `(51,52)`, `(53,54)`, `(75,76)`, `(55,77)`. Cuts 3–5 compare B `51–56` with C `57–62`. Cuts 8–9 compare `81–86` with `87–92`. Both groups are wholly available at each cut.

| Birth 4 inputs | Birth 5 inputs | XY offers at cuts 3, 4, 5, 8, 9 |
| --- | --- | --- |
| `(43,44)` | `(47,48)` | 36, 36, 36, 36, 36 |
| `(43,47)` | `(44,48)` | 36, 0, 0, 36, 0 |
| `(43,48)` | `(44,47)` | 36, 0, 0, 36, 0 |
| `(44,47)` | `(43,48)` | 36, 0, 0, 36, 0 |
| `(44,48)` | `(43,47)` | 36, 0, 0, 36, 0 |
| `(47,48)` | `(43,44)` | 36, 36, 36, 36, 36 |

The first XY loss in a crossed order occurs at birth 4. At cut 5 that absence is inherited. The later pair is available at cut 8 and loses its meetings at birth 9. Both later groups descend through actual names supplied by B.

The checker tested K1–K3 for 108 written prefixes and reproduced each relation by eliminating the hidden names from the unordered physical knots. It adjoined a physical knot for each of the 2,160 monitored trials and forgot its two inputs, retaining every other available name. Missing words of one parity certify K2 and the all-zero allowed word certifies K3. K1 records the offer. For one named trial at every cut in each preparation it also projected the complete raw roster with that trial added. For an offering trial, a raw-clause SAT check verifies the saved fixed exterior and the missing word on the fresh six. As a deliberately wrong test, forgetting everything outside B and C before the trial on `(51,57)` at cut 3 makes K1 fail, although the full physical trial passes. [Executable replay](check.py) · [Exact receipts](results.json)

## B's missing words and the effect of renaming

In each crossed order in XY, 62 mixed B words extend to full missing words at cut 3. At cuts 4 and 5 that number is 30, all even. The double orders in XY and all orders in XX retain 62 mixed B words of both parities at each of the three cuts. B itself has all 64 allowed words at each cut in every record.

Each row below counts all internal offers among the available descendants of Q, and the last column restricts that count to the names descended from B.

| Preparation and middle pairs | All internal offers at cut 5 | All internal offers at cut 9 | B and descendants at cut 9 |
| --- | ---: | ---: | ---: |
| XY, crosses | 205 | 325 | 135 |
| XY, doubles | 325 | 861 | 231 |
| XX, either | 325 | 861 | 231 |

At both cuts, each named XY cross menu is a strict subset of either XY double menu. There are zero cross-only offers, and 120 double-only offers at cut 5 and 536 at cut 9. For instance, `(49,51)` can meet in both double orders at cut 5 and in none of the cross orders. The XX menus agree on every named offer at those cuts.

At cuts 5 and 9, swapping names within `43,44` or `47,48` gives the verified renamings between the four cross histories. Exchanging D and E gives the renaming between the two double histories. These maps fix B, C, and the whole fixed continuation, and carry both the knots and the full projected relations within each class. The XY offer totals distinguish the classes under any renaming. The raw knot counts distinguish them in both preparations. Changing the middle doubles to crosses replaces two knot pairs sharing two names with four knot pairs sharing one name.

## Reproduction

Run from the repository root. The first registered order took 2.31 s at 69,236 KiB peak RSS. All six orders took 11.96 s at 97,744 KiB peak RSS. Both runs used a 512 MiB address-space cap.

```bash
checker=research/FIXED-PARENTS-20261212-001/replay/check.py
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" --pilot > /dev/null
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" > "${checker%/*}/results.json"
```

The replay exhausts the six registered orders and stops at birth 9. The comparison of complete exteriors and the general continuation claims have separate evidence.
