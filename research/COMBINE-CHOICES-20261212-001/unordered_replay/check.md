# Physical order checks for the two parity recipes

Every recorded payment is a literal conjoin-and-forget trial from the eight-name seed. The checker also compares the resulting full missing relation with the independent backward calculation using both orientations of the spent pair. It assigns names by producing operation and slot, including the matched receipt of an actual alternative. It attempts the other alternative with its own fresh names once its two inputs are live. [Registered connections](../order/question.md) · [Checker](check.py) · [Exact results](control.json)

## The four-birth obstruction in the 33-birth recipe

At either initial value, first make the two replenishing crosses `(39,45)` and `(40,46)`. Both raw choices `(43,1406)` and `(42,1400)` can then be paid, and both orders give the same named relation. The third replenishing cross `(41,47)` is refused after these four births even though both its inputs are live. After only the first replenishing cross one of the two raw targets is still unborn. If the third cross is taken after just one of the two early raw payments, the remaining raw proposal is refused instead. This locates the shortest prefix that can pay both raw alternatives and block the third cross. [Physical counterexamples](control.json)

## The 51-operation proposal

We replay all four combinations of the opening value and the new input. The displayed order and a second order both complete all 51 births and give the same full named relation on 244 names. The second order pays the raw input at the first cut with its chosen target and then gives priority to the newest ready operation in the displayed list. It reverses 199–202 pairs of operations relative to the displayed order. At the early raw payment the other target is unborn. The other raw proposal is physically refused as soon as its target appears, with both its inputs live. [Orders and late trials](control.json)

For each of the eight opposing pairs of offers per round, we also make only the required producers of each contender’s inputs, using the actual earlier alternatives of that history. We test that contender at this cut. Then we make the union of the two predecessor sets and try both contenders. Both raw offers pass individually at the union cut and their joint test fails in both orders. At every other comparison just the intended proposal passes, including when only one target has been born. Every late rival in the displayed and shuffled traces was tried with live inputs and refused. [Exact producer cuts](control.json)

The early raw payment does have a disjoint physical rival outside the supplied connections. Pair the other marked slot of $S$ with one of the two remaining $Q$ names. Both this pair and the raw proposal are individually legal, and either payment refuses the other. After the raw payment the remaining two $Q$ names are an independent opposite pair. The later designated rival has a different target and is refused when that target is born. [Early rival trials](control.json)

## Between rounds

All eight combinations of initial value and two new inputs complete 102 births after the eight-birth opening. We run each as two sequential rounds and again with newest-ready priority across the combined two-round connection set. The interleaved orders complete eight or twelve births of round two before paying the round-one result, including round two’s raw choice and its receipt cross $K_b$. Both results give the running parity, and each interleaved endpoint agrees with its sequential counterpart on the entire named relation on 448 available names. The comparisons concern specified physical schedules and producer cuts. The [commutation proof](../order/proof.md#what-any-order-can-and-cannot-change) supplies the general order claim for the listed connections. [Interleaved traces](control.json)

## Reproduction

Run from the repository root with the predecessor checker’s dependencies installed in `.venv`.

```sh
set -eo pipefail
part=research/COMBINE-CHOICES-20261212-001/unordered_replay
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=1073741824 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 180s prlimit --as=1073741824 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --two-round-cases 8 | cmp - "$part/control.json"
```

The small pilot took 0.25 s at 44,920 KiB peak RSS. The four single-round comparisons with producer cuts took 14.77 s under the one GiB address-space cap. The full two-round comparison took 51.18 s at 69,452 KiB RSS under the same cap.
