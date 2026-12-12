# Physical pair classes and the projected reading

The replay verifies the intended pair class at **32 snapshots** across both seven-knot starts, three five-write blocks per start, and both resulting starts. At every snapshot the physical record admits another legal class. A projected-relation symmetry at the seven-knot NO start carries the required pair to an inequivalent physical pair.

## Exact physical replay

The NO start is the one in which the two newest groups cannot meet, and the YES start is the one in which they can. Both were independently reprojected from their unordered physical knot sets. At each actual write, conjoin its eight-place law and forget the two spent names. Check that the resulting relation has K1–K3, including every one-name erasure. This tests all 30 reference writes and the two proposed next writes at the final starts.

The symmetry check takes just the unordered physical name sets. Its graph has one vertex per knot, with multiplicity on each link equal to the number of shared names. Loose names are counted at their holder. A weighted automorphism lifts to the physical names by bijecting each pool of loose names and each pool of names shared by the same two knots. Conversely, any physical automorphism induces exactly such a weighted automorphism. The checker independently enumerates the whole holder group by adjacency backtracking and by NetworkX. It then enumerates the concrete pairs in every class by the name-pool bijections. For legality it tests one representative of each class using the exact two-completion criterion. It also directly projects an off-orbit legal trial at every snapshot.

| Start | First block | Second block | Third block | Next start |
| --- | --- | --- | --- | ---: |
| NO | 15, 15, 24, 15, 1 | 72, 25, 48, 15, 1 | 30, 15, 24, 15, 1 | 72 |
| YES | 72, 25, 48, 15, 1 | 30, 15, 24, 15, 1 | 72, 25, 48, 15, 1 | 30 |

These are the sizes of the required physical pair classes. Only the fifth writes have singletons. The other classes have 15 through 72 pairs. The total number of legal classes at a snapshot ranges from 12 to 60. The two tapes are physically nonisomorphic at every equal size tested.

For all 825 concrete options in the target classes, the checker builds a name bijection carrying the reference pair to that option. Extending it by a bijection of the next six fresh names transports the resulting physical roster. Thus the legal result and the next physical comparison transport to every such choice. Independent shuffling and renaming of the raw input recover the same target classes at all snapshots. These finite checks score each class against the supplied reference write.

At each of the three crossed blocks, the two fresh outputs of the crosses are interchangeable just before the third birth. Taking the indicated input from the other output, and transporting the remaining writes, gives equal complete projections under the corresponding renaming at every intermediate step. A physically legal off-orbit control starts the YES block with a double within the first group. Repeating the common later uses gives another YES at the next start. The crossed prescription gives NO there.

## The relation-level obstruction

At the NO start, interchange the six names `33,…,38` with `21,…,26`. The entire allowed relation on the available names is invariant, by exact equality of the renamed decision diagrams. This sends the required pair `33,34` to `21,22`. The physical automorphism orbit excludes the latter. Both births pass K1–K3. Following all five transported writes gives exactly equal projected allowed relations after each write, and both continuations permit the next cross. The resulting physical rosters are still nonisomorphic. The obstruction concerns recovering the specified physical class from its projection.

The swap of only `33` and `21` fails. In the name order in the receipts, `00100001000000000001100011000011` is possible before the swap and forbidden after it. Direct SAT on the complete physical roster verifies both verdicts.

## Reproduction

Run from the repository root with NetworkX and PySAT in the virtual environment. The one-block pilot took 1.21 seconds and 66,392 KiB peak RSS. The full run took 4.56 seconds and 83,284 KiB under a 512 MiB address-space cap.

```bash
/usr/bin/time -f 'pilot %e s %M KiB' timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/CHOOSING-PARTNERS-20261212-001/replay/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/CHOOSING-PARTNERS-20261212-001/replay/check.py
```

[Complete pair classes, physical rosters and literal controls](results.json)
