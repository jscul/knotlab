# Review of the two substituted uses

The original and both substituted copies agree on the hidden-product readings at 4, 8 and 16 in both starts. They also agree on which individual creation, H-use and Q-use knots those readings require. Cutting the actual arrival distinguishes the three copies. Restarting the observations at 4 distinguishes them while the selected product stays hidden. [Frozen comparison](../instrument.md) · [Signed results](results.json)

## Independent literal check

I assembled each observed list from the closed hidden-product proof and cut the original writer's roster at the finish of the last observed H. I used the writer's making records to identify the individual rows. Copy A retains them. B changes just the claim making X₄ and C also changes the claim for its first advance when that claim is present. At the target 4 it is absent from the chosen prefix, giving B and C the same written modification there. I checked availability of the new inputs at each modified row. The original reader offered V₄ with the actual arrival at its own prefix and refused the predecessor and V-predecessor alternatives. It also admitted both actual writes of X₄, H₅, Q₄ and the first advance of X₄ on their own prefixes. B and C are constraint comparisons. The law was used to check only the original writes and to score the rivals against those offers. [Checker](check.py) · [Original writer](../../PRODUCT-HELPER-20261211-001/referee/replay.py) · [List definition](../../PRODUCT-HELPER-20261211-001/hidden/proof.md#the-general-reading)

I encoded each physical not-all-equal knot as two signed clauses and independently enumerated each complete measured table at both values of a. The signed tables matched the predictions and each other in A, B and C. Forgetting a leaves exactly the two complementary exclusions. Canonical `knotlab check` verified K1–K3, including freedom of all proper projections, on the constrained readings. [Literal table records](results.json)

| Target | Width | Intact allowed words in A, B and C | With one creation or H-use knot omitted | With one Q-use knot omitted |
| --- | ---: | ---: | ---: | ---: |
| 4 | 9 | 510 | 512 | 510 |
| 8 | 11 | 2,046 | 2,048 | 2,046 |
| 16 | 13 | 8,190 | 8,192 | 8,190 |

These counts cover each selected product through the target. I checked 432 individual creation, H-use and Q-use omissions and 72 individual omissions of the arrival or its predecessor. For each omitted physical knot I queried the two previously excluded words at both values of a. Removing a constraint preserves every previously allowed word, so these queries determine the complete hidden table after omission. The records give the literal omitted row in each copy and the sign or signs that admit each released word. [Omissions and signed witnesses](results.json)

## Where the copies differ

In the five-knot start, the actual arrival is 87, its predecessor is 85 and the first advance of X₄ is 157. The other start uses the corresponding names 88, 86 and 158. Deleting either knot that makes 87 releases the two words at all three targets in A. It keeps the restriction at 4 in B and releases it at 8 and 16. It keeps the restriction at all three targets in C. Deleting either constituent knot making 85 releases the two words throughout all three copies. [Literal names and cuts](results.json)

| Observation | Copy A | Copy B | Copy C |
| --- | --- | --- | --- |
| a, V₄, actual arrival, first outgoing advance | 14 words | 16 | 16 |
| a, V₄, predecessor, first outgoing advance | 16 | 16 | 14 words |
| Restart at H₄ and V₄ with the actual arrival | Complementary pair excluded | All words | All words |
| Restart at H₄ and V₄ with the predecessor | All words | All words | Complementary pair excluded |

The restarted columns apply at 8 and 16, with widths eight and ten. A can derive creation and the first outgoing advance when supplied the actual arrival. C can derive both from its predecessor. B needs one incoming distinction for the new product and the other to advance it. Supplying the later arrival alone cannot recover its predecessor. Supplying only the predecessor leaves the later arrival dependent on the unobserved X₂. In the separate V substitution, the original hidden list still observes the actual guide V. It cannot force that guide's predecessor. Every word then extends at 4, 8 and 16. [Small, restarted and V-control records](results.json)

## Proof check and scope

With unobserved private names, each completed pair of knots enforces just its two-input implication at fixed a. Either physical omission removes that implication. For the relevant pair of positive advances on the same stream, the first advance needs its root and helper, and every further advance needs the preceding two names. When those advances are unobserved and the intervening implications are intact, the incoming candidates have identical membership in each least completion. This holds in each copy, even when a first helper changes. The least completion of each copy then satisfies the other's changed implications, giving equality of the two least completions and the named projections. The argument permits corresponding omissions outside the protected advances, including either row of the creation and H or Q use under test. Removing a knot making the later arrival or measuring that arrival or its predecessor can remove this equivalence. The comparison assumes the replacement input was already available at its write. Equality on the hidden lists supplies no extra pair to the unchanged law. [Substitution proof](../proof/proof.md#positive-advances-in-a-least-completion)

The five-knot pilot at 4 took 0.17 seconds under a 384 MiB address-space cap. The run through 16 took 4.79 seconds and peaked at 36,652 KiB under the same cap. Count 32 is outside this replay.

```sh
prlimit --as=402653184 .venv/bin/python -B research/RIVAL-RETURNS-20261211-001/referee/check.py --pilot
prlimit --as=402653184 .venv/bin/python -B research/RIVAL-RETURNS-20261211-001/referee/check.py
```
