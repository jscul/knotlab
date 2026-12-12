# Online queue and erased-order controls

The checker draws from the actual eight-name rule and then feeds each written knot to a separate queue reader. The writer accepts an unordered pair only when adjoining its physical constraint and forgetting the two consumed names gives a binding. The seeded tape uses uniform unordered proposals with rejection for refused pairs. The queue reads only the next written knot and its own past. Its threshold is the square root of the number of knots already seen. All recorded touches have side height zero. [Checker](check.py) · [Queue](monitor.py)

## A fork and its finite physical readings

In the 17-knot control, a supplied starting group is monitored from the twelve-knot prefix. The queue accepts the head’s first child, advances the other waiting group while the head waits, then accepts the head’s second child. The retained set has seven knots. Its exact readings grow to 20, 32 and 44 names at the three touches. At each one the full prebirth reading on the two input lists equals the product of their readings. The resulting relation equals the composition with the actual new knot and survives the later writes. The very next physical birth uses both waiting groups. It is legal and causes the queue to restart.

Across all 34 nonempty connected subsets of the seven retained knots, physical elimination and the isolated constraint calculation agree. Each actual reading passes K1–K3 with the later writes present. The replay checks 111 single physical omissions, 77 splits of shared names, and 60 separated pairs of subsets whose joint reading is a product. Every omission or split frees the tested fixed list. The two sibling contributions have disjoint names when their common earlier maker is excluded. All 104 physical names admit individual flips at zero on the finite horizon. `knotlab` confirms a three-name conditional slice of the first joined reading, with allowed words `001`, `010`, `100` and `111`. [Physical checks](subforest.py) · [Results](results.json)

The separate seed-418 tape has 22 knots and one refused proposal. Its observed starts and restarts were six and five. The reader accepted a first child at knots 10, 16 and 21. It reached no second-child event on that tape. The checker reprojects the first accepted join on the complete finite horizon. At the larger label checkpoint it uses the compact incremental projection of the actual physical births. Earlier checkpoints also use raw whole-roster elimination.

## Erasing the writing order

The census takes one representative per legal unordered physical multigraph, retaining parallel-name multiplicities. Within a maker, permutations of available names preserve the current relation and the rule, so testing all maker pairs on these representatives covers every new graph class. Each candidate’s legality is decided by a full physical projection. For every accepted graph, the checker enumerates all vertex orders with two incoming names after the first knot and independently counts the topological orders of the predicted orientations. Every resulting prefix has a binding. Through six knots each prefix set was reprojected directly. At seven knots the checker matches proper prefixes to exact legal graph classes already projected at smaller sizes.

| Knots | Legal unordered classes | Refused candidate classes | Alternative prefix sets checked | Maximum legal orders on one roster |
| --- | --- | --- | --- | --- |
| 1 | 1 | 0 | 1 | 1 |
| 2 | 1 | 0 | 3 | 2 |
| 3 | 2 | 0 | 10 | 4 |
| 4 | 7 | 0 | 52 | 12 |
| 5 | 35 | 0 | 338 | 48 |
| 6 | 247 | 0 | 2,974 | 132 |
| 7 | 2,265 | 79 | 33,689 | 600 |

All observed seed sets equal the initial doubled-link component. Each choice reverses exactly the doubled path from the original seed to the new seed and fixes the other directions. There are respectively 980, 723, 374, 141, 38 and 9 seven-knot graphs with two through seven possible seeds. The sampled reordering of the larger control finds nine seeds and 211,112 legal topological orders by counting the predicted orientations. A greedy witness order from each of the nine seeds contributes 53 distinct prefix sets, all verified by literal projection. Order counts distinguish physical knots within one representative. [Census code](orders.py) · [Census and examples](orders.json)

## Replay

```sh
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/FORKING-READINGS-20261211-001/controls/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/FORKING-READINGS-20261211-001/controls/check.py --orders 7
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/FORKING-READINGS-20261211-001/controls/check.py
```

The [pilot](pilot.json) took 1.58 seconds and peaked at 88,292 KiB. The size-seven census took 22.80 seconds and 103,188 KiB. The complete queue and physical replay took 3.37 seconds and 99,452 KiB. All recorded runs used a 512 MiB cap.
