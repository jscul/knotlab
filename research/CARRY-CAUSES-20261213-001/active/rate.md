# The exact mean growth exponent from one fixed loss

**Standard statement.** Condition on a fixed finite physical prefix ending at an actual loss $h$. Under uniform eligible first name and uniform legal partner, let $H_h(n)$ be the distinct strictly later losses reached from $h$ by literal single-omission links through the next $n$ **global** services. For a reachable loss type $X$, write $v_X$ for the total family size immediately after its payment. Its type consists of the prepayment factor and its paid pair. Let $m_X(j)$ be the mean number of strict reached copies of $X$ at the $j$th local service of a fresh $X$ family for which the copy's entire postpayment family is still unserved. Define
$$
 G_{v,q}(j)=\prod_{i=0}^{j-1}\left(1+\frac{4q}{v+4i}\right).
$$
Then the limit exists and satisfies
$$
 \lim_{n\to\infty}\frac{\log(1+\mathbb E_h H_h(n))}{\log n}
 =\sup\Big(\{0\}\cup
     \{q\ge0:\ m_X(j)>G_{v_X,q}(j)
          \text{ for some reachable }X,\ j\ge1\}\Big).                 \tag{1}
$$
The supremum lies in $[0,1]$. If positive, every $q$ below it passes such a strict finite test. The supremum itself does not. The rate pertains to this fixed source and the mean of all distinct descendants in its actual competing families. No numerical value for the source is asserted here.

**Nearest known result.** At $q=0$, the finite test is exactly the [positive survival criterion](../accumulation/finite.md). The [growth gap](gap.md) controls the total expected count by passing through finitely many bounded types, including the first bounded endpoints of larger-only excursions. Here the finite test gives every strict lower exponent and the deterministic-time class argument gives the matching upper. We keep the fixed-rank and time comparisons separate.

## What one fresh type earns

For a fresh $X$ let $D_X(t)$ count all reached same-type copies whose whole postpayment family is still unused at auxiliary time $t$. Include the initial $X$ when its own family is untouched. Put $f_X(t)=\mathbb E_X D_X(t)$. All these counted families are pairwise disjoint. Conditional on the observed history at $t$, each may be followed with its own fresh type law, including the option that it remains entirely unserved for a further $s$. Their qualifying outputs are physically distinct and still reached from the original root. Therefore
$$
 f_X(t+s)\ge f_X(t)f_X(s),\qquad
 e^{-v_Xt}\le f_X(t)\le e^{4t}.
$$
For the upper bound each counted family has size $v_X$, and the expected total population of the original family is $v_Xe^{4t}$, since its rate is its size and a service adds four. The lower bound retains just the unserved root. It follows directly that
$$
 \lambda_X=\sup_{t>0}\frac{\log f_X(t)}t
           =\lim_{t\to\infty}\frac{\log f_X(t)}t .
$$
Indeed for fixed $T>0$ use $t=kT+r$, $0\le r<T$, and $f_X(r)\ge e^{-v_X T}$ in the lower limit. The upper bound follows from the supremum.

For this particular type we have the sharper equivalence
$$
    \exists j\ge1:\ m_X(j)>G_{v_X,q}(j)
             \quad\Longleftrightarrow\quad \lambda_X>4q,\qquad q\ge0. \tag{2}
$$
To see one implication, suppose every rank fails the strict test. The root's local count $N_v(t)$ has successive rates $v+4i$, independently of the ranked tape, with $v=v_X$. At rank zero the inclusive count is one, equal to $G_{v,q}(0)$. At positive rank the initial family has been served, so its inclusive mean equals the strict mean $m_X(j)$. Moreover
$$
        (v+4j)\big[G_{v,q}(j+1)-G_{v,q}(j)\big]=4qG_{v,q}(j).
$$
Thus $\mathbb E G_{v,q}(N_v(t))\le e^{4qt}$ by stopping its exponential compensator at finite ranks and applying nonnegativity. Averaging over the independent count gives $f_X(t)\le e^{4qt}$ and $\lambda_X\le4q$.

