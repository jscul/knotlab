# Equal word counts and present menus can precede different splits

**Independent verdict.** Both registered comparisons hold. In the first, the chance that one free payment gains at least $18u-2$ parts is zero on one history and tends to **15/608** on the other. The exact number of missing words, number of terminal sign lists, sizes of all parts and groups of interchangeable names, and prices of all current pairs agree at each $u$. Even the mean number of parts gained agrees. Which terminal pairs can both be odd determines which payment releases the largest number of parts. All prices are conditional on the preparations. [Registration](../further.md)

## Reconstructing the cut

An issued six must mix. A word after a payment is missing exactly when its two old payer fillings, both of parity one plus the sign of the six, are missing at the same surviving word. Starting with the missing even mixed eights, one payment gives two mixed sixes of odd total. Four further payments across these two sixes leave an opposed pair in each. Both remainders must mix since the four paid letters can all be restored alike. Conversely opposition suffices. The four new mixed sixes have odd total, independent of both opposed pairs. [Seed preparation](../../../proofs/NEEDED-CHOICES-20261219-001B/NEEDED-CHOICES-20261219-001B-P001_choices/proof.md#preparation-from-one-eight)

Use the proved return on any of these four sixes or its continuing terminals. The two output signs sum to the input in ordinary integers. Induction gives exactly four nonempty families, of sizes $n_1,\ldots,n_4$, with at most one odd six per family and an odd total. Every permitted choice of signs admits every mixed word of those signs. There are $k=\sum_i n_i$ terminals and $t=k-4$ returns. Each return adds two separate opposed pairs and three separate reader parts. Each reader part consists of mixed groups of sizes 5,5,6,6 at odd total. To check this last point, restore the two last crosses of the reader. The two fives must mix since their sixth letters can restore either way. With the original input odd, its old six cannot become constant, and the only remaining condition is the odd total on those four mixed groups. [Return](../../../proofs/OPEN-PRODUCTS-20261219-001B/OPEN-PRODUCTS-20261219-001B-P001_return/proof.md#a-common-successful-exit)

Write $e_j$ for the sum of products of $j$ distinct family sizes. The $k$ possible singleton odd locations and $e_3$ possible triples give $k+e_3$ terminal sign lists. There are $e_2$ unordered pairs of distinct terminals that can both be odd. Choose them in different families and put a third odd in another family. These are different counts from the number of payable pairs. With 30 mixed even and 32 odd words for a six, the actual number of missing terminal words is

```
T = 32 k 30^(k−1) + 32³ e₃ 30^(k−3).
```

Put $p=2+2t$ and $r=3t$. All $p$ opposed pairs have two words and one sign each. Each reader part has eight sign lists and $Q=30^2\,62^2/2=1,729,800$ words. A mixed five has 15 words of each parity. The full cut therefore has $(k+e_3)8^r$ lists of group signs, $H=T2^pQ^r$ missing words, $2^N-H$ allowed words and $N=6k+2p+22r=28+76t$ living names.

Every pair of the $6k$ terminal names can pay. Within a single six reverse two opposed letters. Between distinct sixes trade the one odd sign between them at a fixed exterior, choosing the other five letters mixed on each side. The same two-letter test connects all names inside each reader. Different factors have separate fixed totals, so a cross-factor payment fails. The complete menus are therefore one of size $6k$, $r$ of size 22 and $p$ of size two. They offer $\binom{6k}{2}+231r+p$ unordered pairs. For a named pair in a part of size $s$ its price is $2/[N(s-1)]$. [Whole-system weighting](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

The displayed holder sizes are genuinely the maximal groups in which any two individual names can be interchanged while fixing every other name. In two different terminals put the sole one in the first six at the designated name, keep the designated name in the other six zero, and make all remaining signs even. Swapping these two names makes the first six constant. The same witness works between groups inside a reader at odd total. Across independent parts, swapping opposite letters violates both fixed totals. Permutations within the displayed groups preserve all missing words. Exchanging two whole sixes can be a symmetry even where transferring one name between them fails. This distinction matters for the size match.

## The complete next menus

The two-filling rule gives the following replacements for the acting part. Each listed size is one complete menu. Every other part persists.

| Payment | Replacement for the acting part | Gain |
|---|---|---:|
| Double in a terminal six | $6k+4$ | 0 |
| Between two terminals in a family of size $a$ | $a-2$ separate sixes, one 16, one $6(k-a)$ | $a-1$ |
| Between families of sizes $a,b$ | $a+b-2$ separate sixes, one $16+6(k-a-b)$ | $a+b-2$ |
| Opposed pair | One mixed even six | 0 |
| Any payment in a reader of size 22 | One part of size 26 | 0 |

For a double, let $v$ be the sign of the four-name remainder and $x$ the sign of the new six. The old sign is $1+v+x$ modulo two. The remainder must mix if $x=1$, because the two possible old pairs are then 00 and 11. If $x=0$ the restored pair is opposed and already mixes. To exhibit *all* the next partners, restrict to mixed remainders throughout. A two-letter reversal between two unaffected sixes can trade the single odd location between them. A reversal between the remainder or new six and an unaffected six can trade the odd location with the spent terminal by toggling its old sign. Reversing a letter in each of the two new groups leaves that sign unchanged. Any specified single letter in a group of size at least three can reverse while the other letters include both values, and each required sign can be chosen. Within one group two opposed letters can reverse. Thus the double leaves all the terminal-side names in one part.

For a cross between distinct terminals the two old sixes now have five letters each. Both fives must mix. Write their signs $v,w$ and the fresh sign $x$. The two restored orientations toggle the old terminal signs together, and their sum modulo two is $v+w+1+x$. In the **same family**, both orientations work exactly when those signs are 01 and 10 and all other members of their family are even. Thus $v+w+x=0$ modulo two, independently, on the local 16 names. On the other three families the total must be even and each can still hold at most one odd. Within a family a pair of terminal signs can reverse by trading its odd position and putting an odd in a second family. Between families one can toggle 00 and 11 with all remaining terminals even. All names in these three families can therefore pay together in one complete part.

In **different families**, the simultaneous toggle requires every other member of both touched families to be even. That condition suffices for both restorations, since each touched terminal is the only potential odd in its family. The remaining condition is one even total on the two fives, the new six and the two untouched families, with at most one odd in each untouched family. The three local groups can fit either required sum. A trade connects two terminals in the same untouched family. A toggle in each of two different families is possible with their other terminals even. A toggle in one local group and one untouched terminal can reverse both at a common exterior, as can two local toggles. Every permitted group toggle lifts to actual word reversals by keeping the other letters mixed. This proves completeness of the listed large part. In both kinds of cross the forced-even sixes each form a separate part by their independent fixed total.

In a reader, a cross between different original groups leaves all shortened groups mixed at a single common total. No shortened group has fewer than four names. A double has the same conditional mixedness rule as a terminal double. Its remainder has at least three names. For the menu test keep that remainder mixed and realize every pair reversal at the common total. These cases exhaust the possibilities inside a reader. A payment on an opposed pair gives exactly the independent even six shown in the table.

## The two comparisons

For each unordered pair of distinct terminals there are 36 physical pairs, of total price $q=72/[N(6k-1)]$. For each family $i$, $\binom{n_i}{2}$ such terminal pairs gain $n_i-1$. For each unordered choice of two families $i,j$, $n_i n_j$ such terminal pairs gain $n_i+n_j-2$. Every remaining draw gains zero. Permuting names, changing the order of disjoint returns, or exchanging the two outputs used in a family preserves this law.

For the **primary** families, sizes $u(11,1,6,6)$ and $u(10,2,9,3)$ have identical $k=24u$, $e_2=191u^2$ and $e_3=564u^3$. The first preparation's largest inter-family gain is $17u-2$. The second preparation gains $19u-2$ between the families of sizes $10u,9u$. No other pair reaches $18u-2$ there. The probability is zero versus

```
90u² q = 6480u² / [(1824u−276)(144u−1)]  →  15/608.
```

Direct substitutions give the following finite checks using actual-name prices.

| $u$ | $N$ | Terminal sign lists | Pairs that can both be odd | Threshold | Largest gains | Free prices |
|---:|---:|---:|---:|---:|---|---|
| 1 | 1,548 | 588 | 191 | 16 | 15, 17 | 0, 180/6,149 |
| 2 | 3,372 | 4,560 | 764 | 34 | 32, 36 | 0, 2,160/80,647 |

As a further check, summing gains against the same pair prices gives the mean $q[k\sum n_i^2-\tfrac12\sum n_i^3-k^2+k/2]$. Both preparations have $\sum n_i^2=194u^2$ and $\sum n_i^3=1764u^3$. Their means agree while the upper tails differ. Counting which specific pairs can both be odd would already recover the family partition from its within-family refusals. This prior information was excluded from the scoring rule. No equivalence of all pairwise odd readings was required or proved.

For the **secondary** families $(k-3,1,1,1)$ versus $(k/4,k/4,k/4,k/4)$, the first preparation gains $k-4$ whenever two distinct terminals pay with at least one from the large family. These comprise every pair of terminals except the three pairs between singletons. In the equal preparation the largest gain is $k/2-2$. For each prescribed $k\ge20$ the price at threshold $k-5$ is $q[\binom{k}{2}-3]\to3/38$ versus zero. Here $e_3=3k-8$ versus $k^3/16$, so the whole missing-word counts differ. Current named prices and maximal group sizes still match.

## What scales

The preparations cost five seed payments plus $19(k-4)$ prescribed payments. The comparison at each $k$ asks only for the number of parts gained by the next unrestricted draw. A positive chance to reach any selected finite preparation gives no frequency or positive limiting price for producing it freely.

For all the cases here $k$ is even. Against all mixed terminal words of odd total the reference has $(62^k-2^k)/2$ words. The deficit of the primary terminal table is $k\log_2(31/15)-3\log_2 k+O(1)$ bits. For the unequal secondary family replace $3\log_2k$ by $\log_2 k$. Counting odd sign lists instead uses $2^{k-1}$ as reference and $k+e_3$ survivors. Holding only mixedness and the one whole total fixed, the full-system word deficit is $(r-1)+\log_2(62^k/T)$. The fives in the readers split the reference words equally between the two totals. Conversely the exclusion from the *allowed* table is $-\log_2(1-H/2^N)$, tending to zero. Each of the $p+r+1$ independent parts fixes its own total, so $H/2^N\le 2^{-(p+r+1)}$. Equality of the two histories' restriction at each primary size coexists with growing loss inside the missing table across sizes.

The difference has a simple sufficient description. Each pair of terminals in the same family is forbidden to be jointly odd, and the single old odd total persists. There are no additional restrictions on terminal signs. A large split can follow one draw under those pairwise conditions. This establishes use of the distribution of exclusions at matched counts, without establishing growth of independently necessary inputs or one freely self-renewing history.

Independent mathematical review by GPT-6.2 Astra at maximum effort. I derived these cases before reading the [producer’s proof](../../../proofs/OPEN-PRODUCTS-20261219-001C/OPEN-PRODUCTS-20261219-001C-P001_renewal/proof.md). Its counts and prices agree. The exact zero gains in the readers and opposed pairs also verify its sufficient upper bound of twelve. The finite substitutions above require no sampling.
