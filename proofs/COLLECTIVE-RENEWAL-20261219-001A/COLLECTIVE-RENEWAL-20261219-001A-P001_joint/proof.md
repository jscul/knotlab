# Equal present offers and word counts, different rates after every turnover

**Result.** Compare two finite orders from one eight at the same cut. Match all present parts, the interchangeable groups inside each one, their exact sizes, the whole menu of permitted pairs with all prices, the total sign and the exact count of missing words **inside each part**. The subsequent probabilities can still differ in their leading coefficients. More strongly, a statistic of actual payments separates the two preparations with probability approaching one as the preparations grow. It works arbitrarily late after every opening name has paid.

The [earlier family comparison](../../OPEN-PRODUCTS-20261219-001C/OPEN-PRODUCTS-20261219-001C-P001_renewal/proof.md) matched counts at the next draw. Earlier work also gave [remote readings with group sizes matched](../../../research/ONE-COMMON-LOSS-20261214-001/unmarked/paid.md) and [the observable used here](../../../research/ONE-COMMON-LOSS-20261214-001/checks/losses.md). The addition is the joint control of **local** counts and **remote actual payments**, with one growing part doing the work. All the growth after preparation chooses a uniform eligible first name and then a uniform legal partner, including every competitor.

## A matched preparation

Write M for a group required to have both letters in a missing word. A family of length k has k disjoint mixed sixes with at most one odd, and either total sign available. Different families are independent except for one combined total. To increase k by one use the [nineteen payments](../../OPEN-PRODUCTS-20261219-001B/OPEN-PRODUCTS-20261219-001B-P001_return/proof.md) on any terminal. They give two sixes with signs adding as integers to the input sign. Every assignment of that kind works. Two opposed pairs and three 22-name factors leave on every replacement independently of the result. Thus only the chosen family length increases. This is an exact identity at both input signs before coupling to the exterior.

For integer r≥1 first make 6r+2 ordinary mixed sixes. Pay once in the seed to get two. Four crossings between two intact sixes replace them with four intact sixes and put aside two opposed pairs, as follows by requiring both orientations of all four pairs. Repeat 3r times. Cross two of the sixes once, retaining their two mixed fives for parity balance. Reserve 2r+1 ordinary sixes including the new issue. Divide the other 4r into r batches of four input families. Use 98 replacements per batch to produce either list

    A = (1,3,49,49)           B = (2,2,32,66).

Use the same list in every batch for the main contrast. There are 102 terminals per batch. Before imposing the total, a k-family has

    30^k + 32k·30^(k−1) = 2·30^(k−1)(15+16k)

actual words. The products agree since 31·63·799²=47²·527·1071, with 799=17·47, 527=17·31 and 1071=17·63. Each five has fifteen words at each sign, so the common total halves either count exactly. Detached factors and their signs match individually. The payment counts and the global totals match, hence so do the large-part signs. This also matches restriction against references depending only on group sizes and the totals. The unconstrained family sign lists number 20,000 and 19,899 respectively. Relative to the same mixed groups with each part total fixed, each batch costs log₂(62^102/(16·30^98·1246797153)) ≈ 92.24 bits. No uniform cap on total cost is implied.

A spare ordinary six allows either sign to be fitted. A terminal can reverse one letter with that spare by taking its five remaining letters mixed and its siblings even. Every terminal therefore belongs to the same complete part. Swapping a terminal's sole one with another group's zero can spoil mixing, with spare groups fitting the total. The same test applies to each five and ordinary six. Across independent parts a swap can violate fixed totals. Inside each detached factor the [prior check](../../OPEN-PRODUCTS-20261219-001C/OPEN-PRODUCTS-20261219-001C-P001_renewal/proof.md) applies. Hence the matched groups are actual maximal interchangeable classes.

Every prescribed ordered payment in a part of size c has probability 1/[N(c−1)] on the whole roster N. Legality gives positive probability for each preparation. Even the individual prescribed orders can be paired at equal price by doing one return at a time, as checked in the independent derivation below. This does not price all histories reaching an unlabelled shape. The contrast begins at the matched cut.

## An unopened family's contribution

Use the [complete parts and group limits](../../../research/MANY-MAKERS-WIDTH-20261211-001/growth/proof.md) and [restoration identities](../../../research/EIGHT-MAKERS-20261211-001/proof/identities.md). Let λ in (3,4) be the positive root of λ⁴+30λ³+272λ²+288λ−5760=0. Put α=λ/4. Define

    a₂=0,   (λ+2s)aₛ=s(1+2aₛ₋₁) for 3≤s≤6,   a₆=1,
    wₖ = k(λ+12)/(λ+12k).

