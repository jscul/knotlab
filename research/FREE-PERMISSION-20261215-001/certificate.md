# When can the second issue certify the first exchange?

**Standard statement.** At the specified 40-variable relation make two unrestricted legal joins. If the second output in the complement has only even weight, the transposition of the first inputs did not preserve the opening relation. The probability of this certificate is \(1/715\).

**Nearest known result.** [The earlier test](../GROWN-PERMISSION-20261215-001/recognition.md) fixed the second pair in advance and restricted the first. Here we drop both restrictions. [First freeze](design.md) · [Independent referee](review/certificate.md)

## What a missing word can tell us

Use the original Boolean relation allowing odd words and the two constants. Its missing words have weights 2, 4 and 6. There is a missing word, any seven letters admit an allowed completion and there is an allowed word. These are K1, K2 and K3 on open distinctions. We reproduced the [finite seed check](../EIGHT-MAKERS-20261211-001/seed/primitive.json) with its [original invocation](../EIGHT-MAKERS-20261211-001/seed/primitive.py) of knotlab. Throughout we use growth order.

Call a group mixed if it contains both letters. Keep **every** living letter except the paying pair fixed. A new mixed six occurs in a missing word exactly if **both** old fillings of the opposite parity are missing there. Indeed those are all the fillings the new copy allows. A constant six allows at least three fillings and cannot work because all missing words have one total parity. This calculation flips total missing parity and continues inductively. All-zero words stay allowed. Hence any successful test gives a knot again by the same three checks. [Two-completion identity](../EIGHT-MAKERS-20261211-001/proof/identities.md)

Thus 01 and 10 together give even support, 00 and 11 together give odd support. The settings witnessing these two tests need not agree with each other. A legal pair has at least one success. Exchanging the *names* of the first payers is different. It tests preservation of the entire opening under a transposition. It fixes equal letters.

## All competitors

Use the [eight payments](design.md) and [exact release](../COUNT-DEPENDENCE-20261215-001/balance/proof.md). The missing predicate is a product of three independent requirements.

- In 10 places the four A (41–44) and six B (51–56) must each be mixed, with odd total.
- In six places (45–50) the group must be mixed and even.
- In 24 places (15–38) four groups of six must each be mixed, with odd total.

Any two names inside a part can meet. Leave opposite letters in each affected group away from the payers and fit the total parity with another letter. Different parts cannot meet since each has fixed parity. Within a group every exchange preserves the requirement. Across groups of the same part an exchange can remove the only one in the first group, taking a zero from a second group with two ones. Give any other groups two ones each. The starting total is odd as required. These are precisely the X=yes first pairs.

A first payment in the six makes another mixed four and six with odd total. For either larger part, a payment between groups leaves each shortened group mixed, adds a mixed six C and flips total parity. Each old group has to accept both orientations of its one spent letter. A payment within a group instead shortens it by two and waives mixing there if C is even. All other mixing requirements remain. This follows because the opposite input letters already ensure mixing, whereas with equal inputs a constant remainder fails for one of the two orientations.

| First part | First groups | Pairs | X | Updated group sizes in that part | Second pairs giving even only per first pair |
| --- | --- | ---: | --- | --- | ---: |
| 10 | A,A | 6 | No | 2,6,6 with exemption on 2 | 0 |
| 10 | A,B | 24 | Yes | 3,5,6 | 3 |
| 10 | B,B | 15 | No | 4,4,6 with exemption on shortened B | 0 |
| 6 | Same | 15 | No | 4,6 | 0 |
| 24 | Same | 60 | No | 4,6,6,6,6 with exemption on 4 | 0 |
| 24 | Different | 216 | Yes | 5,5,6,6,6 | 0 |

Here is a check of the entire last column, including second payments outside the changed part.

