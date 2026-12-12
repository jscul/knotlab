# Delayed recognition from an unordered E8 record

The recognizer reads only unordered knot supports. It reconstructs the possible seed component and the directions outside it, then compares canonical rooted predecessor records. Stops in the seed component and repeated vertices are part of a type. Internal holder numbers are used for iteration. Output selections are named physical supports and are compared after transporting those supports under the tested permutations. The writer separately tests each actual birth by adjoining its eight-name constraint and forgetting the two used names. [Recognizer](recognizer.py) · [Replay](check.py)

## Accepted fork and unresolved decisions

The accepted fixture reaches four single children of one root by its seventeenth knot. Their other makers have type sizes 3, 4, 5 and 6. Two of the types have the same unfolded predecessor sequence. They differ because the size-four record repeats a particular stopping holder and the size-five record has two distinct holders there. The children are written in reverse rank. After the first, second or third child, the recognizer has released no level. At the fourth it selects the two smallest types simultaneously. The next level is pending.

All 24 orders of the four children preserve legality and give exactly the same selection. The replay checks all 16 prospective prefix subsets by exact incremental elimination and compares the resulting relation whenever two orders reach the same subset. Starting the same physical record from the other end of its seven-knot doubled component also preserves legality at every prefix and gives the same selection. Renaming names and shuffling records at the tested checkpoints preserve every released support and side. An added doubled birth in the initial component preserves all earlier types and the released level.

The root’s two remaining names are `49` and `50`. Each was tested against all 71 other available names. Only its mate was offered. Writing the double use consumes both names and preserves the earlier fork. A separate roster with four distinct types fails the side test because the first-ranked other maker is already a stop. It has no extra predecessor level available to the reading.

## Equal types and the three-child symmetry

The tied fixture gives the root three children from three distinct, incomparable other makers. Those makers have identical marked predecessor types. All six permutations of the three branches extend to explicit permutations of the physical names preserving the entire partial roster and the root. The only invariant choice containing at most two of the three children is the empty choice. A fourth equal type produces a terminal tie, and spending the root’s remaining pair leaves that decision in place.

## Physical checks on the retained set

The five retained knots give a 32-name reading with 2,310,094,210 allowed words. Direct elimination from the entire physical roster gives the same relation as imposing just those five knots, before and after the two later births. The full projected relation passes K1–K3. A separate SAT encoding excludes a named word and allows all its single-letter changes. Each of five single physical omissions and each of four splits of the joining input identities frees the same fixed list. All 116 physical names at the final stage admit an individual change at zero. `knotlab` confirms K1–K3 on a three-name slice obtained by fixing the other measured letters to the missing word. [Exact results](results.json)

## Replay

```sh
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/INTRINSIC-FORKS-20261211-001/controls/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/INTRINSIC-FORKS-20261211-001/controls/check.py
```

The [pilot](pilot.json) took 1.04 seconds and peaked at 58,328 KiB. The full run took 2.77 seconds and peaked at 59,568 KiB, under the 512 MiB cap. The accepted release has height zero. The replays are finite chosen histories.
