# When a possible alternative still has probability zero

[The finite test](principle.md) · [Proof](overlap.md) · [Reproducible controls](certificates.py) · [Exact inputs, prices and certificates](certificates.json)

The reader sees the two paying origins of every draw. For the first comparisons, each initial name has its own origin. For the last comparisons pool all the initial names together. The names of the six slots inside any new issue are never required. All prices are unconditional from the stated opening unless a prefix is specified. The truth tables here describe **missing** words.

## First control, two pairs

Take pairs (1,2) and (3,4). Write 1 for opposite and 0 for equal. In H require 11. In J require 01. Each input permits exactly those two pairs to meet, each costing one half. After the first payment within either pair, the two families remain separate. In each family an opposite input gives a mixed even six, while an equal input gives a whole odd six. All finite histories possible from the opposite input are possible from equal. Under the equal draw a finite prefix is almost surely impossible on opposite by [exposure on six](../FREE-EXPOSURE-20261215-001/exposure.md). Other families keep competing but each of these two gets infinitely many services. A fresh family has all its six names eligible and persists until service. The sum of its selection chances diverges at each wait.

Thus **every** paid H history stays possible under J. Yet the set of infinite records with this property of staying possible on H has probability one on H and zero on J. After pooling old names the observation still allows separation with probability one. Each old pair can only pay together. Follow both new issues and the births they supply. No two such families can pay across. The actual equal family on J reveals itself by a receipt impossible for either family on H.

For a finite example take (1,2), (5,6), (7,8), (9,11), (10,17). On J the named probability is 1/38188800. With only the initial names marked and later origins retained it is 3/17680. On H the fifth pair is refused. The two names are alive with 11 and 5 legal partners each, in different parts. Dropping initial marks here does not make the same origin record possible on H.

## Positive chances in both directions still do not give shared probability

Use three pairs, (1,2), (3,4), (5,6). The missing relation is the union of the entire products for the two indicated triples.

| Input | Possible triples |
| --- | --- |
| H | 110 or 001 |
| J | 100 or 011 |

Within each input the two triples differ in all three positions. Only within-pair payments are possible. Until a private sign becomes fixed, distinct original pairs remain separate for purposes of payment. Subsequent restrictions can only remove triples. A change on two pieces never becomes possible by removal alone. Pairing the names inside all three groups initially, or just following their eventual first uses, therefore tests the actual groups, with no alternative merger.

To fix one pair to zero, spend it and then test its fresh six as in the previous example. Specifically, if the new six starts at 7, take (7,8),(9,10),(11,13),(12,19). The record starting at any specified pair has probability $16/255255$ under either entrance, and the literal chance is $1/103378275$. The five named prices are $1/3,1/25,1/63,1/117,1/187$ with all competitors included.

* On H, do this to the third pair. The sole remaining triples are 110 on H, 100 on J. H's possible future records are all possible on J.
* On J, do this to the first pair. The remaining triples are 011 on J and 001 on H. Each subsequent J record stays possible on H.

These are two different positive-probability entrances into continued compatibility. In fact the chance that every finite prefix stays possible is **exactly one third in either direction**. Until the first private loss of label one, all three pairs draw by the same larger, equal-input menu. As long as each pair admits both labels any one can use its zero possibility, even though 000 is absent. No two pieces can pay across the three designated pairs. Under the full competing draw the first private loss is therefore uniform among the pairs. It occurs almost surely by the exposure theorem and service in each group. Only one group changes on that payment. If pair three loses first, H can continue on J, but under J the further zero at pair two eventually excludes H. If pair one loses first, the reverse holds. If pair two loses first the triples become 001 and 100. The remaining zero at pair one on H or three on J eventually exposes the rival. These three cases exhaust the actual histories up to a null set. [Independent derivation](review/foundation.md)

