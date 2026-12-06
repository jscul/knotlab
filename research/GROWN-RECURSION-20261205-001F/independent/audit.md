# Independent audit of the fresh extension test

Consider a faithful roster on a declared finite set of old distinctions. Each written triple has exactly the six mixed words and each unwritten triple has all eight. The proposed knot uses distinct old distinctions `x,z` and a fresh distinction `h`. Every complete old state extends by setting `h=1-x`. Therefore all old tables are unchanged. The written triple `(x,z,h)` has exactly its six mixed words because the old pair `(x,z)` has all four words. With three or more old names, this follows from any old triple containing the pair, since its six mixed words already project onto all four pair words. If exactly two old names are allowed, its roster is empty and all four pair words occur directly.

For a different triple `(u,v,h)`, pin the requested old pair values and the requested bit of `h` to `c`. That word is allowed exactly when some old realization of the pair has `x≠c` or `z≠c`. Testing either operand separately suffices because one differing bit already satisfies the new law.

| Values on the tested pair | Relation to the payer | Consequence |
|---|---|---|
| Mixed | At least one payer name is outside the tested pair | Any outside name can have either bit by the faithful old triple table, allowing both values of `h`. |
| Both equal to `d` | Exactly one payer name is inside the tested pair | The inner name permits `h=1-d`. The outer name can take `1-d` because that makes a mixed old word, permitting `h=d`. |
| Both equal to `d` | Both payer names are outside the tested pair | Either outer name can take `1-d`, permitting `h=d`. A name can take `d` exactly when its triple with the tested pair is unwritten. Thus `h=1-d` fails exactly when both triples are written. |

If both payer names are inside the tested pair, it is the newly written triple already checked. Consequently, for each old pair with both `x,z` as written thirds, the only extra losses are the two complementary mixed words `001/110` in the order `(u,v,h)`. Every other triple has exactly its required words. An old pair can have this effect even when the payer pair is held. Whether the payer pair is held has no role in the logical calculation.

## Exact limits

- An unfaithful old roster stays unfaithful. With old knots `012,013,234`, the old word `001` on `(0,1,4)` is absent because `0=1=0` forces `2=3=1`, which forces `4=0`. The pair `(0,1)` is held and has no common other supporting pair, yet the fresh knot `015` cannot repair the missing old word.
- A held pair is a separate permission requirement. On the faithful roster `012,034`, the unheld payer `(1,3)` gives a faithful logical extension by `135`. A funded write still requires a previously written knot containing that pair.
- Reuse can fail without the shared-pair obstruction. In the same faithful roster, append `123` on held `(1,2)`, reusing `3`. The word `001` on `(1,2,4)` would force `0=3=1`, contrary to `034`.
- A common supporting pair still forces refusal for reuse when it is disjoint from the proposed triple and both supporting laws are retained. The same mixed word is required whether the tested triple is old and written or old and unwritten. The disjointness matters. On the faithful roster `012,013,123`, common pair `(0,1)` supports the held payer `(2,3)`. Reusing `0` in `023` succeeds. Once all four old triples are written, the six complete assignments with exactly two ones supply all six mixed words on every triple. An unqualified extension of the common-pair refusal to reuse would incorrectly rule this out.

The four controls were checked by direct enumeration of complete assignments. The C++ check constructs literal three-name truth tables independently of the argument about available old words. The five-old-name calibration reproduced 261 faithful rosters and all 2,610 fresh pair trials on them, including 1,830 held pairs. It additionally checked all 7,130 held-pair trials on unfaithful old rosters, each of which remained unfaithful. [Direct control tables](controls.json) · [Five-name counts](pilot.json)

## Complete six-name check

After Partial activation at `2b4818203cdb47db3b6312e9c46acb38dae23173`, a prefix of 16,384 old rosters took 0.029 seconds. The complete run checked all 1,048,576 subsets of the 20 possible old knots. The labels are fixed and old distinctions may remain unwritten.

| Parents or extensions | Complete count | Faithful after the write |
|---|---:|---:|
| Faithful old rosters | 8,809 | — |
| Held-pair writes on faithful old rosters | 86,625 | 66,255 |
| Unheld-pair logical extensions on faithful old rosters | 45,510 | 21,360 |
| Held-pair writes on unfaithful old rosters | 14,658,975 | 0 |

For every tested write, the checker evaluated every triple in all 128 possible new assignments. On faithful parents every table matched the exact predicted table, including the complementary mixed losses on each common supporting pair. The held trials total `15 × (2^20 - 2^16)`, as each specified pair is held exactly when at least one of its four containing knots is written. The full run used about 11 MiB peak memory and took 1.73 seconds. This gives an independent finite corroboration of the symbolic proof. [Checker](exhaustive.cpp) · [Timed prefix](width6-prefix.json) · [Complete receipt](width6.json)
