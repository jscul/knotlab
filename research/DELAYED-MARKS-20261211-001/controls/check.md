# A four-child fork and two deadlines

A 19-knot physical record separates the two- and three-use deadlines for the ranked fork. Its supplying maker and all four co-parents lie outside the initial doubled component and are pairwise incomparable by descent. The earlier unordered reader retains the two lowest predecessor types at the fourth single use. A hypothetical mark due after at most two further single uses propagates to four exchangeable children through legal replacements.

## The ranked record

The replay modifies the [earlier accepted fork](../../INTRINSIC-FORKS-20261211-001/controls/check.md) so that the fourth co-parent comes from a separate predecessor sequence. In the 15-knot preparation every one of the five makers still has its six fresh names. Their exact physical rows and the four input pairs are in the [results](results.json). The four co-parent types have sizes three, four, five and six. Chronological ancestry confirms incomparability independently of the unordered type computation. Here the designated root is the supplying maker itself.

Write the four original children in any order. All 24 orders are legal. The reader releases no level on any of the fifteen proper subsets. On the full fork it retains the children of types three and four, including their sides. Of the retained children across all the orders, twelve are born first and wait exactly three further single uses. At the full fork, the only remaining names of the supplying maker are `49,50`. At either name, the replay tests all 79 possible partners and finds only its mate offered. Spending the remaining pair on one double leaves the selection unchanged.

## Exchanging the late child

Assume one of the original four children is marked. Present the same physical record with that child first and the sibling to be replaced last. Both orders for the middle two siblings are tested. The deadline of two further single uses forces the hypothesis into the prefix containing the first three. Extend that prefix with a child taking a name from the supplying maker and a spare name from the originally marked child’s co-parent. It exchanges with the first child under a permutation of the actual names. The permutation fixes the supplying maker, the co-parent and the whole earlier record. Persistence and equivariance therefore force a matching mark.

Repeat, keeping the original marked child first and a still distinct sibling last. This gives successively two, three and four exchangeable children. The third exceeds a cap of two, and the fourth exceeds a cap of three. The script checks all four choices of hypothetical initial mark and all six orders of replacing its other siblings. Across the distinct replacements it verifies 928 physical additions between prefix subsets of 29 completed records, covering 696 legal orders. The 144 deadline comparisons include both orders of the middle siblings at each replacement. It verifies 192 explicit permutations of the exchangeable children across the new records by transporting the actual shared and loose names. These tests check the implications of a hypothetical mark. The earlier ranking rule itself releases no selection on the four-clone tie.

## Delay supplied elsewhere

The available pair `25,26` already factors exactly as \(\{01,10\}\) in the missing relation of the preparation and survives every subset of the original fork. This is verified by projecting the missing relation away from the pair and intersecting the result with these two mixed words. The spare pair `19,20` passes the same test after any first fork birth, while it is still coupled on the preparation. The filler uses `25,26`.

At each length a second replay places all the unrelated births immediately after the first child. It appends either its three original siblings or three exchangeable copies from that very same prefix. The complete physical projections agree with postponing all the unrelated births in either case. All 24 permutations fix every name used by the intervening births.

Starting after the first three children, spend the filler pair and then continue using the first two fresh names of the last filler birth. The runs delay the fourth fork use by 0, 2, 6 and 12 births. In each run the physical record after that use has the same projected relation as the order putting the filler after all four fork births. The alternate fourth child and the full four-clone completion remain legal with this filler. The clone permutations fix all names in the filler. The prefix ending at the first child’s birth is identical at every tested waiting length.

For an arbitrary positive filler length, fix a missing word of the untouched factor. The old constraints then require an equal entering pair for the filler. Prescribe a mixed word of weight one on the four loose names of every intermediate filler knot. Its odd equation propagates equal pair parity to the next knot. Prescribe a mixed word of weight two on the six loose names of the last knot, where the odd equation instead requires a mixed entering pair. These pins certify a missing word for each length, including the finite replays. The all-zero assignment witnesses coexistence. One free name can meet the last equation when solving the connected record along a spanning tree, giving the erasure condition.

The independence of the filler and the fork follows from the product on missing words. A write using names in one factor changes only that factor. For an exterior word already possible in the untouched part, the new knot always admits some filling of its inputs. This permits placing the same filler before the last sibling in each exchange. Thus an allowance in total births fixed at the first child’s birth can be exceeded while its birth prefix and the other available replacement choices remain fixed.

## Physical checks and replay

At every checked addition, the script conjoins the new eight-name relation and hides the two used names. The projected relation is nonempty and constrained, and contains the full parity class corresponding to the number of knots written. The latter check implies full forgetting of each individual name. Direct elimination from the unordered conjunction agrees on the ranked endpoint and the four-clone endpoint. Four renamings of each endpoint independently shuffle names within knots and reorder the record. The recognition result transports exactly. A separate SAT encoding verifies the transported missing word and all 640 of its tested one-letter neighbors. With the remaining letters fixed at the witness, the three-name reading on `4,5,6` is odd parity in both endpoints and passes K1–K3 in `knotlab`.

```bash
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/DELAYED-MARKS-20261211-001/controls/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/DELAYED-MARKS-20261211-001/controls/check.py --output research/DELAYED-MARKS-20261211-001/controls/results.json
```

The pilot took 1.59 seconds and 60,152 KiB of peak memory. The full replay took 6.08 seconds and 70,064 KiB. These are chosen finite records. The conclusions about paths under uniform pair draws depend on the separate probability proof.
