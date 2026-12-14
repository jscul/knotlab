# Prices at unbounded widths and 99 actual offers at width 36

The large-width row criterion is sufficient if every smaller account used to enter it also buys its future rewards. The one-odd crossing passes at every width $6n$, $n\ge6$. There is a reachable 36 where two inequivalent paid types pass the proposed criterion separately and fail together. At the same cut, **all 99** payer choices for these two types can be direct successors of one fixed exterior birth 35, with exactly the same prior tape. They compete for the next service.

## Where the finite certificate uses the cap

* The through-22 test actually prices at most two services after its initial service. Its largest possible acting width is 30. Paying a base price for the resulting daughter is an obligation on that daughter's later service. [Three-service checker](../price/three.cpp)
* In each of the saved 26 plans for 134, 139, 142 and 146, the largest node with a service numerator has width 34. This includes both the 142-extra and 142-final versions. Widths 36 and 38 occur only as ordinary base prices. I checked the size field on **every nonempty service row**, including the rows for fresh omissions. The older catalogue's largest unmarked prepayment table has width 28. In its replacement local price calculation, one further service after a 28 acts at width at most 32. The cases buying two further services start on 24, so their last service also acts at width at most 32. The code checks the width bound at each evaluated service. The meaning of the base price at larger widths must therefore extend to the added class. [26-name certificates](large/proof.md) · [Earlier local openings](../price/ledger.py)
* There was a separate all-lifetime use of the cap in the former mixed-predicate opening $L T/\rho$. At widths above 22, 62 of the old catalogue entries have such an estimate, and it was strictly cheaper than the ordinary opening for 59 at the trial vector. A uniform bound on the **number** of direct successors times $T$ cannot pay new targets with arbitrarily high prices. The replacement local prices remove this dependence provided their own full row checks pass. Apart from these original mixed openings, I found no all-lifetime cap in the finite ledger. [Earlier price computation](../../OFFERED-RETURNS-20261214-001/checks/price.py) · [How the cap was used](../../OFFERED-RETURNS-20261214-001/checks/proof.md)

There is a separate option for using the earlier mixed estimate. Its stronger conclusion bounds the expected sum of $b(g)$ over **all** direct successors, including losses outside its application class. Thus $q(g)\le T b(g)$ suffices at each added type if the original mixed opening is retained. The one-odd crossing below has $b=n-2$. The two-daughter type in the size argument has $b=1$, so this option does not buy an unbounded price there. [Weighted mixed estimate and the one-odd value of $b$](../../OFFERED-RETURNS-20261214-001/returns/mixed.md)

## Joint admission on a present table

Use $C=6{,}949{,}564$, $\rho=999/1000$, $P(s)=s(s-1)/2$, and $s\ge36$. Keep all existing base prices. Give a new nonsterile target with receipt daughter $c$ and outside daughters $d_i$ the price
$$
q=\big(V_c+\sum_i U_{d_i}\big)/\rho .
$$
As in the finite calculation, an already isolated receipt ($c=6$) has zero outgoing charge. For $c\ge8$ the price is at most $C(s-4)/\rho$ by the checked smaller entries and linear large entries. For a fixed unmarked prepayment table choose a **joint set of full marked types under renaming**. Pay its entire summed reward alongside the continuing accounts. An internal earlier receipt may use only safe pairs and its numerator still divides by $P(s)$. If an older receipt isolates, the present loss on common survivors can still count. The no-reward bounds already cover arbitrary large unadmitted tables and their eventual return to admitted ones.

Externally the worst continuing bill on a pair is $C(s+4)$ against a budget $C(s+8)$. Internally it is at most $C(s-4)$ on the $P(s-6)$ safe pairs. The internal slack after this bound, divided by $C$, is
$$
 (s-8)-(s-4)P(s-6)/P(s)
 = (8s^2-86s+168)/(s(s-1)) \ \ge\ 4 \quad (s\ge36).
$$
Consequently the single sufficient test
$$
 \sum_{\text{all selected named pairs}} q \ \le\ 4C P(s)
