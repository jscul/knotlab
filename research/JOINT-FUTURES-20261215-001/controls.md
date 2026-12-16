# What can distinguish two readings?

[Fixed comparisons](principle.md) · [General theorem](products.md) · [Primary receipt](questions.json) · [Arity checks](boundaries.json) · [Independent review](review/foundation.md)

In each comparison use **one** matching throughout. Assign a fresh name by its place in its issue. All prices use the uniform eligible first name followed by the uniform legal partner. A requested pair absent from the menu contributes zero, including if the process has stopped. An unordered offered pair costs the sum of the two inverse degrees divided by the number eligible. Prices are for one literal named sequence unless origins are specified. Conditional comparisons start at the stated opening, counting all other offers.

## Three prepared controls

**Simultaneity.** Use four names with exactly 0000, 1100, 0011, 1111 missing. In the rival remove the last missing word. The two working pairs are 1,2 and 3,4 in both. Each can change at a fixed setting of the other, with even sign. No larger single group admits a complete class since that would permit all its pairs. The first table allows *both* pairs to change independently together. The other has no such setting. Of the 31 questions including the empty one, 9 versus 5 are true. All four differences use two groups. A test is to spend one of the pairs and try the other. Only the complete product permits both. In either case the first free payment must spend one of those pairs. With q fresh names, they can all meet one another on the new odd class. The other old pair can pay only on the complete product and cannot meet a fresh name. Hence the anonymous event that the next two payers both come from the fresh issue has probability **q/(q+2)** on the complete product and **one** on the three-word rival. With six issued these are 3/4 and 1. This is a difference on a free draw under a stated weighting, on supplied relations.

**Even requirements.** Let all even words be missing on four names in one comparison and all odd in the other. If no parity is specified, every choice of disjoint groups works in both. An unmarked letter or one unspecified sign fits the total. Four questions including an even requirement distinguish these relations. In particular, ask for an entire even class on all four. The [literal sequences](boundaries.json) realizing this request at q=4 and q=6 have 10 and 16 payments. Both histories permit all but the last. The last can finish only on the even preparation. This tests the need for the even reading on the class of admissible starts. It gives no separating pair of unnamed eight-name histories.

**How short can the distinguishing sequence be?** The [review](review/foundation.md) gives a lower bound for these parity preparations on any even number N of names. Until every original name has been used, at least one untouched letter in the backward question can fit either total parity. At most two new originals can be spent per payment. Thus fewer than N/2 payments cannot distinguish the two languages. Requiring one even class on the whole list does distinguish, and has an implementation by the theorem. Together with the upper bound this gives linear worst-case length at fixed even q for **named feasibility** on general admissible starts. It does not bound the first price difference or apply the lower bound to the narrower grown class.

**No general recovery of the entire relation.** On six names use 000000 and 110000 missing. Add 001111 on the rival. All have even total. The extra word differs at four or more places from either of the others. No positive product of nontrivial parity groups can use it since it has no two-letter change. Every question agrees, although the cardinalities differ. Both starts permit the first pair. It is the only payment and ignores that extra isolated word. Their continuations after it are identical. This example and all earlier countermodels here are supplied. The theorem does not settle whether the reachable eight-name class always allows complete recovery.

## A pattern grown from one knot

Start with the eight-name law. Pay (1,2), (3,4), (9,10). Write A for 5–8, B for 11–14, U for 15–20 and V for 21–26. Each of the three payments is legal. Compare under the map fixing the two fours and exchanging U with V in order. This is the [existing interchange control](../COMMON-SETTING-20261215-001/small/README.md). Direct projection was checked on every tuple of group weights. The total must be odd. U and V must mix. A must mix or U be even. B must mix or V be even.

For every nontrivial marked set test one class at a common exterior, first freely signed, then required even when of even size. Names still living within one birth are interchangeable. Holding the numbers of marked places in each group fixed, enumerate every possible count of ones on unmarked places of each group. At that same setting require all marked weights of the selected parity, and weight each set of four marked sizes by the product of its binomial multiplicities. This counts sets, not draws.

