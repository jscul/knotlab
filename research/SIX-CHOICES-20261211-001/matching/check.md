# The common cross reveals the interior matching

Every tested chain has a complete offer list before the common cross. After that write, its offers on the old interior names are exactly the pairs made together in the chain. This held for every matching on the fixed sets of up to eight interior names and for a larger control with twelve. [Frozen comparison](../instrument.md) · [Exact results](results.json)

## Same names and same write

I fixed both end quartets and named the interior set in advance. Each middle knot leaves two available names. I assigned a given matching to those pairs, then used one fixed name from each end for the common cross. The end names, the fresh quartet and the most recent physical knot before the cross are identical across all histories of a given size. The prior complete menu therefore has exactly the same named pairs in every case. After the cross, every pair among the ten surviving end and fresh names is offered. No old interior name can meet any of those ten. Each old interior name can meet just its own mate. [Named histories and menus](results.json)

| Interior pairs | Matchings checked | Distinct menus on those names after the cross | Missing words before | Missing words after |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1 of 1 | 1 | 96 | 252 |
| 1 | 1 of 1 | 1 | 264 | 504 |
| 2 | 3 of 3 | 3 | 672 | 1,008 |
| 3 | 15 of 15 | 15 | 1,632 | 2,016 |
| 4 | 105 of 105 | 105 | 3,840 | 4,032 |
| 6 | 1 example | 1 | 19,968 | 16,128 |

For instance, on the four fixed old interior names 8 through 11, all three possible matchings start with the same 66 offers. Each history ends in the same knot `(104,105,4,5,6,7)` before the same new knot `(0,4,12,13,14,15)`. Afterwards the respective interior menus are `{(8,9),(10,11)}`, `{(8,10),(9,11)}`, and `{(8,11),(9,10)}`. The larger control has 22 observed names after the cross and recovers its six pairs. In the physical input record itself, those pairs are already readable by co-occurrence in the middle knots. These comparisons concern the information carried by the named offer list and the same write. [Results](results.json) · [Information bound and its scope](../memory.md)

## Literal checks

I computed the projections from the physical knots by assigning the weights of the hidden names with each fixed incidence. This calculation is exact because the primitive tests only weight and every possible weight of a set of names with identical incidences has a realizing assignment. I compared the complete projected word sets with the proposed description, then tested each pair by searching the missing words for a joint flip of its two letters. I separately enumerated literal SAT projections with the shared names kept as individual variables for every matching through two pairs and one three-pair example. I also checked all 50 representative physical trials before and after the cross for the examples through two pairs. They agree with the offer lists, including refusals. The renamed examples through four pairs permuted the old interior labels and reordered the physical knots. Both full word sets and offer lists transported exactly. [Checker](check.py) · [Signed tables and trial results](results.json)

The representative omission checks held the observed names fixed and removed each physical knot separately before and after the cross at sizes zero through four. All 45 omissions freed every word. The canonical checker agreed with the literal eight-name projection after the first double use and the ten-name projection after the cross at size zero. Forgetting one of those ten names gave all 512 words. These controls test necessity for the fixed projected table. They leave the separate question of how a deletion changes available names and later offers. [Omissions and canonical results](results.json)

The first pilot took 4.28 seconds under a 384 MiB address-space cap. The additional canonical check on the ten-name projection took 6.31 seconds under the same cap. The full replay took 17.76 seconds and peaked at 100,744 KiB. It covers the five fixed label sets displayed above, followed by a single larger matching. [Reproduction code](check.py)

```sh
prlimit --as=402653184 .venv/bin/python -B research/SIX-CHOICES-20261211-001/matching/check.py --pilot
prlimit --as=402653184 .venv/bin/python -B research/SIX-CHOICES-20261211-001/matching/check.py > research/SIX-CHOICES-20261211-001/matching/results.json
```
