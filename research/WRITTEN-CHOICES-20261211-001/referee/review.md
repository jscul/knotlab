# Review of recovery from written claims

Both tests recovered the exact oriented written pairs and the same requirements without either starting list in all 16 primary stages. The current selected product appeared in the recovered set as soon as its H claim was written. Ignoring claims without a finish missed precisely that product in all eight pending stages. [Frozen comparison](../instrument.md) · [Results by history and stage](results.json)

## Independent check

I decoded each stage twice, using the raw unordered knots and then a renamed and shuffled copy. I identified the repeated starting pair and its thirds from incidence. I assigned each other name a Boolean for whether it was private. Each claim and each finish contributed an exactly-one constraint on its possible private names. A name with other than one claim occurrence could not be private, and the starting thirds were fixed as nonprivate. I solved these constraints simultaneously and excluded the entire solution in a second query. All 32 assignments were unique. The decoder used no ordering, signal kinds or offered pairs. Its recovered claim inputs, finishes and pending names agreed with the registered reader in the scoring step. [Checker](check.py) · [Scoring reader](../../PRODUCT-HELPER-20261211-001/finite/reader.py)

The two classifiers used only these decoded makers and written pairs. One computed ancestry and excluded paths of one or two uses. The other tested the stated local input conditions without computing ancestry. Each recovered the unique earlier H whose inputs H₁ and X₁ distinguished the initial A. With those initial requirements and the products in the accepted pairs, each gave the same set as the ordered writer's records. The writer and the prescribed history plans were inherited. The private-name decoder and both tests were separate implementations within this study. [Inherited replay plan](../../WHOLE-CHOICE-20261211-001/repeat/replay.md) · [Classifier proof](../uses.md) · [Recovery proof](../recovery.md)

| Current choice | Histories tested | Requirements before claim | Requirements while pending | Actual doubling offer before and while pending |
| --- | ---: | --- | --- | --- |
| 8 | 4 | A and X at 1, 2, 4 | Adds X at 8 | Pair H₈, X₈ before, no pair while pending |
| 16 | 4 | A and X at 1, 2, 4, 8 | Adds X at 16 | Pair H₁₆, X₁₆ before, no pair while pending |

Each history used a different start or a different ordinary or delayed order. The ordinary five-knot prefixes have 283 and 509 knots before their respective claims. The delayed prefixes have 315 and 573, with the same recovered pairs and requirements. The six-knot version adds one knot at the corresponding stages. Each pending stage has the identical completed roster and exactly one additional claim. The result file retains its private name, both inputs, the absent output, every claimed pair, the selected orientations and the score. [Literal records](results.json)

## Proof and limits

The simultaneous constraints can be justified by an actual legal history without running that history in the decoder. At each actual claim the two inputs are already pinned as signals in every feasible typing, and the claim pins its private distinction. The finish then pins its output. This includes the final pending distinction. The all-prefix arguments separate direct uses in ordinary advances and the two-use case from G through P to Q from the longer dependence through the returned V. Sharing a maker does not by itself create an ancestry relation. The local test excludes the alternative Q use of X because P cannot supply its required earlier unmarked product. Neither classifier requires the tested claim to be finished. These arguments concern current records of the two stated rules. The primary comparison begins after H₄, when the repeated starting pair and at least one finish are present. [Ancestry and decoding proof](../proof/proof.md) · [Local proof](../uses.md)

The replay tests recovery and the writer's actual doubling offers at the selected stages. It does not exercise the repeated whole-binding offer comparison, which has a separate replay. The global decoding and ancestry calculation may inspect the entire current record. The local generational bound concerns the making inputs examined after decoding. A new claim preserves old letter assignments, so the pending control tests information in the written claim itself.

The five-knot count-4 pilot took 0.05 seconds. Allowing for larger prefixes gave an estimate of a few seconds for the primary cases. The full run took 0.40 seconds under a 384 MiB address-space cap and peaked at 27,328 KiB.

```sh
prlimit --as=402653184 .venv/bin/python -B research/WRITTEN-CHOICES-20261211-001/referee/check.py --pilot
prlimit --as=402653184 .venv/bin/python -B research/WRITTEN-CHOICES-20261211-001/referee/check.py
```
