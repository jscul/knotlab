# What each choice changes

**Standard statement.** Two independently variable binary choices of partners can be read by literal transposition symmetry. Each choice affects feasibility of the same later join with the other held fixed. This is an existence claim under a prescribed family of continuations.

**Nearest known result.** [One joint test](../JOINT-PAYMENT-20261215-001/criterion.md) supplies the final criterion but not the two variable inputs. [Frozen choices](design.md) · [Proof and one unchanged assignment](variation.md) · [Primary arithmetic](choices.py) · [Receipt](choices.txt) · [Independent replay](replay/README.md) · [Review](review/choices.md).

## Four choices

After three named payments, set aside receivers (15,16) and (17,18). Let 5 meet 19 or 21 and let 11 meet 20 or 22. C means taking a companion from the receivers' six. O takes from the other six. These are descriptions of alternatives, never exclusions imposed on the sampler. Check each partner against the named receiver just before paying. With either chronology the entire result is:

| First role X | Second role Y | Swaps preserve the relation (X,Y) | Companions left | Each test alone | Common seven | Same last pair |
| --- | --- | --- | ---: | --- | --- | --- |
| C | C | yes, yes | 0 | yes | yes | refused |
| C | O | yes, no | 1 | yes | yes | refused |
| O | C | no, yes | 1 | yes | yes | refused |
| O | O | no, no | 2 | yes | yes | offered |

In every case the two receivers first pay for 39–44 and 45–50. Pay (39,40), (41,42), (43,51), (44,57), (45,46), (47,48), (49,75). Test (50,81). Those inputs are alive on *every* arm. These numbers give one replay of the record, not labels needed by a participant. In the failing cases 50 still has 11 partners and 81 has five. On OO each has 41. Every choice of 81–86 from the second P payment's output F gives the same answer. Using an output of the third P payment would be a different test. Replacing (44,57) by (44,52) at equal length restores the final permission on every arm. The substitute leaves both trial inputs available. The first test matters.

In either row or column containing OO, changing one earlier choice changes the final permission with the other held fixed. The chosen four histories therefore realize the conjunction of **two failures of interchangeability**. This also has a simpler description. Both companion slots must survive so that they can be given opposite letters. One cannot supply a fixed opposite to both 00 and 11. The two one-companion histories agree. Their 28-name relations even match with the four receivers fixed. Exchange the roles of the two surviving companions (20 on CO and 19 on OC) and the two surviving alternatives (21 on CO and 22 on OC), keeping issues matched by producer. With a receiver marked, the size of its present interchangeability class is four plus the residual companion count. An outsider could be made zero while the receiver supplied its group's only one, with another group fitting the parity. Their exchange would break the mixing requirement. The count of available companions suffices for this final *answer* across these alternatives. No operation of counting, comparing transpositions or consulting the past has been added.

The new groups issued by X and Y remain in competition, but none of their members pays again in this record. The restriction on the remaining receivers transmits the difference directly. The two receiving issues jointly carry whether the pair of tests can finish. Each separately always passes. The final payment makes another six on OO. This is a finite two-choice effect on an actual birth. It leaves unproved both a separate carrier for each earlier answer and a way to reuse the result as input to the same process again without appointing roles.

## How to read the probabilities

One named path to 20 costs 1/(28 × 66 × 120) = **1/221,760**. For *each* combination in *each* order, X and Y together then cost 1/(190 × 276) = **1/52,440**, and the same receivers cost another 1/(378 × 496). Thus getting to the indicated 36 from 20 has probability **1/9,831,870,720** per specified arm and order. From the seed the price is **1/2,180,315,650,867,200**. The corresponding menus are complete. No selection was conditioned on the four names surviving.

From 36 observe the two receiving births and then only the pair of origins in each payment. No slot within an issue is marked. There are 15 × 6 × 12 × 6 = 6,480 choices for each four-payment test. Since each issue's remaining names are interchangeable at every prefix, one consistent matching takes any such history to the representative, including its still-living last pair. These prices already include that multiplicity.

