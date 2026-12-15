# A shortcut for each history and none for all of them

[Literal replay](fixed.py) · [Exact results](results.json) · [Independent check](../review/fixed.json)

Use the [00 preparation](../../RENEWED-USE-20261214-001/replay/check.md) and the fixed final meeting from the [36-class calculation](../../RENEWED-USE-20261214-001/census/results.json). The first payment is 35 with 36. The second uses the new 81 with 18. Allow any intervening draw. The last proposal is 87 with 75. We watch 6 with 19. Each comparison holds the intervening payment fixed. To score, the watch must still be available just before the last proposal and disappear at that proposal. Using 27 instead of 87 must be legal and separate no old survivors. In another replay, using 27 instead of 81 at the second draw must leave the very same watch available immediately before and after the last proposal.

## Where the difference in chance comes from

Change the opening to 35 with 41, keeping the other names fixed. The second payment now separates nothing. Compare the chances of the **same later event** under unrestricted drawing in each history. Require all the later comparisons on both routes. Only this comparison of chances allows the earlier separation to be absent. Each row begins just after the two specified draws.

| First payment | Possible intervening pairs | Intervening pairs scoring with the fixed last proposal | Exact chance over the two remaining draws | Per million |
| --- | ---: | ---: | ---: | ---: |
| 35 with 36 | 1,892 | 412 | 24683/222706120 | 110.8322 |
| 35 with 41 | 2,016 | 452 | 105971/1062194952 | 99.7661 |
| 35 with 46 | 2,016 | 452 | 452113/4552264080 | 99.3161 |
| 35 with 51 | 2,016 | 452 | 452113/4552264080 | 99.3161 |

Multiplying each entry by $1/(1540\cdot1770)$ pays for the two specified opening draws. All legal choices are charged, including choices that spend the comparison six. A qualifying intervening draw is followed by one particular payment at its cost in its own part. No rival is charged to the actual history.

**One intervening payment reverses the comparison.** With 35 and 36 first, 37 and 38 can meet only each other after draw two. Their chance to pay is $1/32$. With 35 and 41 first, either name can still meet all 63 others. The same payment has chance $1/2016$. In both cases it issues a separate six and leaves the other 62 together. The same last proposal costs $1/2074$ and loses 6 with 19. Both older comparisons pass. The full contributions from this one payment to the last two draws are $1/66368$ and $1/4181184$, a factor of 63.

The original route gains $31/2090592$ from that one payment. All other intervening payments together contribute $-14146633/3760170130080$ to the difference. In chances per million these two differences are $+14.8283$ and $-3.7622$. This subtracts contributions at full weight, with no resampling. Thus the original opening wins overall despite having fewer successful intervening payments. This attributes the change for the separated pair to its menu. Other conditions and opportunities also changed with the opening.

## Why we cannot choose one first alternative in advance

Of the 412 actual scoring interventions, 393 still work with 35 and 41 first. All 19 missing cases spend 41, already used on that alternative. The same calculation holds separately with 46 or 51 in its place. The three choices together cover all 412. None of the three pairs of choices suffices. For example, 41 with 46 is itself a scoring intervention after 35 with 36. Each proposed substitute paying one of those names first makes that exact intervention impossible.

There is a stronger check against **any** single fixed first alternative. It must leave all the inputs to all 412 interventions available. Exclude them, the mandatory later payers, the watch and the intact older six from the 56-name menu. Only 20, 24, 25, 26, 35 and 36 remain. All 15 possible first payments among them keep the first part together and **all 15** separate surviving names at the second payment. Thus no one first payment avoids the earlier loss and reproduces every successful continuation on its actual inputs. This is a difference in which choices can be made in advance. It supplies no individual history in which every alternative fails.

## Verification

The calculation starts from the seed, forms each actual allowed relation by conjoining the next eight-name knot and forgetting both payers, and tests pair flips directly on the missing relation. It uses the [literal allowed-state implementation](../../SECOND-KIND-20261214-001/referee-R1/literal_fibers.py) through the [earlier replay](../../RENEWED-USE-20261214-001/replay/check.py). Names that survive from a common issuance can be exchanged in every primitive requirement. Fix all marked names before grouping the intervening pairs, expand each outcome to the actual named pairs and verify the total intervening weight is one. The independent review reconstructs the same comparison from the physical histories.

Run from the repository root with Python 3.

~~~sh
prlimit --as=805306368 -- timeout 240s python3 -B research/TOUCH-THE-CHANGE-20261214-001/replay/fixed.py
~~~

The pilot with --pilot selected every tenth class and the separated pair in each opening. It took 6.8 seconds, projecting about 70 seconds. Two full runs with six classes per batch took 48.3 and 48.1 seconds at under 180 MiB peak resident memory. All four price and coverage tables reproduced. The second run records the 15 opening comparisons in detail and verifies the signed decomposition above.

## Independent cross-check on the equal sizes

The [two settings of the same 01 preparation](../counts/check.md) give different chances even though each full relation has exactly 735,550,371,763,200,000 missing words. [Direct calculation](equal.py) · [The two replays](equal.json)

I checked the count by building the complete permitted relation of each history and counting the missing assignments over the surviving names, including variables absent from any reduced expression. With 18 and 51, then 24 and 81, the watched meeting is 6 with 25. With 24 and 75, then 18 and 81, it is 6 with 19 under the same matching. Both are possible before the next draw. Paying 27 with 35 saves the first and removes the second. Paying 27 with 64 removes the first and saves the second. Each of the two payments has chance $1/1952$ in each history. These individual comparisons check that the changed chance concerns actual losses. The [complete paired count](../review/positive.json) also checks every other possible draw.

Run equal.py from this directory with the same limits and a 30-second timeout. One history with --pilot took 0.07 seconds. The projected 0.14-second check of both took 0.11 seconds and less than 34 MiB.
