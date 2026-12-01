# The sampled signs and the earlier paired births

All **24 histories** with a sign on the scheduled reads contain two strict
triples sharing one block, with the other four blocks disjoint. **None contains
the earlier 18-law pattern**, even as a subset of the final raw laws with
arbitrary renaming.

| Weighting | Histories | Positive stage appearances | Sign pairs | Participating triple appearances | Block and single-law comparisons |
| --- | ---: | ---: | ---: | ---: | ---: |
| Uniform per eligible take | 8 | 13 | 139 | 131 | 10,295 |
| By the number of routes to the eligible distinction | 16 | 27 | 930 | 549 | 22,330 |

The lower reader supplied the named strict-roster candidates. A separate check
rebuilt the sign pairs from those names, recovered each stage from the recorded
takes using the growth engine, and tested all 1,069 pairs on their actual raw
laws. For each of the eight majority words it tries every way to give two raw
members of each block the required value. Exactly the six unequal words have an
allowed extension on each participating triple. For every block and single law
it finds two allowed states that agree on the law and give opposite majorities.
One occurrence is counted per stage, including when a history retains a sign
across reads. [Raw-state checks](pattern_verify.json)

A literal enumeration checked one pair on the round-twelve stage from five-knot
census entry 1935 under route weighting, draw 3. Of 2,097,152 raw assignments,
10,064 satisfy all 17 laws. The two triples realize the six unequal words with
multiplicities (1,853, 1,785, 1,394, 1,394, 1,785, 1,853) and
(586, 2,202, 2,244, 2,244, 2,202, 586), respectively. Each of the five blocks
can change its majority at a fixed assignment of each of the 17 laws. [Named pair and counts](pattern_verify.json)

## How much of the paired pattern occurs

The [earlier paired-law result](../../ONE-BLOCK-20261201-001/referee-R1/pattern.md)
starts from laws (a,b,c) and (b,u₀,v₀). At level one it adds (a,u₀,u₁) and
(a,v₀,v₁). At each level t≥2 the next laws are (uₜ₋₁,vₜ₋₂,uₜ) and
(vₜ₋₁,uₜ₋₂,vₜ). All names are distinct. The isolated pattern first supplies a
sign at level eight.

The search starts from every assignment of roles on every two three-place laws
sharing one name. It extends a partial assignment by looking up all raw
three-place laws containing the required pair and preserving distinctness of
every new name. Ordering u₀ and v₀ removes the symmetry of exchanging both
arms. The search allows other stage laws and imposes no birth-order condition.
Every earlier stage is a prefix of the final law list, verified in each history.

Every one of the 24 final stages contains the four laws through level one.
**Zero contain the six laws through level two.** An independent search using a
generic injective matching calculation on law membership gives the same 24 and
zero. Requiring the two beginning laws to belong to the start and each
subsequent offshoot to have its specified parent, loose distinction, shared
take and fresh distinction leaves three histories with level one. Thirteen
more have just the beginning on their start, and eight have no matching pair
of start laws. [All named prefixes](pattern_search.json) · [Independent matching check](pattern_match.json)

The 18-law newest-choice control on five-knot census entry 1598 is detected
under renaming, reordering and inclusion in a larger stage. All eight original
signs pass directly on the isolated control and its whole grown stage.
Deleting one interior law from the isolated control retains every raw name and
loses all eight signs. A one-take departure on five-knot census entry 1248
shows why the probability of the whole newest-choice history cannot answer
the subset question. In round five it takes distinction 13 where the newest
eligible distinction is 18. All 18 paired laws still occur with their original
births in round eight, and all eight displayed signs pass on the stage. [Named laws, birth records and controls](pattern_verify.json)

## When the signs first occur

The scheduled reads were rounds 4, 6, 8, 10 and 12. They first detect the sign
at rounds 6, 8, 10 and 12 on 5, 3, 2 and 14 of the 24 draws. Reading all 145
previously unmeasured stages before those detections changes **nine** first
rounds. Of these stages, 129 had the 15 raw distinctions a sign requires. Nine
stages carry 54 sign pairs. Each new positive stage has a named pair checked
again by testing raw assignments. [Per-history onsets and named pairs](pattern_early.json)

| First round in the full history | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Histories among these 24 | 2 | 3 | 2 | 1 | 1 | 1 | 4 | 10 |

On the same 21 census starts, 161 other draws had at least one scheduled read
and zero signs on every reached scheduled read. Of these, 152 reached an odd
round from 5 through 11. All **545** such stage appearances were read in fixed
order. **None** had a sign. The first unrestricted attempt reached the memory
cap on a 56-distinction stage. After the lower reader reduced its memory use, the
same stage completed and the unrestricted check finished with no omitted stages
in 243 CPU seconds at 246 MB peak. The other 979 census starts and additional
unmeasured rounds of these comparison draws were outside this check.
[Coverage and stage counts](pattern_odd.json)

## Reproduction

Run the lower-reader and replay setup described in this review first. The
candidate file below is the fresh 40-stage roster inventory.

```sh
folder=research/EVERY-TAKE-20261201-001/referee-R1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 1572864
.venv/bin/python -B "$folder/pattern_search.py" --output "$folder/pattern_search.json"
.venv/bin/python -B "$folder/pattern_match_control.py" --output "$folder/pattern_match.json"
.venv/bin/python -B "$folder/pattern_verify.py" "$folder/recount_weighted_signs.jsonl.gz" --output "$folder/pattern_verify.json"
.venv/bin/python -B "$folder/pattern_early.py" --output "$folder/pattern_early.json"
.venv/bin/python -B "$folder/pattern_odd.py" --max-distinctions 127 --output "$folder/pattern_odd.json"
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf 'a b c; ~a ~b ~c' --loops a b --contact c --json
```

Each component first ran on a small part with the same process, memory and
thread settings. The archived pilot counts and timings sit beside the complete
counts. The last command checks the canonical six-word relation onto which each
verified majority triple projects.
