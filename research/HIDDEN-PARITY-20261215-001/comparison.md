# Two payments that made two groups

A six first pays twice in one meeting. Call the four it leaves R and the new six U. Spend two more of R singly with outsiders, keeping all of U. From that point the same spare name can pay with **any** remaining member of either group in the small example. Now let one such payment occur. The other group loses its outside offers. A third, unrelated six can pay without causing either restriction.

[Design and literal names](design.md) · [Local proof](orders.md) · [Forward check](choices.py) · [Exact receipt](choices.json)

## A first control

First take (1,2),(9,10),(11,3),(12,4). R now consists of 13,14 and U is 15 through 20. In the next table take the indicated fifth meeting, then try each later pair separately. The entries are probabilities of whole records of origins from one eight. The common prefix has probability $3/836$. The literal five-payment histories cost $1/11629094400$ each.

| Fifth | Through five | Then (14,6) by origin | Then (16,6) by origin |
| --- | ---: | ---: | ---: |
| (13,5) from R | 1/9614 | 1/942172 | 0 |
| (15,5) from U | 3/9614 | 0 | 9/672980 |
| (21,5) from elsewhere | 3/9614 | 1/201894 | 1/67298 |

The same literal names are alive in each trial. After payment five the permission parts have sizes (6,22), (2,26) and (28), respectively. The two tests succeed after each fifth meeting in one permanent part or when a group that paid twice at once is simply exempt from separation. Ordinary living siblings already refuse (13,5). In that rule a group separates when only two remain. These are different mechanisms, even though a compulsory pair alone was insufficient to separate them in [the earlier comparison](../LOST-ORIGINS-20261215-001/siblings.md).

## Match even the survivors of each issue

In the second preparation take (1,2),(3,9),(4,10). Pay twice from birth 2 in one meeting and twice from birth 3 in another. In order 0 the payments are (15,16) then (21,22). In order 1 reverse them. In both histories pay (5,17),(11,18),(6,27). Every payment so far has the same number of competitors as its counterpart. All current names, their births, their ages, their numbers of surviving siblings and which groups have paid twice at once are identical. The order of the doubles, hence **which issue came from which double**, differs. The current permission part sizes need not match after (6,27).

| Before trying (12,19) | Order 0 | Order 1 |
| --- | ---: | ---: |
| Eight payments by literal names | 1/1373598860046336000 | same |
| Eight by origins | 5/350487984 | same |
| Sizes after payment eight | 2,2,36 | 2,38 |
| Next specified pair conditional on this prefix | 0 | 1/740 |
| Complete nine-payment record by origins | 0 | 1/8645370272 |

In order 0 name 27 comes from the double of 15 and 16. Paying it with 6 leaves 19 and 20 unable to pay outside. In order 1 it comes from the other double. The later choice (12,19) can now occur. The six available slots in that origin pair give $6/740$ conditional probability. The difference in part sizes also rules out equality of the resulting offers under any renaming.

**Failed control and declared repair.** Both prescribed intervening controls using 7 failed in both orders. The pair 7 and 8 had separated already. See the [additional test](substitute.md). Keeping the common payer 45 instead, use 33, from the other double. On both sides this is legal, the test pair is then refused and **the entire missing relations agree**, with the identity on current names. Using 39 instead keeps the difference. After it, the complete ten-payment origin record costs zero against $9/1949530996336$. These interventions are the same in both arms but have different prices in the two arms because the menus already differ. Equality after the use of 33 shows the earlier difference can disappear. This experiment cannot establish that a particular mark is necessary for any implementation.

## Calculation

At every step construct the complete menu by simultaneous differences of two letters in missing words. The enumerated pairs have mass $(1/d_1+1/d_2)/N$ when offered, where the two legal partner counts are $d_1,d_2$ and $N$ includes all parts. The receipt also gives the positions of ones of one witness where offered. Within one six every choice of the same remaining number of names can be matched by permuting that issue, preserving past expenditures and continuing consistently. Multiply by available slot counts for an origin record. For the three ordinary rules start again from one eight with the same charges and the indicated detachment rule, recomputing all menus. The receipt stops on the first refusal, even when it is a control. No free selection is conditioned on avoiding another meeting.

Run `python3 -B research/HIDDEN-PARITY-20261215-001/choices.py` at the root. One example on all four rules took 0.02 s with a 512 MiB cap. Allowing 16 examples, twice the length and ten times the work per draw suggested under 7 s. After retaining the failed controls the full comparison took 0.09 s, 21,140 KiB. A shared reduced table for the missing words, with identical ordering by current names and distinct successors, tests literal equality. The two legal (45,33) histories return the same root. Distinctness in the other comparison already follows from the offers.
