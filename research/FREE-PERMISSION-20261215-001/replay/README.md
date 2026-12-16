# Independent prices of the frozen free records

The pilot constructed the actual BB preparation from the seed and fully priced the first five-payment chronology. It took 0.05 seconds at 20 MiB. Allowing 0.05 seconds for each of the eight chronologies on each of the three starts and extra time for the four-payment and outside-payment controls puts the planned replay under three seconds. The full calculation has a 45-second timeout and a 1 GiB address-space cap.

## Five-payment family

Every record has a positive proper prefix on all three preparations. The last pair is offered on BB and AA, and refused on AB with both candidates still living. The two inputs descend from \(U\). The alternatives from the other parts compete in every denominator. [Exact records](check.json)

In the table, \(U\) is the issue observed at the cut. Numbers denote later issues by chronological position. Juxtaposed symbols give one unordered pair.

| Chronology | Origin record | BB and AA probability each | AB proper prefix | AB full record |
| --- | --- | ---: | ---: | ---: |
| EFGHJ | \(UU, UU, 11, U1, 23\) | \(3/1105424320\) | \(1/482664\) | 0 |
| EFHGJ | \(UU, UU, U1, 11, 24\) | \(3/1105424320\) | \(1/312312\) | 0 |
| EGFHJ | \(UU, 11, UU, U1, 23\) | \(3/1105424320\) | \(1/482664\) | 0 |
| EGHFJ | \(UU, 11, U1, UU, 24\) | \(3/1105424320\) | \(1/482664\) | 0 |
| EHFGJ | \(UU, U1, UU, 11, 34\) | \(3/1105424320\) | \(1/312312\) | 0 |
| EHGFJ | \(UU, U1, 11, UU, 34\) | \(3/1105424320\) | \(1/482664\) | 0 |
| FEGHJ | \(UU, UU, 22, U2, 13\) | \(3/1105424320\) | \(1/482664\) | 0 |
| FEHGJ | \(UU, UU, U2, 22, 14\) | \(3/1105424320\) | \(1/312312\) | 0 |

All eight records are distinct. BB and AA have proper-prefix probability \(1/12561640\) for each. The probability of the family is \(3/138178040\) on each of BB and AA and zero on AB.

## First additional record

The frozen four-payment record is \(UU,UU,U1,U2\). BB and AA give \(3/62808200\) each, with proper-prefix probability \(3/433160\). AB gives zero with proper-prefix probability \(1/9464\). The last pair may only come from the still living \(U\) name and the second issue. That pair crosses separate factors on AB.

The four-payment record is not a prefix of any of the five-payment records. The disjoint union of the nine exact records costs \(6/86361275\) on BB and AA and zero on AB. The check stops at this first additional record. Other origin records and arbitrary exterior interleavings are outside this pricing receipt.

The exact named preparation from the 40-name opening, using the respective first pair and then \((43,44)\), costs \(1/51480\) for each start. Thus the probability of taking that named preparation and then observing one of the checked records is \(1/740979739500\) for BB or AA and zero for AB. These are products of successive conditional probabilities.

## Outside competitors and control

The named \((42,56)\) and \((54,55)\) payments each cost \(1/408\) immediately after the BB preparation. The first leaves only even \(U\), and the registered four-payment record then has zero probability. The second leaves both parities on \(U\), and the same record then costs \(3/162562400\). These are prices after the indicated actual exterior payment, with its new names and all other competitors retained. They give no frequency estimate for all possible exterior effects.

## How the sums are checked

Every prescribed origin prefix is applied to the whole product starting at the actual named preparation. At each stage first compute **every** offered group type and its probability. For a type with multiplicity \(k\), the weight is \(k(1/d_i+1/d_j)/N_+\). Each target pair of origins refers to at most one type, since no target uses the pooled old origin. The actual later names all belong to their original issue groups, and permutations within one surviving issue preserve its precise projected relation. Thus summing the type's named multiplicity accounts for all slot choices without assigning a slot to the observer.

On a matched branch the nominated pair is checked while both names are living. The last projected payment checks whether it still constrains the living names when both parents are in one factor. If they are in separate factors, the fixed parity of each forbids their joint use. Every competitor contributes either to the matched event or to the first departure at that payment. Those masses and the empty-menu mass sum to one at each cut and after summation over the path. All stopped mass vanishes. In particular each legal payment under this rule issues a mixed six with an internal offer, so departures do not introduce uncounted stops. [Physical update](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

The complete run took 0.44 seconds and 69 MiB. [Replay](records.py) · [Exact receipt](check.json)

~~~sh
timeout 40s prlimit --as=536870912 python3 -B research/FREE-PERMISSION-20261215-001/replay/records.py --pilot
timeout 45s prlimit --as=1073741824 python3 -B research/FREE-PERMISSION-20261215-001/replay/records.py
~~~
