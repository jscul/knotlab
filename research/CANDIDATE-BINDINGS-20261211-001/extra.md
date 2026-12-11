# One more distinction at a time

**Result.** On both families of comparisons one can identify the eligible candidate with the same test at every specified count. Alongside the two earlier readings and both immediate making bindings, allow a query about **one more distinction at a time**. It suffices to try the five or six original thirds in any order. There is no need to be told which one matters. Trying every distinction instead gives the same choice. This is a control with more information than the original question permitted.

[Prediction](extra_design.md) · [Physical replay](extra.py) · [Exact results](extra.json) · [Independent review](referee/review.md)

## What the test can see

Use the two earlier bindings B(T/2) and B(T), on the same actual names as in the [original comparison](../RELATION-RETURNS-20261211-001/choice.md). Write O for their union of names. The earlier output to be paired is identifiable from these two readings. We are given two candidates and the four names of each immediate making binding. The sole name present in O and both making bindings is a, the distinction used in all finishes. The two other names besides a and each candidate are its inputs. Leave out any input shared by the two candidates. All these steps are unchanged by renaming.

For each remaining input u, ask about allowed words, without modifying any knot.

1. Consider the word on O in which every other name has the opposite letter to a. Require that u can still have **both** letters.
2. Try a name z outside O, distinct from u. Among states with that same earlier word, can z take the opposite letter to a? If it can, does u then **have to** take the opposite letter to a?
3. Require the same z and u to work at both signs. Choose only if exactly one candidate has such an input.

No value is chosen during growth. The test asks whether a proposed combination can be extended. One query uses the joint possibilities of the earlier names, an input and at most one extra name. It never needs two extra names simultaneously. The small search can recover the original thirds from the unique pair lying in more than one written knot, by the [existing recovery argument](../PRODUCT-HELPER-20261211-001/reading/proof.md#pairs-and-their-actions). This uses actual membership information beyond the immediate bindings. Scanning all available names separately avoids that first identification.

## Proof for the two comparisons

Use the [physical projection](../PRODUCT-HELPER-20261211-001/logic/proof.md). At fixed a call its opposite true. Take the other common name b opposite a. Hidden seeds need not be true. Two true inputs of a production force its output true. Taking just the closure of true signals gives an extension precisely when it forces no observed false signal. Private names whose letters are not specified can then be filled independently.

**Why an input of X passes.** X is the eligible meeting product. One of its inputs is the incoming signal Y. All earlier selected products are in O. With the initial A false, none of their first advances on the selected sequence has to fire. The first needs A, the next needs the arrival from the first, and so on. The old word extends with Y false. It also extends with Y true since all observed old signals are true. In the comparison with P the common input V is ignored. In the saved comparison Y is distinct from both inputs of the deferred advance.

Try the initial A as z. The first selected product and A now give the first advance. Successive advances carry it to the next arrival. At each later selected meeting, that arrival and the already observed product can continue the sequence. The [forced producer proof](../PRODUCT-HELPER-20261211-001/supply/proof.md#the-two-supplies-at-every-pulse) thus gives Y true. The all-true signal assignment is one witness of feasibility. This uses A as a witness in the proof, with no privileged name in the algorithm.

**Why the others fail.** On the saved choice both inputs of the deferred candidate are seeds. Giving a different single signal cannot force a seed, since no production has a seed as its output. In the second comparison P has just one nonshared input G. No member of O is a G signal or a helper for its first advance. The first advance needs two different seed names, and each successive one needs two distinct G signals. Providing one true signal can give at most that one member of this sequence, and u itself is excluded from the search. Hence it cannot force the required G. This proves the claim for the original thirds and for every single signal tried on its own.

A private name z opposite a merely rules out both its input letters being true. The finishing knot is automatic. Whenever the query has an extension, the least signal closure already obeys that negative restriction. So no new positive requirement follows. This reasoning also covers an unfinished private claim. Giving b opposite a is precisely the sector already used. These arguments exhaust the larger search and apply at both signs. Requiring the probe to differ from a is important. The other sign on a private name could force its own output.

The proof uses the actual earlier sequence and the stipulated two candidates at an unclaimed H step. It has no obligation that these two candidates be presented together in every fair order. A comparison made later must check the vacancy of the target separately. The rule for writing births was never changed.

## The inference itself is a binding

Write T = 2ᵐ, m ≥ 2. Take in order a, the initial A, the m earlier selected products from 1 to T/2, and the arriving input Y at T. These **m+3** names exclude only the two words whose first and last letters agree and whose interior letters are opposite. They therefore give a knot. In the very next use, replace Y by V at the current guide and X, the new product itself. These **m+4** names give a knot of exactly the same form.

To see necessity and sufficiency at fixed a, keep unobserved G, H and V seeds false. The earlier guide V signals then cannot be forced. Thus none of the measured earlier X products can be forced from other observations. Nor can the current V be forced without being given. The first advance of each selected product needs its own arrival. Every following advance on the way to the next arrival depends on that step. The sole way of deriving Y from the displayed inputs is to have A and every earlier X true. The sole way to derive the new X also needs the current V true. The actual producers are unique. Setting unforced signals false in the least closure witnesses all other combinations. The two signs of a give the claimed pair. The relation is nonempty, and forgetting any letter leaves every remaining word free. Its sources have the [common finite-change witnesses](../PRODUCT-HELPER-20261211-001/logic/proof.md#finite-changes-at-one-solution).

Omit either knot of one advance carrying a product to the next arrival. With that implication gone, both signs of the missing word can be realized at either width. There are T−1 advances and two knots apiece. Omitting either knot of the final meeting frees just the wider reading. The narrower one already exists. Omitting the production of the first observed X leaves these restrictions intact since it is measured. Omitting the rival's production does likewise. These are controls on logical dependence, with no claim that a damaged roster can itself grow.

The narrower and wider observations explain the successful test. They do not have to be located ahead of time to run it. They use an increasing number of earlier products even though only one extra distinction is tried at a time.

## Checks

The pilot took 0.41 seconds. The final check took 9.36 seconds under a 768 MiB cap with peak use under 33 MiB. Both actual starts, the two saved comparisons and a further size, and the meeting challenge through 128 give 18 cases. Earlier names were shared by identity. The exact check varied the input, the extra name and both signs against the original not-all-equal knots. For the small scan a permutation with seed 564193 and the reversed maker order gave the same results after renaming back. The independently run original scan and retained scan agreed. The full unmarked reader checked the last four writes and the actual offers. In the saved comparison the new names are numbered by the original writer before reordering and hence differ from the [chronological numbering](replay/replay.md).

| T | Comparison | Input reading width | Product reading width | Individual omissions freeing the product reading |
| --- | --- | --- | --- | --- |
| 4 | Both | 5 | 6 | 8 |
| 8 | Both | 6 | 7 | 16 |
| 16 | Both | 7 | 8 | 32 |
| 32 | Two meetings | 8 | 9 | 64 |
| 64 | Two meetings | 9 | 10 | 128 |
| 128 | Two meetings | 10 | 11 | 256 |

For every listed reading the checker enumerates every word on the actual knots and checks the exact exclusions with knotlab. In every case the initial A is the **only** successful original third. The unrestricted scan can find other names but selects only the same eligible candidate. This is an exact comparison, not a sampling frequency.

```sh
prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B research/CANDIDATE-BINDINGS-20261211-001/extra.py 7
```
