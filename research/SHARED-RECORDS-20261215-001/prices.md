# Four simultaneous doubles, with prices

[Chosen comparison](design.md) · [Proof for arbitrary numbers](matching.md) · [Forward replay](permute.py) · [Exact prices](permutations.json) · [Independent replay](replay/README.md)

At one reached comparison we can vary two earlier associations independently. Which one is used first does not change the price of either preparatory single. A particular later pair can meet only on one of the four alternatives. Two separate later payments also distinguish that alternative from the other three. The difference between the joint trial and the two separate payments matters for the free-growth question.

## Preparation

Start with names 1 through 8. Number new sixes in order, beginning at 9. Pay (1,2), (3,9), (4,10), (5,11), (6,12), (15,21), (16,22). Four intact issues start at 27,33,39,45. Index them 0 through 3 in that order. Pay the least two names in each, permuting the order of these doubles. Call the four new sixes by their least members 51,57,63,69 in their actual birth order. Keep them intact.

Pay the next two members of each older group in turn with outsiders, using (29,17), (30,75), (35,81), (36,87), (41,93), (42,99), (47,105), (48,111). Each remaining older pair is still together with every new issue in the part of size 80. The two pairs set aside during the earlier preparation still compete, so there are 84 names. Each of the 24 choices has the same living names, menu and prices at this cut. Every prefix has the same prices for its designated payments and their origins, although the earlier doubles have different payer origins.

* Through 19 by name the probability of any one specified path is $1/127183290261943533396778954689100117916516352000000000$.
* Through 19 by the two payer origins at each step it is $81/2683494862839327125115564477440$ for each specified order. An actual record containing **those earlier origins** can distinguish the orders immediately. The prediction comparison withholds the assignments.

On separate copies let any of the four new issues pay one member with 117, then try the least surviving member of one of the four older pairs with 123. For each issue exactly one older pair refuses, the one it came from. The new single costs $1/3318$ by name or $6/553$ by origin. Each positive trial costs $1/3564$ by name or $1/297$ by origin given the first payment. All 24 tables of the sixteen tests are different on the single fixed matching. This tests the predictions made for particular living roles. It does not require 24 different unnamed structures.

## One actual continuation among four assignments

Independently exchange the order within the first two doubles, and within the last two. On each of the four histories use (51,117), (63,123). The two steps together cost $1/11825352$ by name or $2/18249$ by origin conditional on the comparison cut. The part sizes are now 2,2,2,2,84 on all four histories. Name 37 is free to pay outside its older pair exactly when the first order is unchanged. Name 49 is free exactly when the second is unchanged.

| Double order | (37,49) | (37,129), then (49,135) on a separate copy |
| --- | ---: | --- |
| 0123 | 1/3818 | 1/3818 then 1/3888 |
| 0132 | refused | 1/3818 then refused |
| 1023 | refused | first refused |
| 1032 | refused | first refused |

The prices are conditional named probabilities, given the preceding payments. The two origin prices for the singles are $6/1909$ then $1/324$. The joint origin price is $2/1909$ when offered. For a refusal the same two living inputs are present. After the first refusal the rest of that comparison is not attempted. For the whole successful history from one eight by origins the joint case costs $27/7790485467373488939016715342338673920$. The two singles cost $1/31161941869493955756066861369354695680$. These are particular records with all outside competitors included. Many other histories are possible.

**Change the information given.** In the full named missing relation one query can test an entry of the association. Make just one older pair equal and all others opposite. Make just one prospective child mixed odd and the others mixed even. Use a spare group to fit the total. The word is missing exactly when those two designated groups are unassociated. This richer reading changes the prediction problem. If instead all whole new issues may be renamed, simply permuting the newer sixes carries one table to any other. The 24 predictions are relative to the reported origins.

**Discharge.** Instead, from the 84 names, take (51,117), (57,123), (63,129), (69,135). Every assignment works. Identical complete missing tables result across all 24 histories on exactly the same currently living names. In particular the original double association is no longer recoverable from the current restriction. With observations beginning after discharge, no subsequent free draw distinguishes the earlier orders. Seeing which older pairs separated at each discharge payment would already disclose the associations.

## Simpler mechanism and checks

For the finite paths an ordinary competitor stores living siblings, parts, and the association of each pending older remainder with the issue made by its double. No word assignments enter its draws. Keep that older group exempt from the usual two-survivor separation until the issue pays outside, or an outside payment leaves only one older member. In the first event reinstate ordinary splitting on the older group, including an immediate split at two. In the second separate the untouched issue. Cancel the association in either event. All competitors in each part remain possible. This reproduces the full menus and prices throughout the tested paths. The replay implements only the cases used here. No claim of a complete replacement law is based on those paths.

The main replay compares this ordinary update against the complete projected missing relation step by step. It checks both slot multiplicities and menus. In the original relation an offered pair has a common remainder admitting both old orientations of one sum. At each payment the program keeps only those fresh words for which every allowed old filling is missing on that remainder. The full menu comes from differences of exactly two letters. Identity of the reduced tables checks the discharge. The independent computation works backwards from the choice of pair. For offers in a part of size $s$ at population $N$, each unordered pair costs $2/[N(s-1)]$. For an origin record multiply by the number of candidate pairs within the two indicated current groups. All choices differ only by consistently transported slot identities. Refusals still have competitors. There is no stop on any prefix.

At repository root run `python3 -B research/SHARED-RECORDS-20261215-001/permute.py`. The identity order including the four-by-four probes took 0.19 s and 50,356 KiB under a 512 MiB cap. The estimated 24-order cost was about 5 s, or under 46 s with a factor of ten for variation. The replay drops intermediate search caches between orders, retaining the reduced tables for exact comparison. It finished in 4.16 s and 170,364 KiB. All 384 probes, all 24 discharges and both comparisons on the four independent swaps were run.