Track a usual ordinary collection with sizes three to six, and the wholly unopened families. Their only link to each other and the remaining predicate is the common total. Write A for the sum of their a and w weights, H for its opening value. Until the ordinary collection falls below its usual floor, they all remain in the same part by the spare-group test. Ordinary tracking by itself is exactly the established tracking with the families included in the outside predicate. Its initial excess over two per group grows linearly in r. Thus the [usual exit bound](../../../research/EIGHT-MAKERS-20261211-001/names/proof.md) is exponentially small in r.

On a payment from a k-family to any other block both values of its spent name must fit. Its remaining five must mix, all k−1 other sixes must be even and become separate, and either value now fits. The remaining five and fresh six are ordinary. Another family hit at the other end obeys the same rule. When the other input is in the arbitrary predicate, intersect its two sections as for an ordinary cross. Count each six separated as a real new factor.

A hit twice in one family or twice in one ordinary group can instead move that whole bounded block and its issue into the outside predicate. This preserves the description, since the restored payer sum is fixed by the issue. Other blocks are untouched. With k≤66 the conditional chance of either exceptional hit given service of the part is O(1/c), counting each first payer's at most 395 such partners. The weight error is bounded. A draw inside the outside predicate cannot remove the tracked blocks.

In the expected increment give one half to each payer belonging to a tracked block, then subtract the change from shortening that block. For an ordinary size s the subtraction is aₛ−aₛ₋₁. For a k-family it is wₖ−a₅. The half not credited on an outside payer can only improve this lower bound. By uniformity of both roles

    2s(1/2−aₛ+aₛ₋₁) = λaₛ,
    12k(1/2−wₖ+a₅) = λwₖ.

Thus E[ΔA | past] ≥ (λA−C)/N. This is the reason for wₖ. Counting an unopened family as k ordinary groups would miss the service that separates its siblings.

## An upper bound including every separated part

Use simultaneously the [wider accounting](../../../research/MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together). In each part assign aₛ to mixed groups tracked through single losses down to size three, wₖ to unopened families and 1/4 per remaining name. Denote the part weight by V. Use every fresh issue as a mixed group in this accounting. Its parity can be linked to a predicate on other names. The description is exact with mixed groups collected at totals, and an arbitrary predicate on those totals and the remaining names. On a single use the whole remainder must mix as both values of the removed name are needed. Its old group total can take both values at fixed remainder. A double puts the remainder in the arbitrary predicate, together with the fresh total. On a hit in one unopened family twice, transfer all its remaining names to that predicate. Separate each new opposed pair at weight 1/2.

For clarity, after extracting the independent pairs the other mixed groups need only be tracked by their individual signs in the wider bound. A group's remaining letters when one pays are forced mixed because each orientation is required at the same exterior. The new test then depends on that remainder only through its sign. A whole mixed group stays in one part, as internal opposite payers can fit either sign with its at least one other letter. All unopened families remain in the designated large part while the ordinary collection survives. Its wider description contains the narrower one, with additional restrictions on the other names. Ordinary remainders and fresh groups introduced by the narrow rule have the same individual weights in the wider one. The earlier ordinary launch can be followed in parallel ignoring extra groups later admitted. When no family remains, restart the exact ordinary count from the enlarged collection, which contains the continuing original. This distinction allows new ordinary groups when a cross opens two families.

For one service temporarily leave out each new opposed pair and each newly detached mixed-even six from an opened family. Charge the latter at its own group weight. For all other children together the change D in total weight from V is bounded. Away from double hits to one block it is one minus the two subtractions above, with 1/4 subtracted for an untracked payer. The latter contributes 1/2 per such name in the conditional drift numerator, no more than λ/4. Exceptional hits give O(1/c) error. Consequently E[D | service] ≤ (λV+C)/c. Splitting the remaining weight can only reduce its squared sum. The removed pieces add bounded squared weight. On the crossing draw that would stop ordinary tracking keep the unchanged unopened families for this estimate. There are still spare groups since a step loses at most four ordinary excess units.

Thus for F the sum of V² over all parts,

    E[ΔF | past] ≤ 2λF/N + C.

In particular no cost of all the future children of a separation has been dropped. Outside the designated part size is at most 10V. On it V≥A. The auxiliary bound assigns every bounded opening factor its own weight, so F at the opening is H²+O(r).

## From the weights to actual payments

For Nⱼ=N₀+4j let Pⱼ and Qⱼ be the products for the first j draws of 1+λ/N and 1+2λ/N. Then Q≤P², Σ1/Qⱼ₊₁=O(N₀) and Σ1/(NⱼPⱼ₊₁)=1/λ by comparison with powers and telescoping. Stop at the original ordinary exit. As in the [centered estimate](../../../research/ONE-COMMON-LOSS-20261214-001/unmarked/estimates.md), the nonnegative quantity

    F/Q − 2H A/P + H²

