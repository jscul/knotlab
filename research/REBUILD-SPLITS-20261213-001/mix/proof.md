# A decreasing count through changing returns

**Standard statement.** Start at any observed finite prefix of the eight-name process. Choose an eligible first name uniformly and then one of its legal partners uniformly. Almost surely there is no infinite line of actual losses which, from some point on, always continues through one of the parts below newly made separate by the last loss. Different steps may take different returns. This includes repeated divisions into arbitrarily many prepared tens, the return through the twelve, and the rebuilt sixteen. The probability of even one such line of length $j$ from a specified entry decreases at least geometrically. There is no restriction on intervening physical work.

**Nearest result.** The [earlier bound](../../FIRST-DEPARTURE-20261213-001/renewal/checks.md) allows the specified twelve and the loss making a pair and a sixteen. It bounds the number of next loss births. An intermediate loss can release arbitrarily many tens. Here we charge every one of those parts at every such loss, including when the next payment being tested changes repeatedly.

## What is counted

A payment replaces one complete menu by $d$ independent complete menus with fixed parities of their missing words. Call these menus parts. Only a split, $d\ge2$, can lose an old meeting. The six fresh names of the payment, its receipt, all belong to the same part. With the remainder fixed at any supporting exterior they have every mixed filling of the prescribed parity. Any pair in that six can flip. Unrelated older parts do not qualify as newly separate.

An entry consists of the loss $e$ and one of its resulting parts. A next loss $f$ may occur **anywhere in that part's descendants**, at any later time, before the first use of the receipt of $e$. Using that receipt at $f$ itself is too late. The actual omission test also asks for restoration of a surviving offer, but the bound below need not discard failures of that test. At $f$ enumerate all the following entries. $M(S)$ means that $S$ is mixed, and total always refers to the missing words. The weights in this table are solely for the proof.

| Where the receipt of the new loss lies | Table of the new part | Weight |
|---|---|---:|
| Outside | A pair | $1/8$ |
| Outside | One parity class with at most two words deleted on 4, 6, 8, 10 or 12 names | $1$ |
| Outside | Ten with a mixed four and mixed six, total odd | $1$ |
| Outside | Twelve with one single letter, a mixed five and a mixed six, either total | $1$ |
| Inside | That twelve, with the receipt as the mixed six | $1/8$ |
| Inside | The specified sixteen from the loss in a ten | $1/3$ |

Count each physical part only once. For the last row require the actual [two successive local payments](../../FIRST-DEPARTURE-20261213-001/restart/after.md) in an independent ten of the stated form. Double two of its four and then cross the two intact sixes at the next service of that fourteen. These separate precisely an opposite pair and the sixteen with two mixed fives and the mixed receipt at even total. The history of the ten **before** those two payments is immaterial. The pair is also counted. For the twelve inside there is no such history requirement and all qualifying outside parts at the same loss are also counted.

These are observations. Neither the weights nor eligibility for the observation ever select a physical payment. All actual independent parts and all intervening payments stay on the history. Omission of an actual payment cannot cause a later internal loss in an already independent part outside its acting part. The restriction here concerns **which of the newly separated parts can carry the next loss**. It allows the later loss to be a wholly different sort of split.

## A stronger charge when more than a pair separates

