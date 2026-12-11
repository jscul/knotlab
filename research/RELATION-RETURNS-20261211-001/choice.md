# Carrying a restriction and choosing a birth

**Theorem about the specified observations.** The [exact substitution](whole.md) determines the next restriction when the later writes are given. From the single earlier binding, even with the next selected product singled out and its joint states supplied, one cannot in general recover the rule's next eligible H pair. Giving the membership of the preceding binding distinguishes the H output in this family. Even the joint states on the two readings and two fresh candidates can leave the choice of partner undecided.

This question concerns eligibility. Several distinct births can be legal at once.

## The two names growth treats differently

In the five-knot start, at the first completion of the selected product at 4, the earlier binding B(4) on the physical names (1,9,21,65,75,77) excludes exactly 011110 and 100001. The next product is 129. It can have either letter in every one of the 62 allowed words. Interchanging 1 and 77 preserves all **124** words of the joint observation. The rule allows (77,129) to advance H and refuses (1,129). In the seven-name reading hiding the finishing name, the same problem occurs with 9 and 77. Both carry the same letter in each missing word, and the 252 joint words admit their interchange. The whole present pattern distinguishes them.

A test given only these observations and respecting renaming must answer identically for interchanged names. The two actual decisions differ, a contradiction. This single example suffices. The [physical comparisons](choice.json) repeat it through T = 16 in both starts. The joint constraints were enumerated, and the union of offers was computed by the [unordered reader](../PRODUCT-HELPER-20261211-001/finite/reader.py). No alternative interpretation was discarded. The numbers are names for this replay and have no ordering role in the comparison.

## What the preceding binding adds

For the two readings B(T/2) and B(T), T ≥ 4, take the two groups carrying equal letters in either missing word of the larger reading. The group consisting of a and H_T has exactly one name absent from the smaller reading. That name is H_T. The other group has two or three new names. Neither the value of a nor any birth dates are needed. The same argument for L(T/2) and L(T), T ≥ 8, gives one new name in the group containing S and three new names in the other. This works at every subsequent step. Once the readings are handed to us, even the membership of the earlier one suffices for this identification. It does not require its entire allowed relation.

## Two new candidates

Withhold which new product to use. Compare it with a different legal advance, the initial A advanced to A(2,8), deferred until just before X_T. Take the two complete readings B(T/2) and B(T), including every name from either and **every joint state** they allow in the intact history. Add the two newly completed candidates to the observation. Check whether exchanging the candidates can preserve the whole resulting table and reverse the decision.

| T | Distinct names in the two readings together | Allowed earlier words | With all four extensions | Eligible / refused pair at the five-knot start |
| --- | --- | --- | --- | --- |
| 4 | 7 | 104 | 104 | (77,131) / (77,129) |
| 8 | 10 | 960 | 960 | (149,281) / (149,279) |
| 16 | 13 | 7,904 | 7,904 | (315,507) / (315,505) |

These are separate legal prefixes for each T. Inserting the extra advance changes the numbering from the first example. In both starts each allowed earlier word admits 00, 01, 10 and 11 on the candidates. Interchanging the two candidates is invisible even in that enlarged observation. It fixes the name of H_T. Pairing H_T with X_T is offered, pairing it with the other candidate is refused. Thus even being given the two right earlier readings and identifying their output does not settle which partner the actual rule can use.

This is a negative result for those restricted inputs only. The full relation on **all** the distinctions of the intact stage [does recover the actual offers](../PRODUCT-HELPER-20261211-001/reading/proof.md). A rule that uses other grown evidence about the candidates remains possible.

[Design](whole_design.md) · [One new product](choice.py) · [Two fresh candidates](partners.py) · [Exact comparisons](partners.json)

The small checks took 0.05 and 0.40 seconds. The full checks took 1.25 and 4.81 seconds, both under 25 MiB with a 768 MiB limit.

```sh
prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B research/RELATION-RETURNS-20261211-001/choice.py 4
prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B research/RELATION-RETURNS-20261211-001/partners.py 4
```