In a free history the eventual label of each pair can nevertheless be recovered with probability one. A two-name group left free forever must have label one in every remaining triple. A group whose private continuation eventually rules out one has label zero. This follows from the two-place argument in the proof. The three recovered labels therefore lie almost surely in disjoint sets on H and J. Determining that an exclusion **never** occurs uses the infinite record.

Pool the original names and the distinction disappears. Interchanging the first and third pairs takes H's two triples exactly to J's. One consistent renaming carries every payment and price. Recognition of later births by itself does not restore the lost information.

## Eligibility can be lost

Use two payers with an exterior of four names. At 00 and 11 allow in the missing list either constant exterior. At 01 use all weight-one exteriors. At 10 use all weight-three exteriors. In the rival delete the all-one exterior at 00 and 11. The first has whole-letter reversal symmetry, the second does not. Both still have every one of the fifteen initial payment offers. Within the exterior, move the single one at 01. Across the two groups, change the one in a unit word and the payer letter that restores 00 or 11. The first pair itself can reverse at exterior 0000.

Spend that first pair, probability $1/15$ under either opening. The unequal sections have no common exterior. Only the two equal fillings can be restored at one setting, so the issue is mixed odd and the exterior is either constant in the first case and only zero on the rival. These are exact products. The four original exterior names now have no partners, even with each other. The six can continue forever with the same law in both histories. Eligibility and turnover of every original name cannot be inferred from initial completeness. The two original restrictions remain different on these histories even though all future payment probabilities agree.

A stop can occur at the outset. On four names with only 0000 and 1111 missing, no two words differ on just two letters. Observing a stop distinguishes this from an opening with any payment. A different stopped opening has the same stopped record. On three names, the two whole classes have the same future payments by complementing all letters. The law commutes with that operation, and complementation interchanges those two classes at odd arity. These small statements follow by inspection. The separate canonical checks below cover the tabulated inputs.

## Exact cross-check of the finite test

Enumerate all partitions with at least one nonsingleton. For each, enumerate all choices of even-sized groups to lock at zero. Record whether each full product at each candidate tuple is contained in the given relation. Check the two different conditions on the retained tuples as in the proof. The following counts are numbers of certificates. They are **not** probabilities.

| Missing inputs on a fixed roster | Tested | H drawn, J possible | J drawn, H possible | Positive shared mass |
| --- | ---: | ---: | ---: | ---: |
| Two pairs | 30 | 1 | 0 | 0 |
| Three pairs | 578 | 1 | 1 | 0 |
| Eligibility control | 578 | 15 | 15 | 15 |
| Four, whole even versus whole odd | 30 | 1 | 7 | 1 |
| Four, whole odd versus mixed even | 30 | 0 | 3 | 0 |

The last two rows reproduce [permanent common mass](../HIDDEN-PARITY-20261215-001/hidden.md) and [almost-sure exposure](../FREE-EXPOSURE-20261215-001/exposure.md) at the indicated orientations. In the fourth row a single large block suffices even though no product at identical labels can belong to both starts. This is outside the hypothesis of the [one-seed count](../KEEP-THE-BLOCK-20261215-001/futures/count.md). The theorem on whole openings from one eight has the sharper [pair test](../KEEP-THE-BLOCK-20261215-001/futures/decision.md).

The program also runs the canonical checker on the complements of the ten input lists and verifies the exact returned allowed words. All pass. For the prices it projects the full missing relations under the original law and computes every pair that can change alone. An offered unordered pair with degrees $d,e$ costs $(1/d+1/e)/N_{eligible}$. Slot multiplicities use only living members of the same issue. The initial names in the receipt are marked. The separate claims after pooling follow by the arguments above.

Run `python3 -B research/SHARED-RECORDS-20261215-001/certificates.py` at the repository root. One two-pair comparison took 0.10 s under 512 MiB. Allowing five comparisons, twenty times the number of partitions with locks and four times the words gave about 40 s. The full run took 0.46 s, 17,412 KiB. No sample or fitted rates enter the decision.
