# Equal word counts and equal menus can give different free births

**Claim.** At arbitrarily large matched cuts from one eight, take a uniform eligible first name and then a uniform legal partner. All immediate offers can be matched. So can all part sizes, the sizes of the interchangeable groups inside each part, and the exact number of missing words on the whole system. The probability of a specified **increase in the number of parts** is zero in one case and tends to 15/608 in the other. This is conditional on the two prescribed preparations. Their common deficit grows. The comparison tests the effect of arrangement at equal restriction.

The previous [matched 22 and 42 comparison](../../PRODUCT-REUSE-20261219-001D/PRODUCT-REUSE-20261219-001D-P001_parts/proof.md#stronger-control-with-the-same-sizes-inside-each-part) already separated free draws at equal group sizes. Here even exact cardinalities and the number of pairs admitting two odd answers agree. We do not assume the earlier arrangements or the choices of payers leading up to the cut are unmarked histories of the same kind.

## A family produced by the law

Use the [first five payments](../../NEEDED-CHOICES-20261219-001B/NEEDED-CHOICES-20261219-001B-P001_choices/proof.md#preparation-from-one-eight). There are four actual mixed sixes of odd total and two separate opposed pairs. Apply the [nineteen payments](../../OPEN-PRODUCTS-20261219-001B/OPEN-PRODUCTS-20261219-001B-P001_return/proof.md) to any of these sixes, and repeat on either output. A terminal is a six still available as an input. Its family consists of the terminals descended this way from the same one of the four. For any four positive sizes n₁ through n₄, put k equal to their sum. There are k−4 applications and

    N = 28 + 76(k−4)

living names. The odd-or-constant eight and its update have never changed.

The terminal part consists of k mixed sixes. In each family at most one is odd, and the total is odd. Indeed the ordinary integer sum of the two children is the earlier sign. Conversely all locations allowed by these rules occur, with every mixed word of each sign. The order of processing families and the choice of which terminal to replace within each have no effect on this description. A family is used here to describe the missing words. The law is not given an ancestry test.

All the 6k names are in one complete part. To reverse two names in different terminals let one terminal be odd and move that odd sign to the other. Keep the untouched five letters on each side mixed. To reverse two names within a terminal, keep the remaining letters mixed and fit the total in another group. This uses the criterion that the two payer orientations must succeed at the same exterior. Within the terminal part two terminals can simultaneously be odd exactly when they are in different families. Use a third family to fit the total.

Each replacement also leaves two independent opposed pairs and three independent 22-name reader factors, each with mixed 5,5,6,6 of odd total. This follows from the [reader restoration](../../../research/OPEN-PRODUCTS-20261219-001/reviewB/bypass/report.md). Inside each such factor a reversal between groups changes two signs, and one within a group preserves its sign. Mixed remainders can be chosen in all cases. No different factors can pay together since each has fixed total. Thus the parts are exactly as stated. All N names are eligible.

These are also the actual interchangeable groups of individual names, in the sense that transposing any two within the group preserves the table. A transposition between terminal groups fails on a word with the chosen name the only one in its group bearing a one, and the other group even with a zero at the chosen position. The other terminals can be even. A reader group likewise can have one exceptional letter exchanged with the majority letter in another group, fitting total elsewhere. A swap between parts can change their totals, choosing differing letters by the independent factors. Hence the interchangeable names are neither split into smaller groups according to storage order nor joined because their groups have equal size.

## Exact counts

Let eⱼ be the sum of the products of sizes over j distinct families, counting each subset once. Permitted lists of terminal signs number e₁+e₃. The number of pairs of distinct terminal groups that can both be odd is e₂. The number of **actual terminal words** is

    L = 32 · 30^(k−1) e₁ + 32³ · 30^(k−3) e₃.

A mixed six has 32 odd and 30 even words. The independent reader factor has R = 30² · 62²/2 words, since a mixed five has 30 words equally divided by parity. The number of whole missing words is therefore

    |H| = 4 · (4R³)^(k−4) L.

The factor four outside the power counts the initial two opposed pairs. On the product of mixed groups with just the single required overall parity, the denominator for the retained fraction is 4 · (4(2R)³)^(k−4) · 62^k / 2 when k>4. The last halving uses a mixed five. Thus the deficit is 3(k−4)−1 + log₂(62^k/L) bits. On giving the part totals separately, only the terminal deficit remains, namely log₂(((62^k−(−2)^k)/2)/L). Both grow linearly in these examples. The raw fraction |H|/2^N is a third quantity. The equal counts below match all of these references between histories at a given k.

## What every payment can do

We need only the *change* in the number of complete parts. A payment inside an independent part of size at most 22 can give at most 26 names there and every resulting part has at least two names. It can gain at most 12 parts. Include these draws at their full prices.

Inside the terminal part distinguish three cases. Use the [complete menu criterion](../../../research/MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus). In a cross the two five-name remainders must be mixed since the spent letter can have either value. For the same reason the two old signs must allow a simultaneous reversal. If the two five signs are r,s and the new mixed six has sign z, the old signs sum modulo two to r+s+1+z.

* **One double, no gain.** For a payment inside one terminal write r for the remaining four's sign. The original sign is r+1+z. On the subset of words with mixed remainder the original restriction applies simply with this substitution. Both orientations work. Even if some additional words have constant remainder, this subset suffices for a complete menu. To reverse one name in the four and one in the new six, leave mixed survivors on each and preserve the old sign. For a reversal between either and a different terminal, use the original choice moving a single odd sign between the two old terminals. For two unaffected terminals make their old reversal and fit the changed group separately. Reversals internal to a group work by leaving two opposite letters there. Hence no split.
* **Different terminals of the same family of size m.** Both old sign orientations must work, so they are 01 and 10. The other m−2 members of that family are independent even sixes. The two fives and new six form one independent mixed group collection of even total. The remaining three families have even total and still at most one odd each. These three families form one complete part. Across families use 00 and 11 with all others even. Within one family use 01 and 10 with a second family odd. The mixed 5,5,6 also form one complete part since they have only a total to fit. These requirements suffice for both old restorations. The gain is **m−1**.
* **Two families of sizes m and n.** All other terminals of the two families must be even. Otherwise at least one orientation would give two odd signs in one family. They contribute m+n−2 independent sixes. The untouched two families and the two fives and new six have even total. Both old orientations then always work. The three new or shortened groups can absorb either parity, with no remaining restriction beyond mixedness and total. This gives one complete part. For a reversal within one of the remaining families move its odd sign, and for a reversal involving different families use the same exchange. Between one terminal and a flexible group change their two signs and fit the total in a second flexible group. Reversals within the flexible groups work directly. The gain is **m+n−2**.

In the last two cases independent even sixes really are complete parts, since an internal pair can reverse while the other four letters mix. The listed products factor, each with its own fixed total. There are no other gains hidden by our classification.

## Match the first three counts

For each integer u≥1 take the four sizes

    u · (11,1,6,6)      or      u · (10,2,9,3).

These are pairs of deviations from six, (±5,0,0) and (±4,±3), before scaling. Equal sums of squares 25 = 16+9 give the same e₂ and e₃, as direct expansion also shows. Respectively e₁, e₂, e₃ are 24u, 191u², 564u³ in both cases. This matches the count of terminal pairs that can be odd together, every earlier count in the measurement above, and even the distribution of the **number** of odd terminals across words. The eligibility and part descriptions match up to a permutation before the draw. Which pairs are permitted to be odd together still differs.

Ask whether at least **18u−2** parts are gained. Even the smallest threshold is 16, beyond what any independent side part can give. The largest two families in the first setting sum to 17u. Nothing qualifies. In the second setting just the families of 10u and 9u qualify together. All gains within a family fall short. Counting both orders, the answer has exact probability

    2 · (60u/N) · (54u/(144u−1)) = 6480u² / ((1824u−276)(144u−1)).

Here N counts every competing name, while 144u−1 counts exactly the legal partners of a terminal name. The probability tends to **15/608**. At u=1 this is 180/6,149 against zero for gaining at least 16 parts from 1,548 names. At u=2 the corresponding price is 2,160/80,647. The difference survives erasing every ancestry label. A renaming of a whole word table would preserve all these prices.

## Secondary control

With k≥20 divisible by four, put k−3 terminals in one family and one in each of the others. Compare four families of size k/4. For a gain of at least k−5, only the concentrated arrangement succeeds, and every crossing of distinct terminals meeting the largest family qualifies. Its price is 36(k(k−1)−6)/(N(6k−1)), tending to 3/38. Here e₃ differs, so matching the numbers of words requires the primary test above. No supplied family allocation, ordering of returns, threshold or name of an input is inferred from mere compatibility.

[Arithmetic check](../../../research/OPEN-PRODUCTS-20261219-001/word_price.py) · [exact sizes and prices](../../../research/OPEN-PRODUCTS-20261219-001/word_price.txt). The pilot tested the smaller size of each comparison in 0.03 seconds. Doubling the cases and integer lengths projected under 0.15 seconds. The run took 0.04 seconds under 128 MiB. The independent check uses restorations rather than relying on these arithmetic formulas.

## Does the average explain the distinction?

The [independent mathematical review](../../../research/OPEN-PRODUCTS-20261219-001/reviewC/report.md) adds a sharper control. A payment on an opposed pair replaces it by a single even six. A cross in a reader leaves mixed groups of size at least four with just a total. For a double there, the remainder has at least three letters. Restricting it to mixed words still permits all reversals needed for one complete part. A reversal inside a triple can use two opposite letters. A reversal involving one of them can leave the other two opposite. Thus these other payments gain exactly zero parts.

Let q = 72/(N(6k−1)), the price for one unordered pair of different terminal sixes to supply the two payers. The within-family contribution to the mean gain, divided by q, is half the sum of m(m−1)² over family sizes m. The between-family contribution is the sum of mn(m+n−2) over unordered pairs of family sizes. Adding gives

    k ∑ m² − (∑ m³)/2 − k² + k/2.

The two primary preparations have the very same ∑ m² = 194u² and ∑ m³ = 1764u³. **Even the mean gain agrees.** The large changes occur at different rates. A limited explanation suffices here. All that constrains the terminal signs is a single odd total and a list of pairs forbidden to be odd together. The identities of those pairs would already supply the grouping. Only their number was matched.

The [separate finite reconstruction](../../../research/OPEN-PRODUCTS-20261219-001/split_check/report.md) reproduced every terminal payment type at u=1 and u=2, including permutations, and at the two secondary sizes. Direct comparison with eleven types on actual words after one replacement exposed a pilot weight error. It was fixed before the registered larger cases and both methods then agreed. The four-family proportions support an unmarked distinction in a free draw. They are chosen proportions, without evidence of their frequency in a freely continuing history.
