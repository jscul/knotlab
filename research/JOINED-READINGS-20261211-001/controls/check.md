# Exact checks of joined readings and matched refusals

The replay forms the named Boolean relation directly from the written eight-name constraints and eliminates hidden physical names. It builds the proposed composition separately from each parent’s own projected table and the new knot. The two calculations agree exactly on every tested join. A second solver checks sampled visible words, a missing word and its single-letter changes against the local forbidden-tuple clauses of the full roster. Each measured list is recovered by counting occurrences in its selected set of knots, including names spent elsewhere. [Checker](check.py)

## Two independent readings become one binding

The accepted tape on input `(39,15)` has two eight-name parent readings of 130 allowed words each. Their true prebirth projection is their product of 16,900 words. The joined twenty-name reading has 548,482 words and passes K1–K3. The separate full lists still give their old product if the six fresh names are hidden. With a fresh word of weight one and an old context forcing one bit on each side, the literal joined relation allows the two equal choices and excludes the two unequal ones.

The larger tested construction uses two three-knot parents, with complete and disjoint extra predecessor generations. Before the join each parent has a twenty-name reading and 548,482 allowed words. Their exact product grows to a forty-four-name reading with 9,714,224,766,082 allowed words. With two later births written, the seven intended knots are exactly the knots whose individual omission makes the fixed forty-four-name list free. Omitting any of the other eleven physical knots preserves that list’s whole relation. Splitting either joining identity also frees the fixed list. The smaller accepted and sampled joins passed the same tests. All tested physical names could flip individually at zero on their finite rosters.

`knotlab` checked a full eight-name parent and a conditional three-name reading of the accepted joined roster. The latter retains one old name from each parent and one fresh name while fixing the other measured letters to a missing word. Its allowed words are `001`, `010`, `100` and `111`. The full twenty- and forty-four-name K1–K3 verdicts come from exact elimination on the actual rosters. [Results](results.json)

## Matching the parent readings does not match the offer

All 36 pairs taking one fresh name of F and one of C1 were offered, while all 12 pairs taking a fresh name of F and either residual name of U were refused. The specific refusals `(39,13)` and `(39,14)` have the same true pretrial product, up to a permutation identifying the chosen places, as the accepted `(39,15)`. Both also give the same twenty-name binding if those hypothetical constraints are inserted and read on the local list. On the actual global growth list either refused trial would make all $2^{36}$ words allowed. Only the accepted write appears in the growth history.

## Legal orders checked

The shallow census checks 454 proposed writes at the seed, the first birth, and the three choices of where the next pair is made up to permutation. Each prospective reading is computed both by composing the current physical projection and by eliminating from the whole prospective roster. For the larger controlled history, every prefix has a verified missing word with mixed visible letters at every maker and an all-zero extension. A spanning-tree fill using one free letter at each successive knot certifies K2.

The sampler proposes uniform unordered pairs and rejects a proposal exactly when the directly projected growth list is free. Seed 418 reached 22 knots with one rejected proposal. The first singleton join with distinct extra ancestors was knot 10, on `(34,44)`. The replay checked that join’s exact product, composition and interventions, with two subsequent actual writes. The tape contains six such clean births. The replay reports the tape and checks on chosen finite histories, while the asymptotic statements use the separate proofs.

## Commands

```sh
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/JOINED-READINGS-20261211-001/controls/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/JOINED-READINGS-20261211-001/controls/check.py
```

The [pilot](pilot.json) took 0.19 seconds and peaked at 57,272 KiB. The full replay took 1.52 seconds and peaked at 74,684 KiB under the 512 MiB cap.
