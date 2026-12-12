# Exact interruption and recovery replay

The reader reaches a refusal and then a meeting from the untouched seven-knot preparation and after every legal one-birth interruption at each of the five slots. The untouched path reaches the later meeting at size 22, after 15 births. Every checked interrupted assignment stays within the same bound. The reader receives only the unordered physical knots and which names they share.

## The five interruption censuses

The replay first reconstructs the affirmative seven-knot start. It checks the five ordinary next-pair classes against their full physical automorphism orbits. At each prefix it enumerates the holder automorphisms in two ways, retaining the multiplicity of every shared pair of holders. Permutations of once-used names then give every concrete pair of each class. For each class it tests all such pairs using the exact two-completion criterion and directly conjoins the new eight-place relation on its representative.

| Ordinary choice interrupted | Knots before interruption | Legal pair classes | Illegal pair classes | Legal concrete pairs | Illegal concrete pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| First | 7 | 16 | 0 | 496 | 0 |
| Second | 8 | 22 | 6 | 450 | 180 |
| Third | 9 | 23 | 6 | 576 | 204 |
| Fourth | 10 | 37 | 8 | 718 | 228 |
| Fifth | 11 | 31 | 15 | 796 | 332 |

Exactly one legal class in each slot yields the next ordinary physical prefix. Full weighted graph isomorphism checks this even when an extra birth uses different actual numbers. The recorded ordinary run therefore represents the untouched history and the five mimic histories, with the role of extra output assigned separately for each check. The other 124 legal classes enter the recovery comparison directly.

The earlier comparison after the ordinary fifth write does have all 36 pairs refused. If that fifth write was the extra birth, one of those two groups was made by the extra birth itself. The later refusal passes the strict chronology test for that same physical preparation.

After the first opening, all 30 remaining pairs between `F` and the unused spare double of `S` are refused. A literal trial on `21,34` has a full allowed projection. The unused spare's six also have even weight in every missing word at that cut. This prevents two opening outputs on different original spare holders.

## Independent recovery checks

The reference writer branches on every distinct eligible choice of holders. For an exact ordinary fifth prefix it first crosses the unused opening output with either of the two tail outputs, so the new carrier descends from both openings. Other starting paths use the already written initializing double where applicable, merge two fresh members of an ambiguous three-opening set, or choose a qualified wholly fresh carrier. There are 241 off-prefix holder-choice paths, seven of which use the extra birth itself as the initializing double. There are two physical paths after the ordinary fifth choice, each covering all six assignments of the untouched or mimic history.

From a carrier, the replay uses its double `D` and four consecutive crosses from `D`, each using the latest intervening output. It then spends the last pair of `D`. The last cross output `R` and this double output `T` give the refusal. The legal continuation doubles `T` once, then doubles `R` twice. The two last outputs give the meeting. Each has `R` as an actual parent, and `T` supplied both names to its own intervening double.

Every actual prefix is projected by conjoining the eight-place physical relation and forgetting the two spent names. The exact missing-word parity gives all one-name erasures, and the zero assignment establishes coexistence. Every step remains constrained. All 36 pairs are tested at each report, for 17,496 cross-pair tests. At the second report the two fresh outputs are physical twins. They can be exchanged by a holder symmetry, and reversing these two literal writes while keeping their name sets gives the same exact projected relation.

At all 2,316 snapshots, a direct role calculation agrees with the reader's offers and comparisons. Reversing the roster order and consistently renaming and shuffling its input preserve the answer. The reference choices are used for scoring and never passed to the reader. Each eligible holder choice is replayed. The 36,236 concrete pair options in those choices follow by permutations of the available names of their respective holders. The result records independently verified physical parent sets and ancestry for every branch.

## Birth order and ancestry

The first and second reports both concern successive, wholly available new sixes. All four groups descend through actual uses of names from `F`. Both groups at each report are newer than the extra output under every tested compatible assignment. Whenever an ordinary opening exists, the refusal has a group descended from an actual opening. The ordinary continuation collects both opening lineages before choosing its carrier, covering the case where either apparent opening was the extra birth. The three-opening cases test every designation of the extra output.

The untouched trial uses 15 births. The five mimic assignments use 14, 13, 12, 11 and 10 further births respectively. Off-prefix cases take 8 through 10 further births in their executed orders. The additional count is at most 13 when an interchange of opening roles assigns the extra birth an earlier place. For example, a double on `Y` before the first opening lets both reports descend from `F` with neither original spare double in their ancestry. This specifies the limit of the supplied rule's guarantee about a second original group.

## Reproduction

The pilot replays the ordinary path, enumerates every interruption class, and replays an off-prefix case in each slot. It took 1.65 seconds and 64,888 KiB peak RSS. The full check runs every legal class and eligible holder choice under a 1 GiB cap. It took 16.31 seconds and 65,264 KiB peak RSS. Run from the repository root with NetworkX and PySAT installed in the project environment.

```bash
/usr/bin/time -f 'pilot %e s %M KiB' timeout 100s prlimit --as=1073741824 -- env PYTHONPATH=tools .venv/bin/python -B research/UNANNOUNCED-BIRTH-20261212-001/replay/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 110s prlimit --as=1073741824 -- env PYTHONPATH=tools .venv/bin/python -B research/UNANNOUNCED-BIRTH-20261212-001/replay/check.py
```

[Exact census and recovery receipts](results.json) · [Independent reader](../selection/read.py)
