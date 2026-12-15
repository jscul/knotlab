# Group counts and the chance of separation

The bank contains four histories after each birth from 6 through 18. Each history combines two choices. A pays two pairs within the original six. B pays one such pair and then spends another original name with one issued by that payment. All 52 stages and all 1,326 unordered comparisons were checked. Of those comparisons, 1,248 start at different population sizes and 78 share a birth count. [Saved bank](../../CHANGING-ODDS-20261214-001/causes/prefixes.json)

Separation means that two surviving names could meet before the draw and lose that offer afterward. A draw scores once. With N eligible names and a paying part of size s, each unordered pair has weight 2/[N(s−1)]. Every competing draw enters its whole weight, including those leaving all old survivors together. The 1,589 representative draws account for 34,168 legal named pairs, including the 15,911 separating draws in the unweighted count across stages. The recorded probabilities use the stated weights at each individual stage.

| What the matching preserves | Stages with a match | Stages without a match | Matched pairs | Same chance | Different chance | Unresolved relation comparisons |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Complete current permissions | 30 | 22 | 23 | 18 | 5 | 0 |
| Permissions and physical issuing groups | 26 | 26 | 13 | 13 | 0 | 0 |
| Permissions and operational mixed groups | 26 | 26 | 13 | 13 | 0 | 0 |
| Permissions and both groupings under one map | 26 | 26 | 13 | 13 | 0 | 0 |

In each of the five discrepancies, the stages have just paid the seventh birth and all 630 pairs on 36 names can meet. The separation chances are 4/5 in AA, 163/210 in AB and BA, and 473/630 in BB. At birth six the four menus are likewise complete and the chances are all zero. Five comparisons there nonetheless give different relations. At that cut the primitive missing-word counts are 1,302,873,984 in AA, 1,273,847,040 in AB and BA, and 1,245,456,000 in BB. The word count also differs in all five birth-seven discrepancies. It is invariant under renaming.

All 13 matches that retain either grouping are AB and BA at the same birth. They all admit the same bijection for both groupings. On full physical names exchange 1–2 with 3–4, exchange 9–14 with 15–20, exchange 21–32 with 33–44, and fix the other names. At every cut the map sends each set of physical knot places to the corresponding set, including the seed. It sends the available distinctions to the available distinctions and the hidden ones to the hidden ones. The primitive rule is symmetric in its places, so renaming preserves every full assignment and commutes with forgetting the hidden names. Thus these 13 matches preserve the complete allowed relation and every further law-defined draw under the renamed weighting. The same live-name map carries every part, physical issuing group and operational mixed group, thereby preserving their intersections. [All explicit maps and stage counts](results.json)

## Checks and limits

The physical issuing groups are the unused names from each issuing knot, including the seed. In the operational grouping an explicit name is a singleton and a mixed group comes from the fixed factored representation at that cut. Across the bank each issuing group lies in one part, and each operational group lies in one issuing group. Therefore sorting the lists of operational group sizes inside each physical issuing group, within each part, is exact for simultaneous matching on this bank. The checker verifies both containment properties and tests the actual bijections on the sets of names. It attaches no uniqueness claim to the operational representation.

The checker replayed each tape, compared the named parts from the physical-incidence and two incremental calculations, and checked each representative successor. Permuting unused names from one issuing knot fixes all earlier payments and preserves the legal event and its weight. Its representative multiplicity accounts for all named draws in that class. The recomputed probabilities and pair counts agree with the saved bank at all 52 stages. A primitive Boolean decision diagram independently counted missing words from the actual knots. The knot-scope correspondence certifies the copies directly.

The birth-seven pilot took 0.13 seconds for 140 representative draws. The complete run took 0.66 seconds and 50,468 KiB peak memory under a 1 GiB cap. Reproduce from the repository root using a fresh destination. [Reproducer](match.py)

```sh
ulimit -v 1048576
python3 -B research/RENEWED-USE-20261214-001/counts/match.py --output /tmp/renewed-use-matching.json
```

The five different chances settle insufficiency of current permissions for the observed event. The finer comparisons are exhausted in this bank and contain only complete copies. A reachable pair of different relations with matching groups would reopen the finer test. Its next-draw probability comparison remains open beyond these stages.