$$
pays every placement. For example, up to $\lfloor4\rho P(s)/(s-4)\rfloor$ selected named pairs suffice if every funded issue has $c\ge8$. This is a quota on actual pairs including their multiplicities. Checking a quota separately on several orbits and then admitting their union is unsound. Richer tables can use their actual continuing sums in both rows. Distinct unmarked tables have distinct first-service obligations. A table already carrying a selected class must count all its selected orbits in the same test.

The chosen price is fixed by a single matching of the entire table and payer. Conditional finite-horizon accounting and the fixed-rank induction then proceed as for the finite class. For the growing collection of types one also needs a positive lower bound on price. All the new nonsterile large issues satisfy $q\ge c_0(s-4)/\rho$, with $c_0>0$ the minimum of $C$ and the finitely many positive ratios $U_j/j$, $V_j/(j-8)$ for $j>8$ in the latter ratio. This controls even the starting family mass per unit price uniformly. The former finite-class mass-per-price bound for the maximum number of offers of a **fixed** target can thus be used here too. [Offer and rank bounds](../../OFFERED-RETURNS-20261214-001/checks/proof.md)

## The one-odd crossing

One of $n$ mixed sixes is odd and the others are even, with all fillings at those parities. The type selects a cross between different sixes, so all $36\binom n2$ such pairs must be paid. Taking two names inside a six is a different type. No transposition between groups preserves the table: make the specified name the only one in its group and the other named slot zero in an even group. Thus any internal untouched earlier receipt is exactly one of the full groups. The two-daughter construction with classes of sizes $2,a,b,c$ has even total before its payment, distinguishing its pretable from this one. [Physical one-odd type](../../OFFERED-RETURNS-20261214-001/positive/proof.md) · [Two-daughter construction](../general/return.md)

A selected cross leaves a sixteen and $n-2$ independent even sixes. With $s=6n$ its price and its full exterior bill are respectively
$$
 Q_n=\frac{V_{16}+(n-2)U_6}{\rho},\qquad
 D_n=U_{16}+(n-2)U_6+Q_n .
$$
At $n=6$, $C(s+4)-D_n=12333791641/999>0$ and $C(s-4)-Q_n=122865837952/999>0$. On increasing $n$ the right-hand budgets gain $6C=41697384$, while $D_n$ gains $35486148050/999$ and $Q_n$ gains $17751950000/999$. Every exterior pair therefore costs at most $C(s+4)$ including its possible reward. If a selected cross avoids the old receipt, its six must be one of the spectators. The cross isolates it, giving zero continuing bill for the old comparison. Even counting the full new reward then costs at most $C(s-4)$. Unselected safe pairs fit that same bound. Multiplying by $P(s-6)/P(s)$ proves the required protected inequality. Also $Q_n\le(n-2)T$ at $n=6$ and the left side gains less than $T$ per extra group. This verifies the fallback cap condition directly.

## Two individually affordable kinds can fail jointly

Use one mixed triple $S$, three mixed fives and three mixed sixes at one total. Every pair can meet. Its exchange classes are precisely those seven groups. Within-group swaps preserve the table; swapping the only one in one group with a zero in another makes the first constant, and an untouched third group can fit the prescribed total. Thus crossing $S$ with a five and crossing $S$ with a six are two different full marked types. Their orbits have 45 and 54 payer pairs.

* The 528 pairs avoiding $S$ leave one whole 40. A cross between stock groups leaves mixed tails of at least four, a fresh mixed six and one total. A double inside a stock group leaves at least three names. By taking that remainder mixed, both old orientations work, so every old name can meet a name of the new six at the common total. All therefore belong to one postpayment menu.
* Each of the 99 crosses using $S$ leaves an independent opposite pair and a 38 containing the new six. Both old orientations require the two unspent letters of $S$ to be opposite. The remaining stock still meets at one total. Each issue gets $q=(30C+U_2)/\rho$. Its older outside continuation costs $38C+U_2$.
* A double in $S$ leaves a separate mixed-even six and a 34. These three rows can all be discarded in the following lower check.

Individually both counts pass even the simple sparse sufficient test ($45q$ and $54q$ are each below $4C P(36)$). Together their exterior bill is at least
$$
 \frac{528(40C)+99[38C+U_2+(30C+U_2)/\rho]}{630}
 =44C+\frac{94392296779}{34965}>44C .