| Size | Marked sets | Different free answers | Different even-required answers |
| --- | ---: | ---: | ---: |
| 2–4 | 6,175 | 0 | 0 |
| 5 | 15,504 | 384 | inapplicable |
| 6 | 38,760 | 1,632 | 1,632 |
| 7 | 77,520 | 3,104 | inapplicable |
| 8 | 125,970 | 3,560 | 3,620 |
| 9 | 167,960 | 2,160 | inapplicable |
| 10 | 184,756 | 360 | 0 |
| 11–20 | 431,910 | 0 | 0 on even sizes |

Thus among 1,048,555 candidate sets the two comparisons differ on 11,200 free and 5,252 even-required sets. The first free discrepancy uses 5,11,12,13,21 versus 5,11,12,13,15. With three B letters marked, B can be made constant in a full class. At that setting if the fifth name is in V, changing it with 5 changes the V parity. Both words cannot be missing. With the fifth name in U, hold V mixed even and keep opposite unmarked letters in A and U. All that remains is fitting the required odd total. This proves the distinction directly.

Pay (5,11), (12,13), then (21,27) versus (15,27) under the matching. Each named prefix costs the product of 1/190, 1/276 and 1/378. Try the identical pair (33,39). It is refused on the first continuation with **340** other offers and permitted at **1/496** on the second. The full second named sequence costs **1/9,831,870,720**. No missing-word observation is needed to execute it, although the choice of a sequence to try was ours. This is a broken correspondence within one state. Identity still matches that state to itself. There is no difference in its anonymous free law from itself. The size-five minimum applies to one group under this specified interchange, without claiming minimality over requests involving several groups.

## Checks and boundaries

The [finite audit](questions.py) tries all 742 nonempty missing lists on four names with no single change. With the first pair spent at q=4, 418 give nonempty successors. For every one of the 579 questions on the resulting six places it compares literal allowed completions with the proposed old requirement. An impossible update gives no true successor question, including the empty one. All **429,618** comparisons agree. The test includes every possible payer choice by renaming the starting relation. At q=4 and 6 all **33,498** requests on four, six and eight old names compile back to themselves. That is a structural check of the constructive algorithm. The [separate replay](boundaries.py) checks actual projections at each payment of the marked countermodels.

At q=2, missing 010 and 100 versus 010 alone show the failure of the converse. At q=3, use the two complete parity classes on a triple. A global letter reversal matches the registered questions on the two preparations, since every fixed even requirement concerns an even number of names. Yet (1,2),(3,4),(5,6),(7,8),(9,13) succeeds only on even entrance. This record costs 1/11340 there. [Why size and law matter](products.md). Canonical checks use the actual complements of each supplied example. The first receipt orders them as the two four-name simultaneity controls, the two four-name parity controls, the two six-name isolation controls, the two starts for q=2, then the q=2 primitive, the pure odd six, the q=4 primitive, and that primitive with all four inputs permitted on constant issues. The second receipt includes both q=3 starts and its primitive. The original eight-name primitive was [already checked](../EIGHT-MAKERS-20261211-001/seed/primitive.json).

The pilot used 16 starts and 9,264 comparisons, taking 0.07 seconds at 14,512 KiB. The larger check scaled to 742 starts, 33,498 structural tests, eleven canonical checks and the 20-name weight comparison, with estimates of 4, 3, 3 and 8 seconds respectively. It took 1.27 seconds and 23,116 KiB. Including the additional twelfth check of the enlarged primitive took 1.31 seconds and 22,576 KiB in the final run. The supplemental three-fresh case took 0.13 seconds at 15,572 KiB. Allowing 0.5 and 3 seconds for the longer four- and six-fresh cases, the combined replay took 0.20 seconds and 34,940 KiB. Both checks have a 512 MiB limit. Run from the root with

~~~sh
r=research/JOINT-FUTURES-20261215-001
for f in questions boundaries; do
  prlimit --as=536870912 -- python3 -B "$r/$f.py" | cmp - "$r/$f.json"
done
~~~