dominates (A/P−H)² plus the squared V/P of every other part. Its expected increase is at most C/Qⱼ₊₁+CH/(NⱼPⱼ₊₁). Stop also on exceeding x². The chance of ever doing so is O(r/x²) since N₀ and H are O(r). On no exit every original family is eventually acted on, as each name eventually pays. The ordinary limit then gives c/A→d>0 for the designated part with a common d. Take x=r^(3/4). With probability tending to one, at all sufficiently late ranks the sum of squares of sizes divided by P² is d²H²+o(r²) with an error bounded by O(rx+x²). For other parts use the sum bound 100x². The estimates take the late-rank limit for each fixed preparation before sending r to infinity.

Here H consists of 2a₅+2r+1 and r times the sum of the four w's in the list. These sums differ. With t=λ/12, wₖ=(1+t)(1−t/(k+t)). The difference of reciprocal sums A minus B is

    2/[(t+2)((t+2)²−1)] − 578/[(t+49)((t+49)²−289)] > 0

by 1/4<t<1/3. Thus list B gives the larger limiting scale. No single nearest-size rule on the **opening menus** can explain the difference.

Use the following unmarked service as in the earlier [payment reading](../../../research/ONE-COMMON-LOSS-20261214-001/checks/losses.md). Two surviving old names lose exactly the same b>2 other partners, those partners lose just the two, and there are no other old losses. The very next global draw uses one of the b. Write p_C for the chance of the first pattern given service in C. On success c=b+4 since the complete original part can have no further survivor still meeting both sets. The next price is between b/(N+4) and (b+6)/(N+4), since the only additional first payers can be fresh. Thus the next two-draw probability given the current state is

    [Σ c²p_C + O(N)]/[N(N+4)].

On the continuing part p_C tends to h=2τ(1−τ)>0 where τ is the limiting fraction of names in ordinary triples. Indeed, apart from a vanishing conditional share of doubles or untracked hits, exactly one triple must be hit. The other groups stay together and every former outside name retains its possible reversal with them. This uses genuine losses and the next actual birth, with no mark on an old group.

For global rank n (births since seed) in [l,2l), count actual occurrences and divide by the sum of P²/[N(N+4)] in the same interval, taking P from the common opening. Then divide by r². The denominator before the last division has order l^(2α−1) for fixed r. The difference from replacing indicators by their two-draw conditional probabilities tends to zero almost surely along doubling windows. Group starts by even and odd rank. Each centered sum has variance O(l) by orthogonality and the resulting probabilities O(l^(3−4α)) are summable over powers of two. On the high-probability event the statistic is eventually within O(r^(−1/4)) of h d²(H/r)². The two limits in r are distinct. This applies beyond every finite turnover. It says nothing about an early error rate.

The same separation holds for the leading coefficients of the probabilities themselves. For each fixed cut [squared-sum convergence](../../../research/ONE-COMMON-LOSS-20261214-001/unmarked/free.md) and the stable leading parts with p_C→h imply convergence of Σ c²p_C/P². The multiplier relating P to N^α has a finite positive limit by summing the logarithms. To control the exceptional set use a separate standard wide calculation with **all** opening names initially untracked. Write F* for its squared sum. Then Σ c²≤100F*. On a service F* increases by at most G, where F*+G≥0, E[G | past]≤2λF*/N+C and G²≤C(1+F*), by squaring the bounded pre-division increment. Hence

    E[(F* next)² | past] ≤ (1+4λ/N)(F*)²+C(1+F*).

The first bound gives E F*=O(r²P²). Divide the second by the product for 4λ, comparable to P⁴, and sum using Σ1/P²=O(r). This yields E[(F*)²]=O(r⁴P⁴). Thus the probabilities scaled by N(N+4)/(r²P²) have limits in mean for each fixed r and the exceptional contribution vanishes as r grows by Cauchy–Schwarz. Their **unscaled** difference tends to zero for fixed r.

## What persists

Ordinary proportions ultimately agree after conditioning on service. The arrangement altered how much of the part continued to receive service, and later growth actually draws at those different rates. Neither the original family restriction nor a new local law persists. No statement equates a prescribed contrast with a positive fraction of all free histories. Each fixed finite preparation is reachable. A separate even six can also launch arbitrarily many ordinary sixes by the [ordinary preparation](../../../research/ONE-COMMON-LOSS-20261214-001/unmarked/paid.md#matching-the-group-sizes-as-well). Thus the same finite tests can be attempted repeatedly in separate released families, using their local draws. The [production theorem](../../../research/EIGHT-MAKERS-20261211-001/names/proof.md) supplies independent local histories there. Global competitors change the waiting times. Repetition in those different parts does not prove a self-renewing sequence of these preparations in one part.

[Independent derivation](../../../research/COLLECTIVE-RENEWAL-20261219-001/reviewA/report.md) · [Finite checks](../../../research/COLLECTIVE-RENEWAL-20261219-001/checkAB/report.md).
