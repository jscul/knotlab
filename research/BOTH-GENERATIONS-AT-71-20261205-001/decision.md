# One legal birth needs both the reading made at 51 and the older sources beneath it

The third continuation of the earlier [free-growth study](../REQUEST-AND-FURTHER-USE-20261205-001/decision.md) supplied 71 sampled births on an independently grown layer of 32 knots. We kept the complete physical prefix through the birth of distinction 46. We then tested the possible next births containing 46 in an order fixed in advance. Each candidate started from that same saved state.

At rank 134, the offer on (15,46) with third distinction 9 wrote (9,15,46). Birth 71, (12,15,46), was the sole donor of its payer. All eleven histories admitted that exact offer. The appropriate next birth in this branch is numbered 72. The order and the successful candidate come from enumeration. No more candidates were opened after the first independently verified witness. [Design](preregistration.md) · [Sealed offer register](offer_register/register.json) · [Complete legal history](witness.json)

## What the new knot rules out

On (0,3,32,46), all sixteen words were possible at 71. Adding (9,15,46) removed 0011 and 1100. A word gives the values of the four distinctions in the order named. An original input gives the values of all 27 distinctions of the starting layer.

Consider 0011. When distinctions 0 and 3 are both zero, the knot (0,3,9) written at birth 3 forces 9 to be one. With distinction 32 also one, the intermediate reading R=(0,3,32,15) forbids 0010, so distinction 15 must be one. The new knot forbids three ones on (9,15,46). It therefore forces 46 to be zero. Complementing the values gives the same argument for 1100. This uses the earlier knot at 3 as a sufficient reason for the value of 9. The registered ancestral deletions concern different earlier knots.

Every former state supporting a lost word can keep its other 46 distinctions fixed and reverse 46. Only one previous knot mentions 46, the knot at 71. If the new law would reject an old state, 9, 15 and 46 all have the same value in it. Reversing 46 mixes the values in both knots, and none of the older knots mentions 46. Thus all 36 supporting original inputs per sign survive. The finite canonical check confirmed the new four-name reading with 14 allowed words and with no restricted proper projection. [Signed states and truth tables](calibration/winner_ports.json) · [Independent mechanism check](calibration/winner.md)

## What its exclusions need

Each row below keeps the proposed birth at 72. M and K are the source birth at 22 and the birth at 30 that again excluded the same two original words. D is starting knot (2,9,22) and J is birth 16, (7,15,30), which introduced distinction 30 used by the sources. Q=(0,3,8,15) excludes 0000/1111. R=(0,3,32,15) excludes 0010/1101.

| Omission | Original inputs restoring each lost word | What happened when the exclusions were reimposed |
| --- | ---: | --- |
| Birth 51 alone; matched private-pair replacement | 14 | R alone removed every restoration. |
| M alone or K alone | 0 | The new words remained excluded. |
| M and K together | 20 | R alone and Q alone each removed every restoration. |
| Starting knot D alone | 20 | R alone and Q alone each removed every restoration. |
| Introducing birth J alone | 20 | R alone and Q alone each removed every restoration. |

In every restoring omission, 9 retains its forced value. When 0 and 3 are zero and 32 is one, the deletion permits 15 to be zero. The triple (9,15,46) can then take the mixed word 101, allowing 46 to be one. In the complementary case it can take 010. Reimposing R removes these mixed completions. Reimposing Q removes them too in the three older restoring cuts. The literal and matched private controls agree, including the complete original inputs and the constructive lifts into the paid histories.

For each of the four restoring deletions, the original inputs returning on the new target are **exactly** the ones on which that deletion admitted its barred R word at birth 51. The immediate set of 14 is disjoint from the ancestral sets. The joint source and introducing deletions give the same 20 inputs, and deleting D gives 20 different ones. Each restoring set is disjoint from the intact supporting 36 for that sign. This establishes dependence on the named parts under these separate interventions. [Sets at both births](witness.json) · [Independent signed certificate](independent/winner_certificate.json.gz)

The controls also distinguish funding from the loss of a word. Birth 71 is required to pay on (15,46). As a separate literal check, keeping the proposed law while omitting 71 leaves the same 14 target words; that literal roster cannot pay the proposed offer. All earlier endpoints in the eleven lawful comparison histories retain the previously fixed private controls. The erasable introducing knot J in the registered ancestry test is at 16.

## Search coverage and evidence

The sealed menu contains 280 payer-labelled offers naming 261 distinct knots. Through the first witness we assessed 134 offers naming 125 knots. Of those, 25 offers naming 22 knots passed the physical whole-stage check, and all 25 admitted the same payer in all eleven histories. Four of the 100 tested offer-and-reading combinations went from 16 to 14 words and preserved all supporting original inputs. One passed both generations. Among earlier offers, rank 126 on (8,9,46) passed the older controls on one reading, with 20 originals per sign. Deleting 51 there restored neither word. Ranks 135–280 were outside the reached prefix. The existence claim is tied to the selected stage and reading. [Complete assessed prefix](../../artifacts/BOTH-GENERATIONS-AT-71-20261205-001/BOTH-GENERATIONS-AT-71-20261205-001-E001_offers/scan.json.gz) · [Independent enumeration](independent/decision.md)

The two independent enumerations reconstructed the same stage and locked order. A separate pre-birth test checked whether both partners were forced to agree with the holder in every completion of the lost word, including completions under each reinstatement. It agreed with the direct post-birth queries through rank 134. Both advisor models were unavailable at the design freeze. The independent calibration used earlier examples that passed only the immediate test or only the ancestral test. [Forced-value method](calibration/method.md) · [Finite experiment outcome](../../artifacts/BOTH-GENERATIONS-AT-71-20261205-001/BOTH-GENERATIONS-AT-71-20261205-001-E001_offers/terminal.json)

The [history replay](witness.py) checks the payer and whole stage after each of the 71 physical births and the enumerated continuation, checks the local flip and recomputes the exact restoring input sets. Run it from the workspace root with the research environment. The full reference hashes, stopped order and machine-readable receipts are recorded with the experiment.