$$
This is an obstruction to the proposed all-orbit **raw opening and base continuation** even at the first added width. The conditional budgets are sufficient upper estimates. Their failure does not imply repeated reproduction or disprove another choice of prices.

## One earlier exterior loss supports every one of the 99 choices

Start at the exact loss 35. Redeem its opposite pair to an even mixed six $E$. On withholding 35 only, the odd section is available at one fixed exterior while the original sixteen is idle. Double in $E$ to a new six $K$, leaving four names $S_4$. At an even entrance the result is $M(S_4)M(K)$ at odd total. At odd entrance the entire product of a **free** $S_4$ and $M(K)$ at even total works. In detail, an odd $K$ requires both equal orientations of the paid pair, so requires $S_4$ mixed. At the odd entrance an odd $K$ already forces $S_4$ odd. At even $K$ the two paid orientations are opposite and work regardless of $S_4$. This is the only change in the remaining construction apart from the total. [Odd section of 35's redeemed pair](../../CARRY-CAUSES-20261213-001/turnover/proof.md)

Cross $S_4$ and $K$ once. The remaining $S$ is a mandatory mixed triple actually and free in the admitted omitted section. There is also a five and a fresh six. Cross that five and six twice, leaving a triple, a four and two intact sixes. Cross this **second** triple with one of these sixes, setting aside an opposite pair and retaining a five, the four and two intact sixes. Filter the four odd by two doubles and a cross. Replace the two stocks by four using three crosses, one double in each remaining triple, then a payment on the two remaining singletons. Finally cross two of the four stocks once. Every one of these restricted payments after the first $S$ cross avoids $S$. Their disjoint private sections work at either remaining total. Thus the final part has exactly the seven claimed groups, and at one fixed exterior the omitted table allows its opposite total with $S$ free and every stock mixed. [Stock and fixed-odd reductions](../../SMALL-RETURNS-20261213-001/parts/proof.md)

For each $f=(u,v)$ from $S$ to stock, fix a surviving $S$ letter $a$ and a letter $b$ of an untouched stock group. Before $f$ they meet actually. After $f$ the opposite pair excludes that meeting. With 35 withheld, paying the **same** $u,v$ leaves both $S$ survivors free. The stock tail is mixed and an untouched stock can keep its other letters mixed while $a,b$ coflip. One fixed fresh receipt and the common total work for both orientations. Pulling back the two words through either common input orientation of $f$ gives the same watch before $f$ on the omission. This proves a direct link for each of the 99 proposed draws.

For a literal control, the 16 successive pairs after birth 35 were

    (151,152) (219,220) (221,225) (226,231) (227,232) (228,237)
    (233,234) (235,236) (255,261) (243,249) (244,250) (245,251)
    (246,247) (252,253) (248,254) (273,279)

Fresh sixes begin at 219, 225, and so on through 309. The triple is 222–224; the three fives start at 238, 274 and 280; the three sixes at 285, 303 and 309. I replayed the actual named factor from 35 and advanced its full table before 35 on all 16 same pairs for the omission. At the final cut I applied every one of the 99 named candidate draws to each tape, keeping one surviving watch as above. All 45 and all 54 passed. The physical split counts under the exchange symmetries were 528 whole, 99 splitting two and 38, and three splitting six and 34. This bounded verification reuses the established decision-diagram law; the two-section proof above gives the independent derivation. A one-pair-per-stock pilot took 0.56 seconds, and checking all 99 took 0.89 seconds, under a 512 MiB address-space cap. [Named seed and exact update](../../OFFERED-RETURNS-20261214-001/roster/check.py)

The 16 specified whole-family services have probability at least $\prod_{j=0}^{15}\binom{18+4j}{2}^{-1}$ conditional at 35 under the eligible-first weighting. All earlier unrelated families may act. Conditional at the resulting cut, the next service in the entire 82-name family of 35 is one of the 99 with probability $36\cdot99/(82\cdot630)=99/1435$. These are competing potential next payments, with one actual comparison for the one drawn. The excess in the price test includes continuing base accounts and a large price on each qualifying target. It is not a lower bound on the mean number of actual children.