| Record from 36 | CC, CO or OC | OO |
| --- | ---: | ---: |
| Either single four-payment test | 1/80,920,840 | 1/80,920,840 |
| First seven of the combined test | 1/957,293,537,200 | 3/173,829,778,762,640 |
| Eighth conditional on those seven | 0 | 3/656 |
| All eight in order | 0 | 9/114,032,334,868,291,840 |
| All eight with the fourth payment replaced | 1/109,192,965,668,666,880 | 1/109,192,965,668,666,880 |

The successful OO record together with its named preparations has probability **1/124,572,352,702,754,844,234,547,200** from 20 and **1/27,625,164,935,362,914,257,453,187,072,000** from the seed, per order. Allowing either of the two disjoint early orders doubles each probability. These are individual routes. We do not sum all routes from an unmarked start. A refusal is a fact about the relation. An observer sees actual payments only.

**Why independent variation is weaker than statistical independence.** Conditional on one of our four specified choices in a given order, all four have equal price, so the two answer bits there *are* independent fair bits. Change the question slightly. Keep 5 and 11 and the four receivers fixed, but allow each partner to be any unused one of the two companions or six alternatives. Given these two meetings in a specified order, there are 2, 12, 12 and 30 equally priced ordered partner assignments by arm. Thus either partner is a companion with probability 1/4, but both are companions with probability 2/56, different from 1/16. This uses the same complete menus, with no change to the draw. The ability to vary both inputs does not assert independence in a free population.

## Derivation of the receipt

The [primary calculation](choices.py) replays the seed and every named choice by [literal sections](../JOINT-PAYMENT-20261215-001/cuts.py) grouped by numbers of ones on interchangeable survivors of each birth. Two oriented equal fillings of a pair require both missing membership bits in the appropriate section. Opposite fillings use the two intermediate increments. A transposition preserves precisely when those two intermediate membership bits agree everywhere. For the receivers form the four intersections indexed by the two birth parities. Expand with every mixed output of the corresponding parities and check equality with the actual two-step projection before using this decomposition.

For each entrance parity keep the [two internal tables](../FREE-PERMISSION-20261215-001/prices.py) through its own payments. Fixing the two entrance parities, any supported older setting and both family settings combine freely. Each family has fixed total parity at any fixed entrance parity and prefix length. Thus a legal two-letter reversal within one family, or within the exterior, is tested at the same entrance parities. A reversal involving a single family letter requires a one-letter change between that family's two parity tables. The exterior must realize the same switch with its one changed letter, or both families must permit one-letter changes and share an unchanged exterior at both pairs of parities. This is exhaustive and retains competitors outside the trials.

At each prefix, for each allowed group pair sum its named multiplicity times (1/d + 1/e)/N with the two actual partner counts d,e and the number N of eligible names. Verify the sum is one. For example the first four factors for either test are 1/42, 1/130, 6/473 and 1/188. On OO the second four are 15/754, 1/154, 2/185 and 3/656. On the other histories the last factor is zero even though reaching the last trial has greater probability. Each first departure from the specified order takes the prefix probability times one minus its required next price, including competing interleavings. All departures and completion sum to one. All stages visited have offers. Stops have zero mass.

The [receipt comparison](check_choices.py) matches 248 steps across both orders, including 56 named preparation steps and 192 subsequent steps, checking eligible counts, offer counts, degrees, exact charges and the cumulative prices. The proof also gives a different fourth substitute and the withheld trial. The independent reconstruction prices the withheld order and the same substitute as the primary calculation.

The pilot on the CO preparation, both individual tests and the combined test took 0.07 seconds and 28,384 KiB. Eight preparations and 96 continuation transitions with at most about twice the exterior work per stage suggested under two seconds. The run took 0.38 seconds with 36,468 KiB peak.

~~~sh
r=research/TWO-CHOICES-20261215-001
prlimit --as=805306368 -- python3 -B "$r/choices.py" --pilot
prlimit --as=805306368 -- python3 -B "$r/choices.py" | cmp - "$r/choices.txt"
python3 -B "$r/check_choices.py"
~~~
