# Cost at a common observation rank

All ranks count services in the postpayment family of the specified loss. Unrelated outside services may interleave freely. The weighting chooses a uniform eligible first name and then a uniform legal partner. Put $r=k-2$, $v=6r+16$, and $[s]_n=\prod_{i=0}^{n-1}(s+4i)$, with $[s]_0=1$. The family begins with $r$ separate sixes and the sixteen bearing the source receipt. Each service adds four names in its original family. Service allocations therefore have the reinforced-urn law, independently of local ranked choices. The [physical construction](proof.md) identifies the fixed source and the missing-table comparisons used below.

## A fully charged lower bound

In one fresh even six the construction takes $L=4+7(k-3)=7r-3$ local services. In the initial three doubles the successive conditional shares are $1,6/45,1/91$. At a subsequent seven-service cell with $t$ current sixes, rows numbered from $j=0$, the numbers of acceptable unordered pairs are
$$
 (15t,\ 6,\ 1,\ 45,\ 6,\ 36,\ 32).
$$
The first chooses two names in any current six. The next two doubles exhaust its remaining four. Any of the three new sixes may supply the next double, giving 45 choices. Its second double uses two of the four old names. Its new receipts must then cross. Finally either of its last two old names can cross one of the other sixteen. Conditional on this service in the original six's family, each indicated pair has probability at least $2/[S(6t+4j-1)]$, where $S=6+4(3+7(t-3)+j)$. Earlier private factors are already separate.

Multiply these shares for $t=3,\ldots,k-1$, then multiply by $(6k)/(6+4(L-1))$ and by the full matching pair share $6(k-1)/(6k-1)$. Denote this rational lower bound by $\beta_k$; $\beta_3=8/7735$. The named 35 entrance has probability at least
$$
 \frac19\,\beta_k\prod_{i=0}^{L-1}\frac{6+4i}{22+4i}
$$
to reach $X_k$ at rank $1+L$. The first service redeems its pair among eighteen names, then its sibling sixteen stays idle through $L$ services. Call this bound $\gamma_k$. For $k=3,4$ its values are $8/2686255$ and $73728/14388931799471538434125$, respectively.

From $X_k$ the expected number of unused matching copies at common rank $N\ge L$ is at least
$$
 r\beta_k\binom NL \frac{[6]_L[6(r-1)]_{N-L}}{[v]_N}.
$$
Give one specified six exactly $L$ services, none to the sixteen, and allow arbitrary services in the other sixes. For $r=1$ the expression vanishes unless $N=L$. For $r>1$ the adjacent-rank comparison reduces to the sign of $L(6r+12)-22(N+1)$. One maximizing integer is $\max\{L,\lfloor L(3r+6)/11\rfloor\}$. For $r\ge2$ the probability of two distinct unused self-copies at $N=2L$ is at least
$$
 \binom r2\binom{2L}{L}\frac{[6]_L^2}{[v]_{2L}}\beta_k^2.
$$
On each designated event exactly the two named starting sixes receive services. Different choices of that pair give disjoint events. Conditional on the allocations, the actual preparations have independent ranked choices. Each causal link uses its own single omission.

The two stages can also be priced on **one clock starting at 35**. At the end of the entrance the original family contains $S_0=18+4(1+L)$ names, of which $v$ are the new source's family. Multiply $\gamma_k$, the two-copy bound above, and $[v]_{2L}/[S_0]_{2L}$. The last factor allows all $2L$ subsequent services to occur in that new family while every other part of the original family waits. For $k=4$ this gives at least $4.638\times10^{-54}$ for two unused copies together at the fixed original-family rank $1+3L=34$, including the price of reaching their source.

## All causal intermediates at finite rank

Let $I_s$ count the services in an original daughter of size $s=6$ or 16 at rank $N$. Its exact law is
$$
 \Pr(I_s=i)=\binom Ni [s]_i[v-s]_{N-i}/[v]_N .
$$
Put $c_6=0,c_{16}=2$ (the two starting fives have each lost one place). If this daughter contains $l$ distinct unused $X_k$ copies then
$$
 I_s\ge T_s(l)=\max\left\{
 \left\lceil\frac{lv-s}{4}\right\rceil,\
 \left\lceil\frac{5((r+1)l-1)-c_s}{2}\right\rceil
 \right\}.
