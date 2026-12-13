# Independent check of the two prices

The upper rounding **0.947504** holds for the weighted destinations from one intact independent mixed-even six with one outside cause. For the specified opening with two released sixes, the new rate-eight calculation also gives its stated per-side bounds of **0.434473** on total divisions on histories with a first link and **0.401508** on distinct second losses. The latter two can be lowered to **0.411971** and **0.379007** with the same 512 terms by tightening only the tail multiplier. These are conditional prices under uniform eligible first name followed by uniform legal partner. [General certificate](../replay/universal_audit.md) · [Specified opening and stopping hypotheses](../accounting/price.md)

## General destination bill

At the independent outside stopping count $K=j$, a receipt issued at $i\ge3$ survives to the cut with conditional probability at most
$$
 \prod_{a=i}^{j-1}\frac{2a-1}{2a+3}
 =\frac{4i^2-1}{4j^2-1}\le(i/j)^2 .
$$
This estimate applies conditional on the actual loss at $i$. Dropping all subsequent survival conditions gives a sum of the expected issue indicators times these upper weights. Each indicator contributes at most one, and their sum through $j$ is at most $\lfloor j/2\rfloor$ by the rank estimate. The greatest weighted sum assigns that many unit contributions to the latest service positions. An integral of $(t/j)^2$ from $j/2$ to $j$ plus the last upper rectangle bounds it by $7j/24+1$. The division by the stopping mass is unnecessary because $K$ is independent of the local tape. [First deadline and rank bound](../accounting/universal.md#two-deadlines)

The continuation allowance is $G(k)=k/60$ through 15 live receipts. Above 15 the successive ratios of $G(k)+1/4$ are $2k/(2k-1)\le\sqrt{k/(k-1)}$. Thus $G(k)\le k/(60x)+(x-1)/4$ for every $x\ge1$, also on the initial linear portion since $k\le15x$ there. Substituting $x=\sqrt{(7j/24+1)/15}$ at $j\ge1024$ bounds the conditional total by
$$
 \tfrac12+(4j+2)\sqrt{(7j/24+1)/60}\le \tfrac12+\tfrac7{25}j^{3/2}.
$$
For the last inequality divide by $j^{3/2}$ in the square-root term. Both positive factors decrease in $j$, and squaring verifies it at 1024. The outside stopping mass is at most $(15/2)j^{-3}$. Integrating from $z=4095$ gives the reserve $(15/2)[1/(4z^2)+14/(25\sqrt z)]$.

I checked the finite supplier price by grouping **types of deficits**. At fixed $k$, start from the reward for $j+1$ intact suppliers. Give a deficit of $d=1,\ldots,6$ the extra reward $a_{6-d}(k)-a_6(k)$. An integer maximization over these six types, allowing repeats, gives the best extra reward at total deficit $2j$ using at most $j+1$ affected suppliers. This covers every feasible allocation of the spent names. At $k=0$ the rewards are the actual end-cut charges $R(r)$. At $k=15$ every reward is one, so larger $k$ cannot increase the maximum after subtracting the nonnegative affine slope times $k$. This is an upper bill over all allocations, some of which may be physically unattainable.

I used the separately written [finite-horizon rank calculation](../accounting/universal.py) through 512 and formed the record coefficients backwards from $c_{4096}=0$ using $c_i=w_iB_i+(2i-1)c_{i+1}/(2i+3)$. Replacing each coefficient by its suffix maximum gives nonnegative differences against the cumulative rank bounds. Integer upward rounding at scale $10^{20}$ gives upper millionths $470130$, $411742$ and $65634$ for the intercept, live receipts and tail. Summing before display rounding gives **947504**. The [replay checker](../replay/universal_audit.py) also returns that total with its different calculation using one supplier at a time. Its pilot and full certificates both ran successfully.

## The specified opening at effective rate eight

Include a loss on the service that first leaves its receipt isolated. A record already isolated at the cut requires no later service. For a live receipt, the stopping rate inside the family is at least eight. If the receipt shares a menu of size eight, the payment using the two other names also stops it. This is what permits using eight for the entire future of an effective record. The initial outside comparison has its own physical stopping rule. [Isolation and eight-name case](../review/isolation.md#the-rate)

With $k$ such records, $F(k)=4^k/\binom{2k}{k}$, $F(0)=1$. Its increments decrease and $8k[F(k)-F(k-1)]=4F(k)$. Ending several records at once saves at least their number times the last increment. Hence $(m-4)F(k)$ bounds the expected stopped value at the next family service, as required for the price of all work through the last effective ending. With $j$ services before the outside stop, the resulting rank allowance is $B_j=((j+1/2)F(\lfloor j/2\rfloor)-1/2)/2$. Deducting one split when counting second targets is valid because a first actual link has already divided. Its own birth cannot be a second target unless an earlier first link exists, so at least the earliest first link is excluded.

I recomputed the expected bill **backwards** over the eight exterior states $(s,r)$ and $j=511,\ldots,0$. At each state I averaged the stopping payoff, the value at $j+1$, and the two possible deteriorated states at the same $j$, weighted by their stated rates. I used the binomial expression for $F$ and rounded each expected value upward in units of $10^{-24}$. The published tail allowance gives upper millionths $32966$ for any first link, $434473$ for total divisions and $401508$ for second losses, including $45092$ of tail for the latter two. The forward [pricing program](../accounting/price.py) independently reproduces all four with its effective-rate option.

The tail can be tightened directly. Put $b_l=(l+3/4)F(l)$, an upper bound for either $B_{2l}$ or $B_{2l+1}$. Starting at $2l$, the conditional probability of at least two further local services is at most $\sigma_l=(4l+3)(4l+5)/[(4l+7)(4l+9)]$. A constant $D$ covers the tail by $Db_l$ if $D\ge(1-\sigma_l)/(1-\sigma_l b_{l+1}/b_l)$ at all remaining indices. Here that ratio is
$$
 \frac{(32l+48)(2l+1)}{(4l+7)(4l-1)}
 =4+\frac{32l+76}{16l^2+24l-7}.
$$
It decreases for $l\ge1$ and is at most eight there. At $l=256$ its value is $1409040/351571$. Using this constant throughout the remaining tail gives upper millionths $22591$ for the tail, $411971$ for divisions and $379007$ for distinct second losses per side. Before display rounding the last two upper charges are less than $0.411970898$ and $0.379006047$. Hence both sides together cost at most **0.823942** and **0.758013**, respectively. The first-link union bound stays **0.065932**. The two prices concern the two families of the specified opening. Neither estimate covers an arbitrary third change of cause outside the paid interval.
