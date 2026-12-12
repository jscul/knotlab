# Exact recovery after one interruption

All **23 legal interruption classes** recover a refusal followed by a meeting under the supplied preference. There are 51 branches when every choice of fresh holders for a preparatory merge is covered. The meeting occurs after 8, 9 or 10 further births. The exact replay checks the independently implemented reader on the unordered physical knots at every one of its 510 decisions and comparison readings.

## The interruption census

The replay begins with the seven-knot YES preparation, then crosses `F,G` twice to make `U,V`. The resulting nine-knot record has 40 available names. Its automorphisms fix the holders `F,G` and preserve the pair of opening outputs as a set. The checker enumerates the group twice on the weighted holder graph, using the number of shared names as each link's multiplicity. It then lifts each holder map to explicit permutations of once-used names and of parallel shared names.

| Result of proposing one more birth | Pair classes | Concrete pairs |
| --- | ---: | ---: |
| Legal | 23 | 576 |
| Full projected reading after the attempt | 6 | 204 |

The six refused classes are exactly the crosses from the six-name group `A` to the other 34 available names. Every class has the same exact verdict on all its pairs, checked by the missing-word cofactor test. Its representative was also checked by conjoining the new physical relation and forgetting the two spent names. Every concrete pair was transported from its representative by a physical renaming. Both orders of the opening crosses were replayed on the same named physical rows. In the `F,G` interruption class, all six orders of the three physically interchangeable outputs also yield the same final projection and pass K1–K3 at every prefix.

## Recovery choices and actual results

The reference writer takes `F` as the maker to finish, switching to `G` after an interruption that spends two `F` names. The eligible fresh holders are the still-wholly-available outputs among `U,V,H`, with `H` excluded after the doubles on `A` or `Y`. Whenever at least two remain, the checker branches on **every** pair of eligible holders. A cross reduces their number by one. It then crosses the chosen maker with the sole eligible holder and each new output in turn, until that maker has a final pair. Spending that pair makes `T`, immediately after the last cross output `R`. The next five births start by using one pair from each of `R,T` and end in the second comparison.

| Branches | First refusal at size | Later meeting at size | Further births after interruption |
| ---: | ---: | ---: | ---: |
| 2 | 13 | 18 | 8 |
| 19 | 14 | 19 | 9 |
| 30 | 15 | 20 | 10 |

The reader receives only the unordered knots and shared-name identities. Reference roles above are used independently to score its outputs. Its offer sets and its comparison classes agree at every tested snapshot after reversing the row order and after independent renaming and shuffling. At each branch step all eligible concrete name pairs are checked against the physical law. All 8,763 offered pairs have explicit name transports from their holder-pair representatives. Each distinct choice of holders is replayed, and every actual prefix passes K1–K3.

The checker tests all 36 crosses at each of the 51 refusals and both final comparison candidates on every branch, giving 5,508 pair tests. It also directly projects one of those attempted births at every comparison. Each first group `R` has a verified missing exterior word in which its own six names have odd weight. At the final comparison the two cross outputs have the same physical parents and are exchanged by an actual automorphism. Reversing the two literal cross writes while retaining their name sets gives the identical final reading. In each order the last pair is successive with one representative of the same comparison class.

The checked parent lists put `R` below both real opening outputs, including every possible choice of the two opening roles when `H` was a third `F,G` cross. Both first comparison groups supply their own double in the continuation. The two terminal candidate pairs descend from the `R` side of the first comparison. The interruption output itself is an ancestor of `R` and the terminal candidates in this preference except in the doubles on `A` and `Y`. The results retain the actual ancestry for each branch.

## Reproduction

Run from the repository root using the project's Python environment. The four-class pilot uses the `F,G` cross and the doubles on `F` and `A`, together with the `U,V` cross. It took 6.19 seconds and 116,860 KiB peak RSS. The full replay took 30.82 seconds and 117,716 KiB peak RSS under a 512 MiB address-space cap.

```bash
/usr/bin/time -f 'pilot %e s %M KiB' timeout 100s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/RHYTHM-RECOVERY-20261212-001/replay/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 100s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/RHYTHM-RECOVERY-20261212-001/replay/check.py
```

[Exact census, physical ancestry and replay receipts](results.json) · [Independently implemented preference](../selection/read.py)