$$
Their wholly unused postfamilies are disjoint and each has size $v$ and $r+1$ nonpair parts. Each net nonpair increase requires a different supplier left with at most one loose name. Such depletion costs at least five endpoints from a six; the initial fives supply at most $c_s$ discount. All intervening physical work incurs its service cost. [Nonpair accounting](../../REBUILD-SPLITS-20261213-001/mix/proof.md#a-stronger-charge-when-more-than-a-pair-separates)

A direct successor of the original source must have occurred in the specified daughter before expiry. A later loss in one original daughter cannot introduce a subsequent loss in a different one by its omission, since they are independent already before that later loss. Inside the sixteen, the original two loose fives and the protected receipt give the previously proved ceiling $p_{16}=114281/1590680$. Its actual starting table, effective ending, and initial three-service calculation agree. Further constraints from the omission can only remove candidate witnesses. [Two-five guard](../../CARRY-CAUSES-20261213-001/turnover/first.md#two-original-lists-that-prevent-any-restored-meeting)

For a specified outside six a restoration requires a word beyond its full mixed-even entrance. An odd spectator on omitting $X_k$ forces both paid groups even. At fixed exterior their two restored letters must realize the two original five parities separately through every lift. A receipt use or the first cross between the two five-name labels destroys this possibility. Until such a cross, each within-label receipt inherits its label. At a cross the two lifts toggle both labelled sums; fixed restored inputs cannot satisfy both. In the sixteen just 20 of the initial 120 pairs avoid that ending; after a safe first service 46 of 190 remain. Use the effective rate-eight ending thereafter. The upper survival function at real time $t$ is
$$
 S(t)=\frac{24}{19}e^{-16t}+\frac{23}{171}e^{-8t}-\frac{68}{171}e^{-20t}.
$$
It solves successive-stage waiting equations with rates 16, 20, continuation shares $20/120$, $46/190$, then exponential deadline of rate eight. The first two services in a separate six cause no loss. Among three-service histories at most $d=128/455$ can already have paid one; any other history needs a fourth. The six's waits at rates $6,10,14,18$ are independent of the local ranked choices and exterior clock. For this one nonincreasing envelope evaluated at the earliest candidate time, put
$$
 J(b)=\prod_{a\in\{6,10,14\}}\frac{a}{a+b}
       \left(d+(1-d)\frac{18}{18+b}\right).
$$
This gives $p_6=(24/19)J(16)+(23/171)J(8)-(68/171)J(20)=47988401/980109585$. No independence between this gate and $I_s$ is claimed. [Three-service test](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md#the-first-three-local-draws) · [Exterior race](../../CARRY-CAUSES-20261213-001/turnover/first.md#the-opposite-pair-and-its-exterior)

The full expected count of **proper descendants**, allowing arbitrary causal intermediates and retrospection, is bounded by
$$
 B_k(N)=r\sum_{l\ge1}\min\{p_6,\Pr(I_6\ge T_6(l))\}
       +\sum_{l\ge1}\min\{p_{16},\Pr(I_{16}\ge T_{16}(l))\}.
$$
Each term charges the event of at least $l$ copies in one daughter once. $B_k$ is nondecreasing. The actual number currently untouched need not be.

| Sixes $k$ | Last rank with $B_k<1$ | Upper bound there | Best rank of one-arm lower | Lower mean there | Two-copy rank | Lower probability of two | Upper mean there |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 51 | .983894 | 4 | $2.68\,10^{-5}$ | | | |
| 4 | 62 | .989834 | 12 | $1.85\,10^{-17}$ | 22 | $3.48\,10^{-32}$ | .388733 |
| 5 | 79 | .994018 | 24 | $2.45\,10^{-31}$ | 36 | $9.47\,10^{-60}$ | .461248 |
| 8 | 135 | .995671 | 85 | $1.05\,10^{-79}$ | 78 | $2.67\,10^{-159}$ | .503103 |
| 16 | 331 | .998645 | 414 | $9.32\,10^{-238}$ | 190 | $2.90\,10^{-488}$ | .475577 |
| 32 | 817 | .995689 | 1806 | $3.05\,10^{-618}$ | 414 | $1.15\,10^{-1279}$ | .037869 |

All comparisons use exact rationals. From the repository root, run the following command for the table and subsequent finite range. Append the pilot flag for just $k=3,4$. The next rank in each row reaches or exceeds the ceiling of one for this upper estimate; the actual mean is undetermined there.

    python3 -B research/OFFERED-RETURNS-20261214-001/positive/price.py

**Every two-copy horizon.** At $N=14r-6$ the exact calculation for $2\le r\le47$ gives largest $B_{r+2}(N)<0.654453$, attained at $r=12$. For larger $r$, a daughter holding a copy has $I_s\ge(5r-2)/2$, and can contain at most $(16+4N)/v<10$ copies. Using rising and falling factorials, the allocation law gives $\mathbb E(I_s)^{\underline d}=(N)^{\underline d}(s/4)^{\overline d}/(v/4)^{\overline d}$. Bound the probability of the required count by that moment divided by $((5r-2)/2)^{\underline d}$. Hence
$$
 \mathbb E Z\le 10\,[r(3/2)^{\overline d}+(4)^{\overline d}]
       \left[\frac{14}{(3/2)((5/2)r-d)}\right]^d .
$$
At $d=9$ this decreases for $r\ge48$ and its value at 48 is less than .296691. The same upper bounds apply at earlier ranks by tail comparison. More generally, for large $r$ and $N\le r^2/[16\log_2(r+1)]$ take $d=\lceil8\log_2(r+1)\rceil\le r$. One copy needs $I_s\ge2r$. Its probability is at most $[N(d+3)/((3/2)r^2)]^d\le2^{-d}$. There are $r+1$ starting daughters and room for at most $O(r)$ copies in each. Thus the unrestricted mean is $O(r^{-6})$ throughout that rank range.

**Another marked type at exactly the same rank.** At $N=r$, matching $X_{r+2}$ is impossible by the endpoint charge for large $r$. The sixes can still offer many genuinely reached, wholly unused copies of a different type. For $r\ge100$, one named six receives exactly four services and the sixteen none with probability
$$
 \binom r4\frac{[6]_4[6(r-1)]_{r-4}}{[6r+16]_r}
 \ \ge\left(\frac{r-3}{2.5r+4}\right)^4
 \frac{(3/2)^{\overline4}}{24}
 \left(1-\frac{5.5}{1.5r+4}\right)^r
 >\frac1{2592}.
$$
Put the four designated draws last in the allocation formula and lower-bound each of the other $r-4$ factors by its first ratio. The first parenthesis exceeds $1/3$, the rising-factor quotient exceeds 2, and the last factor is at least $\exp[-5.5r/(1.5r-1.5)]>1/64$. Those four local services give $X_3$ with probability $\beta_3>1/1000$. For example $r=3{,}000{,}000$ guarantees more than one expected unused, genuinely reached $X_3$, with zero possible same-type copies at the same rank. The starting type has the finite, priced entrance from 35 above. This example uses an inequality, with no large construction run.

## Direct equal arity as the arity increases

On direct links only, an outside six has at most $K$ local services before effective expiry, with $\Pr(K\ge i)\le15/[(2i+3)(2i+5)]$. The local rates $6+4j$ race an external ending of rate at least eight. In the sixteen its internal stopping rate is at least eight and an isolation arrival is included. Here $\Pr(K\ge i)\le6/[(i+2)(i+3)]$ by the product of shares $(16+4j-8)/(16+4j)$. These tails sum for $i\ge1$ to $3/2$ and $2$, respectively. Each equal-arity direct return increases the nonpair count by $r$. With $\ell_n=\lceil5rn/2\rceil$ and $j_n=\ell_n-1$, the nonpair endpoint charge bounds the mean number over **all time** by
$$
 r\sum_{n\ge1}\frac{15}{(2\ell_n+3)(2\ell_n+5)}
 +\sum_{n\ge1}\frac6{(j_n+2)(j_n+3)}
 \le \left(\frac3{5r}+\frac{24}{25r^2}\right)\sum_{n\ge1}n^{-2}.
$$
Other payment types may take arbitrarily many intervening physical services. If one supplies a new causal explanation needed farther down a path, the all-time direct count omits that path. The finite-rank price above includes it.