1. In groups of size at least four, keep two untouched letters opposite in each. Both orientations of either parity now respect every mixing condition. Fit total parity with an unneeded letter. Such a letter exists in every displayed case and in every unchanged part. This also handles an exempt group of size four.
2. For 3,5,6 the same argument works unless the pair is inside the three. There 01 and 10 always provide mixing. For 00 and 11 the last letter would have to disagree with both values. This is impossible.
3. For 2,6,6 keep the two mixed when neither pays. If they both pay choose C even and mixed, so either input parity works. If exactly one pays with B, again choose C even and fit total parity in B. If one pays with C, exactly one orientation makes C odd. Choose the other of the two opposite the paying letter **in that orientation**. Keep the other C letters mixed and fit total parity in B. In all cases the same surviving letters work for both required fillings.

Every second pair within a part therefore remains legal, even when it uses the new six. All 40 and then 44 names are eligible. The numbers of unordered two-payment histories are \(45(91+15+276)+15(45+45+276)+276(45+15+378)=143568\). Exactly \(24\cdot3=72\) report even only. **These histories do not have equal weight.**

## Exact law and positive rival

In a part of size s with N eligible names an unordered pair costs \(2/[N(s-1)]\). With X the earlier change under exchange and Y the even-only report,
\[
 P(X)=24/180+216/460=208/345,\qquad
 P(Y)=P(X,Y)=(24/180)(3/286)=1/715.
\]

| First exchange | Even only | Both parities | Total |
| --- | ---: | ---: | ---: |
| Changes the relation | 1/715 | 5935/9867 | 208/345 |
| Preserves the relation | 0 | 137/345 | 137/345 |
| Total | 1/715 | 714/715 | 1 |

Odd alone, no support and stops all have zero mass. The three other probabilities follow by subtraction because the implication is pointwise. No weighting is needed for that implication.

For example pay (41,51) or instead (52,53), then pay (43,44) on both. Each specified two-payment history costs \(1/(180\cdot286)\). The first choice leaves the parents just one companion. The second leaves two, which can be kept opposite. The former changes the earlier relation under exchange and gives even only. The latter preserves it and gives both. Paying (41,42) first is a second preserving control with both parities. Permutations inside the original A and B take the positive example to all 72 positive cases, carrying the rival with them. They also transport every later common name and issue. No alignment of unrelated histories is needed. The [earlier separate counts](../GROWN-PERMISSION-20261215-001/recognition.md) even exclude equality of the resulting whole relations after renaming.

## What growth can use

The report describes the **whole missing relation** on an identified issue U. All 64 assignments on U have allowed completions on both histories by K2. No assigned bit reads the report. To see a change of permission, pay two U names for E, two more for F, two E names for G, then one remaining U with one E. Before the last of these four payments every F,G pair can meet. Afterwards none can meet at the even-only entrance and all 36 can meet with both parities.

To check the transfer, fix all old letters at a setting that supports U parity t. Only the full mixed class of that parity is present. The [internal calculation](../GROWN-PERMISSION-20261215-001/access.md), equations (1) and (2), applies at each such setting. Before the last common payment leave the two unspent U letters opposite and the four E letters mixed even. Set F and G parities to sum to t. A reversal of one of each works with the remaining letters kept mixed. Afterwards the missing condition forces F even if t is even, forbidding that reversal. If t is odd, keep the three E letters mixed, the other five F and G letters mixed, the new output mixed, and use the last U letter to fit total parity. Both orientations work. The four payments themselves work for either t. Taking the union over settings suffices because none of these payments uses any older name. This checks the same living candidates for **every** case in the table. The calculation supplies a continuation. It does not show the law identifies the exchange by name or schedules the test.

The opening matters. Immediately spending one of the mixed pairs in the [seven-payment release](../COUNT-DEPENDENCE-20261215-001/balance/proof.md) issues even only irrespective of what another payment in a disjoint part did. For example at the stage after five payments, first spend (7,8), then (13,14). The first swap preserves the relation and the second issue is even only. So this certificate cannot be extended to arbitrary starts along the very same growth law.

**Independent replay.** From the original eight names, [this calculation](census/README.md) projects the hidden letters and checks each class of first and second payments, including competing parts. The [exact receipt](census/check.json) lists 336 named first pairs, 14 first types, 182 second types tested after reuse of identical projections, and all 143,568 named histories. Its separate internal check agrees at both entrances.