Conversely take a finite strict witness at $q$. By continuity of its product the same $j$ gives a strict witness at some $q'>q$. Starting with a currently fresh $X$, read its next $j$ family services and select every eligible strict unused self-copy at that cut. Repeat inside each selected copy. Distinct selections in one generation occupy disjoint actual families and all selections in different generations are different actual payments. The duration $L$ of one selection block, measured from the parent's selection time, is independent of its offspring choices. The independent exponential waits give
$$
        \mathbb E e^{-4q'L}=1/G_{v,q'}(j),\qquad
        b=\mathbb E\sum_{\rm children}e^{-4q'L}
          =m_X(j)/G_{v,q'}(j)>1 .
$$
Write $\sigma_g$ for the time at which the observer **selects** a child $g$. It may have been physically paid earlier. Induction conditional at each selected parent gives
$$
             \mathbb E\sum_{g\ {\rm in\ generation}\ k}
                   e^{-4q'\sigma_g}=b^k.
$$
Each such $g$ is already a valid unused copy at $\sigma_g$ and waits a further exponential time of rate $v$ for its first service. Hence
$$
 \int_0^\infty e^{-4q't} f_X(t)\,dt
       \ \ge\ (v+4q')^{-1}b^k\qquad(k\ge1).
$$
This counts time after selection, allows all unselected reached copies, and never double-counts a physical loss within the generation. The integral is infinite. If $\lambda_X<4q'$ it would be finite by $f_X(t)\le e^{\lambda_Xt}$. Thus $\lambda_X\ge4q'>4q$, completing (2). This proof avoids any inference of a deterministic-time mean from one isolated value of its rank mixture.

At $q=1$ the product telescopes to $(v+4j)/v$. The total postpayment population after $j$ services is exactly $v+4j$ and each qualifying family uses $v$ disjoint names. Strict inequality is impossible. At $q=0$ the product is one. Using only the six names of a receipt instead of its entire unused family would invalidate both the fresh-law step and the disjoint mass check.

## All reached losses in auxiliary time

Use the uniform finite bound $M$ on the recurrent acting widths and the finite mean number of larger-only losses **and first bounded endpoints** from each bounded type, as established in the [large-issuer estimate](../turnover/large.md#counting-the-intervening-losses-themselves). There is a finite initial allowance for one fixed source above $M$. Let
$$
     \Lambda=\max\big(\{0\}\cup
               \{\lambda_X:X\ \text{a reachable type of width at most }M\}\big).
$$
This is a maximum over a finite set. Let $H_h(t;\mathrm{time})$ denote the cumulative distinct strict descendants through auxiliary time $t$. We claim
$$
 \mathbb E_h H_h(t;\mathrm{time})\le
                  A_h e^{\Lambda t}(1+t)^r,                           \tag{3}
$$
where $r$ can be taken as the number of reachable bounded type classes. Within each class every type can reach every other through finite positive-probability scripts. Between classes the directed relation is acyclic. Its arrows come from a first bounded loss with only larger intermediate vertices on the witnessing chain. Every intervening physical row remains on the actual tape.

Fix $X,Y$ in one class $C$. From any currently unused $Y$, a fixed finite continuation yields a fresh $X$ still unused one time unit later with probability at least $a_{YX}>0$. A waiting $X=Y$ may be kept. Write $D_Y^X(s)$ for all currently unused reached $Y$'s from $X$. They are disjoint, so
$$
           a_{YX}\mathbb E_X D_Y^X(s)\le f_X(s+1)
                       \le e^{\Lambda(s+1)} .
$$
At each reached $Y$ birth in $[k,k+1]$, the chance its whole family stays idle to $k+1$ is at least $e^{-(M+4)}$. The mean number of all $C$ births in this interval starting from $X$ is therefore at most $A_C e^{\Lambda k}$, uniformly over $X\in C$. Initial births may be added separately.

Every path within this class is covered by charging the relevant larger-only losses and first bounded exits to its last bounded ancestor in $C$. At a reached $C$ birth of time $s$, their whole mean number is bounded by a common $B$. If a first bounded exit enters a strict successor class at time $u\ge s$, its future count through $t$ has its own type law at remaining time $t-u$. An observed exit can be used whether or not it was the only explanation of that path. Sum upper counts, allowing repeated explanations, and use the induction bound $A e^{\Lambda(t-s)}(1+t-s)^{r'}$ for the future of any such exit, with $r'$ the greatest exponent needed downstream. This bound is valid conditionally at the exit before summing over their number. Its upper size depends only on $s,t$. Thus a $C$ ancestor born in $[k,k+1]$ costs at most a constant multiple of $e^{\Lambda(t-k)}(1+t-k)^{r'}$ in conditional expectation, including its own large-only cluster. Its expected arrival count is at most $A_C e^{\Lambda k}$. Summing the product over $0\le k\le t$ gives $O(e^{\Lambda t}(1+t)^{r'+1})$. A terminal class uses just its finite cluster bound at each $C$ birth. This induction proves (3), including a one-off oversized opening. Allowing the whole time $t$ independently for each class in this multiplication would give the wrong exponential rate.

For comparison take **any** reachable type $X$, with no width restriction. A fixed finite witness reaches a fresh unused $X$ from $h$ by time one and can leave its entire family idle to then, with probability $p_{hX}>0$. For $X=h$ one may simply wait. Outside all these parts, arbitrary actual service is retained. Starting at that horizon gives
$$
          1+\mathbb E_h H_h(t+1;\mathrm{time})\ge p_{hX}f_X(t).
$$
At most the initial source could be counted by the right side without being a strict descendant. Together with (3) and nonnegativity of the cumulative rate this proves
$$
 \lim_{t\to\infty}\frac{\log(1+\mathbb E_h H_h(t;\mathrm{time}))}{t}
       =\Lambda
       =\sup\big(\{0\}\cup\{\lambda_X:X\ \text{any reachable type}\}\big).
                                                                    \tag{4}
$$
In particular unbounded acting types supply no larger exponent. Combining (2) and (4) identifies the right side of (1) with $\Lambda/4$.

## From auxiliary time to every late global birth

Write $N(t)$ for the **global** service count after the observed prefix, and $N_0$ for its initial global population. The holding time $\tau_n$ of the first $n$ services is independent of the global ranked tape. Its mean is $\sum_{i<n}(N_0+4i)^{-1}=\frac14\log n+O_{N_0}(1)$ and its variance is at most the finite $V_0=\sum_{i\ge0}(N_0+4i)^{-2}$. At $t_n=\mathbb E\tau_n+\sqrt{2V_0}$, Chebyshev's inequality gives $\Pr(\tau_n\le t_n)\ge1/2$. Since the actual cumulative count is monotone in the number of services, independence and (3) give
$$
  1+\mathbb E_h H_h(n)\le C_h (n+2)^{\Lambda/4}
                                (1+\log(n+2))^r.                      \tag{5}
$$
Using twice the mean time would suffice at zero exponential rate but would lose a factor in the exponent here.

For the reverse estimate we need to pay the excess number of global services, since a rare very large population can contribute to a mean. For any positive integer $p$ the process $y=N_0/4+N(t)$ jumps by one at rate $4y$. Put $g_p(y)=y(y+1)\cdots(y+p-1)$. Its drift is $4p g_p(y)$, because $g_p(y+1)/g_p(y)=(y+p)/y$. Stopping the compensated positive process at a finite count therefore gives
$$
                 \mathbb E N(t)^p\le g_p(N_0/4)e^{4pt}.
$$
Fix $0<\epsilon<1$ and take $t=(1-\epsilon)(\log n)/4$. The tail allowance is
$$
 \mathbb E[N(t){\bf1}_{N(t)>n}]
     \le g_p(N_0/4)n^{\,1-\epsilon p}=o(1)
$$
on choosing $p>1/\epsilon$. Pathwise, $H_h(t;\mathrm{time})\le H_h(n)$ on $N(t)\le n$ and $H_h(t;\mathrm{time})\le N(t)$ throughout. Consequently (4) gives
$$
 \liminf_{n\to\infty}\frac{\log(1+\mathbb E_h H_h(n))}{\log n}
                         \ge(1-\epsilon)\Lambda/4 .
$$
This lower bound is immediate from nonnegativity if $\Lambda=0$. Sending $\epsilon$ to zero and using (5) proves (1). The argument charges all physical births in the tail and never conditions a ranked meeting on the eventual global population.

Two additional consequences clarify the supremum. Rates $\lambda_X$ agree within any bounded strongly connected class. Indeed a finite observed conversion $X$ to a fresh $Y$, followed by an interval of length $t$ of $Y$ growth and conversion of each unused $Y$ back to $X$, gives $f_X(t+2)\ge c_{XY} f_Y(t)$ for some $c_{XY}>0$, and the reverse conversion gives equality of the limits. Also, whenever (1) is positive, **one** reachable bounded type attaining $\Lambda$ witnesses every $0\le q<\Lambda/4$, with service count allowed to depend on $q$. Rational $q$ gives a rational finite comparison. At the limiting exponent there is no strict witness. These claims do not require the numerical cutoff $M$ to be known.

The expectation averages every continuation of the fixed physical prefix, including trajectories which die out. A source selected after seeing its future has another sampling law. The almost sure status of the source and the finite tests actually passed on any one realized tape are separate from the mean exponent.
