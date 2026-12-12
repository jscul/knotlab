# Physical tests of the compressed six-name rule

The proposed description matched the exact physical projection after every selected write. The main replay compared all 9,443 pair verdicts at its recorded checkpoints. The larger replay compared 17,843 and reached 51 physical knots, 106 available names, and a continuing family of 44 names before the last cross. Full missing words recovered the continuing family in every checked record. Two pairs of histories had the same menu and different successors under the same physical choice. [Frozen instrument](../instrument.md) · [Main results](results.json) · [Larger results](stress.json)

## Two equal-menu examples

| Same menu before the write | Shared write | Probe after the write | Physical result |
| --- | --- | --- | --- |
| 43 offers with two different matchings of the same outside six names | `(2,3)` | `(4,9)` | Accepted after shortening one triple, refused after splitting both triples |
| 42 offers with two six-name cliques and their active roles exchanged | `(18,31)` | `(22,35)` | Accepted when the common write spent a pair in the continuing family, refused when it spent an outside pair |

In the first example all ten partitions of the same outside names into two triples predict the same current menu. Exactly one matching gave the complete missing-word set in the original physical record. A relabeling within the six names realized the alternate matching with the same menu. The common write left an outside paired set of sizes one and three in one history and two independent pairs in the other. The next literal trial omitted 6,048 words in the first history and zero in the second. An independent SAT projection checked all 16,384 words at the starting stage for this example and found 1,512 missing. Separately omitting each of its five physical knots restored every word. [Named collision and SAT control](results.json)

In the second example the two six-name cliques had possible totals `{2,4}` and `{3}` in missing words. Swapping their names in a copy of the physical history preserved the menu and exchanged those totals. The shared write left different menus, with 55 and 39 offers. The subsequent probe gave 163,296 missing words in one trial and zero in the other. [Named collision and weight readings](results.json)

## What the words recover

The checker finds the active clique by asking which clique ever departs from half in the physically projected missing words. It then tests which transpositions preserve the full missing relation. These symmetry classes recovered the even active parts and the individual odd groups, with an active pair of singleton groups equivalent to an even pair. In an outside six-name clique, the symmetry classes recovered the two triples. An outside pair of sizes one and three was equivalent to an ordinary even four. That replacement gave the same physical reading after each of its six possible internal choices. Replacing an active pair of sizes one and three with an even four changed the words, and the checker retained an explicit difference. [Compressed rule](model.py) · [Physical comparison](check.py) · [Recorded differences](results.json)

## Simultaneous independent cases and long continuations

Two earlier paired sets of sizes three and three coexisted outside a later paired set of the same sizes in the continuing family. A literal cross between the two outside sets, and a cross from one of them to the active set, both allowed all words and were refused. The replay actually shortened one triple of the earlier outside set and split both triples of the later outside set. From the same setup it separately wrote a cross between the groups of the active pair. The continuing history instead shortened an active triple and then used a name from the other triple in a cross. All resulting descriptions agreed exactly with the physical projections. [Named setup and results](results.json)

The larger order interleaved 18 prolongations of an active group with 18 of an outside group. The early active name `51` could meet the late active name `191` and could not meet the late outside name `195`. The actual accepted write renewed the family on eight names and revoked the formerly legal pair `(55,183)`, whose names now belonged to different outside sets. A later write within one of those outside sets kept it separate from the continuing family. The first, middle, and last knot at the long comparison were individually omitted and every observed word extended in each case. [Larger results](stress.json)

## Additional input trials

Three-input and four-input trials on a copy, touching one or both triples of the same outside set, also gave every word. A three-input trial on the six-name seed gave 18 missing words and passed K1–K3. These were comparison trials outside the fixed growth law. For three or more proposed inputs to the same primitive, any fixed fresh word permits input words from at least two different weight classes. On a nonempty subset of inputs drawn from an outside set, the average number of ones differs between those classes. Consequently the allowed input words cannot all have the one weight required to complete a missing word of that outside set. At least one of them extends the old reading. This uses a factor of the missing-word description. The allowed relation is the complement of the full product condition. [Literal comparison trials](results.json)

## Reproduction

The physical reader conjoins the literal six-name rule for each knot and eliminates every name outside the observed set. It recomputes the checkpoints from unordered knots. A separate calculation applies the proposed updates to the compressed missing words. Each trial then checks the resulting actual projection. The replay covers selected schedules rather than the full set of reachable histories. [Physical elimination in the closed predecessor](../../LIVE-READING-20261211-001/replay/diagram.py) · [Checker](check.py)

The pilot took 0.315 s and peaked at 42,976 KiB. The ten-step main replay took 0.918 s and peaked at 88,352 KiB. The eighteen-step replay took 2.360 s and peaked at 141,312 KiB. Each run used a 512 MiB address-space cap. [Pilot](pilot.json) · [Main results](results.json) · [Larger results](stress.json)

```sh
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/SIX-CHOICES-20261211-001/replay/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/SIX-CHOICES-20261211-001/replay/check.py
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/SIX-CHOICES-20261211-001/replay/check.py --stress
```