Use the [supplier proof](../../FIRST-DEPARTURE-20261213-001/restart/proof.md#one-additional-equation-per-supplier) at the last finite cut just before expiry. Work in the chosen part and all its descendants. Let $C$ count the parts at that cut, $U$ the ones larger than a pair. Initially $C=U=1$ for a start larger than a pair. Each payment in a nonpair increases $C$ by $d-1$ and $U$ by exactly the number of new nonpair parts **outside** its receipt. Redeeming a pair adds one to $U$ and nothing to $C$. Thus these increases bound both cumulative counts, even if a newly separated part is later spent.

In the affine record of that proof, a supplier can account for at most one new independent equation. Write $J$ for the actual set of suppliers charged in the propagation at the final cut. Then $C-1\le |J|$. A charged supplier has at most two of its original exterior names still loose. If there are exactly two, its parity table has those two places and exactly one further free place, the internal place being fixed. Two excluded rows must force that place. Both remaining rows survive and impose precisely one parity on the two exterior names. Every incident internal place is now fixed. These two names form a separate physical pair. Different suppliers with this charge give different final pairs. Consequently
$$
 U-1 \le |J|-\#\{i\in J:r_i=2\} \le \#\{i:r_i\le1\},
$$
where $r_i$ counts the remaining loose names of supplier $i$. Counting at the final cut avoids assuming the supplier charged at an early division is still the one responsible later.

Use a small charge $l$ on each new part outside its receipt and raise that charge to $b\ge l$ for a nonpair. The cumulative charge is at most $l(C-1)+(b-l)(U-1)$. It is therefore paid by the following reward on every supplier at expiry,
$$
 R(0)=R(1)=b,\qquad R(2)=l,\qquad R(r)=0\quad(r>2).
$$
We may overcount every division even when it contains no causal loss. In particular, charging $b=1,l=0$ with the older turnover formula for reaching one loose name already bounds all nonpair departures from a ten by $105/480+6(105/960)=7/8$. The inclusion of the receipt's own part needs more.

## Which tables admit that calculation

A supplier has one parity equation with at most two excluded local rows. A pure parity condition has no exclusion and cannot contribute an independent pin. The [virtual starting-table proof](../../FIRST-DEPARTURE-20261213-001/restart/proof.md#a-bound-from-the-present-missing-table) works for each listed size. To see the extension beyond eight, the argument only uses the number of excluded rows and the parity equation, regardless of the number of loose names. For the mixed groups with just one total, introduce one parity place per group, with the group letters and this place satisfying their parity equation. Exclude the two assignments where all group letters agree. A pure equation joins the group parity places with any singleton and fixes the total. All parity places are summed out. There is no charge for the singleton. For clarity about continuing this representation after payments, the following equivalent virtual histories suffice.

* An independent even mixed six followed by one double yields the stated ten. The same six with two doubles and a cross yields a pair and the sixteen. Freeze the pair. Its original supplier has exactly two loose names and the initial charge for that pair can be subtracted, as in [the earlier calculation](../../FIRST-DEPARTURE-20261213-001/restart/after.md#the-cost-after-three-such-payments). More explicitly, the whole family has $1+C$ parts, $U$ nonpairs and a supplier fixed at two. Removing the available $l$ for it leaves the required $l(C-1)+(b-l)(U-1)$. For the second inequality one must count that frozen pair only once. If the original supplier was uncharged, its addition to the bound at two loose names already covers the unused subtraction.
* From a virtual pure parity four of either total double two letters. Then cross one remaining letter with one of the resulting six. The other old letter is free apart from the total, the five survivors are mixed, and the fresh six is mixed. The total toggled twice. This represents either twelve and gives initial charged lists of five and six. No restriction on the actual provenance of its names is needed.

All later physical slots are matched. These virtual starts are calculations from the actual missing table and are never inputs to growth. A protected receipt among these groups has all six names loose until expiry, so gives no charge.

## Expected reward before the first use

At a global size $N$ each name is spent with chance $2/N$ per draw. For a supplier with $r\ge2$ loose names write $d/N$ for the chance of spending two of them. Then $(2r-2d)/N$ is the chance of spending one. Always $0\le d\le r-(r\bmod 2)$. Indeed, if an even-sized complete menu contains $a$ loose names among $c$, its contribution to $d$ is $a(a-1)/(c-1)$. This is at most $a$, and at most $a-1$ for odd $a$. For odd $r$ at least one such menu exists.

The deadline has hazard at least $6/N$, even if its own menu has just six members. Use the following nonincreasing values, checked by exact arithmetic below. Set $v_0=v_1=b$ and compute
$$
 v_r=\max_{d=0,\ r-(r\bmod 2)}
 \frac{(2r-2d)v_{r-1}+d v_{r-2}+6R(r)}{2r+6-d}.
$$
The maximum is over the two endpoints, since the ratio is linear over linear. At expiry take the reward **before** the killing draw. To bound the drift, count all endpoint decrements as gains, even a decrement on the killing draw, and subtract at least $6(v_r-R(r))/N$ for expiry. The displayed inequality makes the drift nonpositive. The value also dominates the current reward. Bounded stopping through finite cuts followed by a limit bounds the expected reward at expiry by $v_r$. Expiry occurs almost surely by [eventual use of each name](../../FREE-CAUSE-20261212-001/turnover/proof.md#uniform-first-name).

If there are $m$ unprotected names in the family then the next safe service before expiry has chance at most $m/(m+6)$. This uses first choices alone and sums through every outside wait. Each safe service adds four such names. As $m(1+(m+4)/2)/(m+6)=m/2$, the conditional expected number of remaining safe services is at most $m/2$ by induction on a finite horizon and then a limit. Each new physical supplier registers six names, so the future registrations contribute at most $(m/2)v_6$ in expectation. This calculation sums conditional bounds at the time of each registration.

## Counting the receipt as well

An extra twelve containing its receipt costs $1/8$ and there is at most one per split. Its cost can be added to the charge for **each** of the $d-1$ parts outside the receipt. This gives $b=9/8$ for a nonpair and $l=1/4$ for a pair. Call this price list A. To include the sixteen we have two options.

1. Use list B with $b=9/8$ and $l=1/8+1/3$. The sixteen appears only with one pair and no other child. This prices it fully.
2. Use A plus a separate $1/3-1/8$ for each actual trigger of the sixteen. Use this option only from an outside ten or outside twelve. At each safe service in the family, a trigger can begin only when acting on an independent ten of the stated form. Its four is unique. The only four-name projection of the missing table that excludes the constant words is that four, since any other four can be filled out keeping both lists mixed and fitting the total. There are six doubles on it out of 45 pairs. The next service of that fourteen beats the external deadline with probability at most $14/20$ through any waits, and there are 36 crosses among its 91 pairs. Thus per safe draw the expected number of triggers begun is at most
$$
 c=(6/45)(14/20)(36/91).
$$
This conditions on the acting part just before drawing the pair, with no restriction on its future. The family stays disjoint from the deadline. No trigger can be in progress at the starting cut since the initial part is smaller than fourteen. The extra cost is at most $mc(1/3-1/8)/2$ for starting size $m$. In particular there is no multiplication by the number of names that could witness a failure at a trigger.

## Averaging the early draws

At a starting cut with $m$ unprotected names split the slots into their supplier counts $s$. At a cut where no more early draws are used take $\sum_i v_{s_i}+(m/2)v_6$, skipping a pure singleton's place in the first term. For an early draw in a complete menu average this expression recursively, decrementing the counts of its two inputs and adding a six. Use $\binom{s_i}2$ choices for one list and $s_i s_j$ for two. Multiply the average over the $\binom m2$ pairs by $m/(m+6)$ against an exterior receipt or by $\binom m2/\binom{m+6}2$ when the receipt is inside. Until the last averaged payment the part must stay complete and undivided. If expiry occurs sooner there is no earlier split to charge. The charge evaluated at the cut **includes** any division on the last averaged payment.

For the ten, use two draws from $(4,6)$ by [the first three draws from a six](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md#the-first-three-local-draws). For the sixteen use three from $(5,5)$ by [the first two service checks](../../FIRST-DEPARTURE-20261213-001/restart/after.md). For the twelve use three with initial counts $(1,5)$ or $(1,5,6)$, skipping the first entry's charge. Here is a check also allowing payments on the original six when the deadline is outside.

* Using the singleton with a mixed group, or crossing the two groups, leaves ordinary mixed groups of sizes at least four and possibly the singleton. Their next payment leaves ordinary groups of size at least three, or doubles one ordinary group, leaving a residual $S$ of size at least two and a mixed new six $Y$ with $M(S)$ or $p(Y)=0$. All names can meet an untouched ordinary group. For a member of $S$ take $Y$ even. To move elsewhere keep $S$ mixed. To fit the total when flipping one member of a mixed group, keep its other letters mixed. These links suffice by completeness of each menu.
* A first double leaves a singleton, an untouched ordinary group, and that same guard on $S,Y$ with $|S|=3$ or $4$. If the next payment is external to the guard, or spends just one member of it, the two-orientation rule gives ordinary groups, a second guard, or the first guard with one fewer $S$ letter. Spending only a $Y$ letter of the guard forces the remaining five and $S$ mixed. All names can meet the singleton if present, or an ordinary group if the singleton was spent.
* For a second payment within the guard, a double in $Y$ admits every assignment at the required total with $S$, the residual four of $Y$, and the fresh six mixed. A double in $S$ admits the case of both sixes even and any residual letters, and either six can change parity holding the other even. For a cross of $S,Y$ the shortened $Y$ must be mixed. The shortened $S$ may be mixed, or constant of one specified bit determined by the parities of the shortened $Y$ and the fresh six, as in [the two-service calculation](../../FIRST-DEPARTURE-20261213-001/restart/after.md). Even when just two $S$ names remain, either can flip between a mixed pair and this constant pair. Thus every name in the guard or the new six can flip with the singleton, fitting the total. The remaining ordinary group can do so too.

For a pair, its first service beats expiry with probability at most $1/4$. If it produced a mixed-even six, its own first double beats expiry with probability at most $1/2$ and leads to the exact ten. No intervening loss occurs inside before this. At odd parity the six is a pure parity class, so only future registrations count, at most $3v_6$ on list B after redemption.

## Check and iteration

[Exact rational calculation](prices.py), run with Python 3 and a 256 MiB address-space cap. The early averages use at most three draws. The two price lists through six are
$$
 A=(9/8,9/8,3/5,69/200,6/25,31/200,3/25),\qquad
 B=(9/8,9/8,29/40,37/100,29/100,29/160,29/200).
$$

| Entry | Upper bound for total next weight | Divided by current weight |
|---|---:|---:|
| Ten outside, A plus triggers | $97203/104000$ | 0.934645 or less |
| Twelve outside, A plus triggers | $17655211/17932200$ | 0.984554 or less |
| Twelve inside, B | $349387/3344000$ | 0.835855 or less |
| Sixteen, B | $850481/2796800$ | 0.912273 or less |
| Pair | $97203/832000$ | 0.934645 or less |
| One parity less up to two rows, B | at most $3799/4200$ | 0.904524 or less |

At each observed entry the expected sum of all next weights is less than $0.99$ times the present weight. Sum conditionally at all possible next birth times, using nonnegative counts. By iteration the expected total weight of paths after $j$ links is at most $0.99^j$ times the initial weight. A surviving path weighs at least $1/8$. Hence the conditional probability of even one such path is at most $\min(1,8\cdot0.99^j)$ from any specified entry. This also excludes an endless path selected in hindsight after an arbitrary finite history, by countable union. No two children were assumed independent. This is an upper bound on a count, not a measured survival frequency.

The proof covers repeated arbitrary changes of intermediate loss when each transition enters one of the listed parts. It does not require a ten to finish within two services to transmit to some different return. It does require the stated origin when following the sixteen itself. Continuing through a larger receipt-bearing part and then coming back can change the estimate. In particular, an argument about one altered list in a much larger part cannot count all the other lists a new loss may also divide. [A concrete obstruction](../mark/rebuild.md)
