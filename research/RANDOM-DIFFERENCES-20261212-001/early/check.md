# Exact probabilities for the first four births

The matched preparations use two crosses (XY) or two doubles (XX) on the same four earlier distinctions. In each preparation the seven physical knots stay in the projection. Only the last six, `39` through `44`, and their descendants can supply a draw. XY supplies the legal pairs for both weightings, and XX receives the same names.

## Enumeration

The [checker](check.py) tests every internal pair before each counted draw in both whole projected relations. At these cuts all internal names are eligible, the menus are disjoint and complete, and every XY offer is an XX offer. Each visited write adds the actual eight-place relation and forgets the two used names. The projected relation is constrained, its missing words lie in one parity class, and the all-zero word is allowed. A single parity class of missing words certifies K2 because a one-name erasure has two retained completions of opposite parity. The initial relations and the specified split were also checked by projecting the unordered physical rosters afresh.

Every pair of supplying knots has one representative write. Permuting the available names within either supplier gives all its other named writes and preserves the physical relations in both preparations. It fixes every name already used as an input. The multiplicity of the representative is the number of its named pairs, including the binomial count for two names from the same knot. If the chosen names have degrees $d_i,d_j$, a named unordered pair has weight $(1/d_i+1/d_j)/N$ under uniform first name, where $N$ counts eligible names. Under uniform pairs its weight is $1/M$, where $M$ counts legal pairs. Summing multiplicity times weight at every cut and summing path weights at every depth gave exactly one under each weighting.

| Internal births | Representative prefixes | Named prefixes |
| --- | ---: | ---: |
| 0 | 1 | 1 |
| 1 | 1 | 15 |
| 2 | 3 | 675 |
| 3 | 18 | 61,425 |
| 4 | 155 | 8,680,905 |

All 36 cross pairs on the last two intact sixes are tested for each comparison. A report has 0 offers in XY and 36 in XX. For each report the checker tests all four input crosses immediately before the two births and all twelve crosses between the first fresh six and the second input pair at the intermediate cut.

| Event | Representative prefixes | Named prefixes | Uniform first name | Uniform pairs |
| --- | ---: | ---: | ---: | ---: |
| New report at birth 3, split at its second birth | 2 | 2,160 | $16/455$ | $16/455$ |
| New report at birth 4, split at its first birth | 10 | 118,800 | $16/315$ | $6800/297297$ |
| New report at birth 4, split at its second birth | 10 | 149,040 | $368/23205$ | $368/23205$ |
| At least one new report by birth 4 | 26 | 355,320 | $5864/69615$ | $1423064/25270245$ |
| Reports at 3 and 4 sharing the output of birth 3 | 6 | 87,480 | $8/455$ | $8/455$ |

There are zero reports by birth 2, zero splits at the first birth of a comparison reported at birth 3, and zero inherited or disjoint reports through birth 4. For the two birth-3 families, first double the original six to make a second six. Then either cross the original remainder with that second six and double the original three, or double the original remainder and cross its last two with the second six. Their respective probabilities are $(24/45)(3/91)$ and $(6/45)(12/91)$, each $8/455$. The menus before these draws are complete on 10 and 14 names, so the weightings agree.

## Selected physical controls

- **Specified split.** Write `(39,40)`, `(41,45)`, `(42,51)`. XY then has menus of sizes 2 and 16; XX has a single menu of size 18. The next pair `(43,44)` has conditional probability $2/18=1/9$ under uniform first name and $1/(1+\binom{16}{2})=1/121$ under uniform pairs. The resulting report has four input crosses in XY before its two births and zero of twelve at the intermediate cut. The deliberately wrong test that uses the intermediate cut to decide whether the division was new calls this report inherited.
- **Inherited report.** Write `(39,40)`, `(41,45)`, `(42,43)`, `(51,52)`, `(57,58)`. Births 2 and 3 give a new report. Births 4 and 5 give an inherited report with zero of four input crosses in XY before both writes. Both reports give 0 versus 36.
- **Change between untouched suppliers.** The three writes `(39,40)`, `(41,42)`, `(45,46)` leave `(43,57)` offered in both preparations. Then `(47,51)` spends no name from either supplier of `(43,57)` yet removes that offer in XY. Writing `(43,44)` completes a new report. The four input crosses existed before `(47,51)` and the split is at that first birth.
- **Two old settings.** Independently tested all 64 original words under each complete exterior in each preparation using the physical knot clauses. The common even exterior leaves the same 30 missing words in each and equal full conditioned relations through all four specified writes. A second exterior gives no missing words in XY and 32 odd missing words in XX. With the first setting the final reported cross counts are 0 versus 0, and with the second they are 0 versus 36. `knotlab` checked K1–K3 for the three constrained six-name readings.
- **Pairings of four.** With names `41,42,43,45` after the first double, all six pairs were offered. All three ways to pair the four, in either order, yield a new report split at the second birth. A later example has names `42,43,48,49` after writes `(39,40)`, `(41,45)`, `(46,51)`, `(47,52)`. Again all six pairs are offered at the initial cut. The two doubles can be taken in either order. In all four orders of the crossed pairings the second write has a free projected relation in both preparations. Thus the four-input menu test concerns the cut before both writes; sequential legality must still be checked.

## Reproduction and scope

Run from the repository root. The pilot enumerated through three births in 0.39 seconds at 64,628 KiB peak RSS. The full run took 2.06 seconds at 65,188 KiB peak RSS with the same 512 MiB address-space cap. The [results](results.json) include concrete report names, multiplicities and rational weights for every reporting prefix.

```bash
checker=research/RANDOM-DIFFERENCES-20261212-001/early/check.py
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" --pilot > /dev/null
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" > "${checker%/*}/results.json"
```

The census ends at four births. The later prefixes are individual controls with no sampling weight. Recurrence under either draw needs a separate argument.
