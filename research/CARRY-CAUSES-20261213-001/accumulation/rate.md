# How much of one history can have the same cause?

Fix the actual finite history **ending at** a loss $h$. Draw the eligible first name uniformly, then its partner uniformly. Track every later loss reached by [true links](../instrument.md). Count one payment once even if several paths reach it. Let $H_h(n)$ be this cumulative count after $n$ more births in the **whole** growth. We give a finite test for every strict lower bound on the growth exponent of its mean, then say what this implies for a single record.

## The mean

For a fresh loss of type $X$ let $v_X$ be the total size of its daughters, including the one holding the six just born. At service $j$ of the **whole daughter family** let $m_X(j)$ be the mean number of later copies of $X$ reached from it, each with all its own daughters still unused. Use the [prepayment table and paid pair](finite.md) to identify the type, and the history to test the links. Include the starting type among the reachable ones. Then
$$
\begin{aligned}
 \theta(h)&=\lim_{n\to\infty}\frac{\log(1+\mathbb E H_h(n))}{\log n}\\
 &=\sup\left(\{0\}\cup\left\{q\ge0:\ 
      m_X(j)>\prod_{i=0}^{j-1}\left(1+\frac{4q}{v_X+4i}\right)
     \ \text{for some reachable } X,\ j\ge1\right\}\right).
\end{aligned}
$$
This is in $[0,1)$ by the [strict saving](share.md). It is positive exactly when the probability of survival is positive by the [finite test at zero](finite.md). For rational $q$ a proposed finite witness is checked by rational arithmetic. No successful witness at zero is known.

[Full proof of the identity](../active/rate.md). Here is why the strict comparison is the one to make. Give each eligible name an independent rate-one clock. For a fresh type $X$ write $f_X(t)$ for the mean of all its unused reached copies, **including** itself if unserved, at auxiliary time $t$. Fresh copies present at $t$ can be followed separately, so $f_X(t+s)\ge f_X(t)f_X(s)$. Its rate $\lambda_X=\sup_{t>0}\log(f_X(t))/t$ is also its limiting rate.

The product in the test is the reciprocal of the mean discount at rate $4q$ through $j$ services. If every service count fails the test then averaging over the count reached at time $t$ gives $f_X(t)\le e^{4qt}$, including one at rank zero. If one strict test passes, it also passes at a slightly larger $q'$. Repeat the test from all selected fresh copies, discounting through the time they are **observed** as fresh. Their expected discounted count grows geometrically. This already forces $\lambda_X\ge4q'$. Indeed observation comes no earlier than actual payment. The integral of $e^{-4q't}f_X(t)$ equals the expected sum of discounts at **all** reached $X$ payments, including the root, divided by $v_X+4q'$. Condition at each payment for this identity. Selection later could bias the time for which a copy has already been unserved.

By finite mean cost between bounded losses, the maximum of zero and the rates of reachable bounded types is $4\theta(h)$. The [calculation](../active/rate.md#all-reached-losses-in-auxiliary-time) uses the time remaining after each change of class. The expected waiting time for $n$ global births is $\tfrac14\log n+O_h(1)$. The proof controls both early and late arrivals before replacing auxiliary time with birth count.

## One actual history

Let $M$ be the finite threshold from the [bounded-loss argument](finite.md#a-finite-set-of-sizes-that-every-surviving-line-has-to-use). Let $R$ be the types of acting size at most $M$ reached **infinitely often** from $h$ on this history. For a fresh occurrence of $X$, use $\theta(X)$ for its forward mean exponent. Almost surely
$$
 \lim_{n\to\infty}\frac{\log(1+H_h(n))}{\log n}
   =\max(\{0\}\cup\{\theta(X):X\in R\})
   =\max(\{0\}\cup\{\lambda_X/4:X\in R\}).
$$
The limit is positive exactly on survival up to a null event. Its maximum possible value $\theta(h)$ occurs with positive probability. We do not establish that all surviving records have the same exponent.

**Upper bound.** From each actual payment of type $X$ the limsup of the exponent of its own reached count is almost surely at most $\theta(X)$. Apply Markov's inequality at $n=2^i$ using the mean bound at an exponent strictly below any proposed larger upper exponent. The failure probabilities sum. Monotonicity fills the gaps. This holds simultaneously at all payments by conditioning on each possible finite prefix.

Almost surely a given loss reaches only finitely many losses with all subsequent payments on the linking path larger than $M$, and finitely many first bounded endpoints. Take this statement simultaneously at all actual losses too. There are only finitely many occurrences of bounded types outside $R$ in the reached history. On any path to a later loss take the **last** such occurrence, or $h$ if none. Until the next bounded payment there are only finitely many possible losses over all such paths. The next bounded payment belongs to a finite list of roots of types in $R$. Their unrestricted descendant counts therefore bound the remainder by a **finite sum**, even allowing an overlap. The simultaneous bounds justify choosing this list in hindsight.

**Lower bound.** At each reached payment of type $X$, every fixed finite continuation from fresh $X$ to a reached $Y$ has a fixed positive conditional probability in its own family. Global interleaving cannot stop this family forever. If $X$ recurs, every reachable bounded $Y$ recurs almost surely. For each fixed cutoff use the event of reaching another $Y$ after it. Conditional probabilities given increasing prefixes converge to the event indicator, so a positive lower bound infinitely often excludes failure. Apply this to all cutoffs. Thus the two maxima agree.

Take a recurrent $Y$ with $\lambda_Y>0$ and a rational $0<q<\lambda_Y/4$. At some fixed length $T$ the mean number of **new** unused $Y$ copies, after a finite cap, exceeds $e^{4qT}$. Use the [independent-family proof](population.md#when-survival-has-positive-probability) with a growth factor strictly between these two numbers. With a fixed positive chance at a fresh $Y$, at all sufficiently late global ranks there are at least $n^q$ still unused reached copies, each having its own actual infinite future. The finite elapsed opening and all outside births only change the additive constant in the clock comparison. Use conditional convergence at repeated reached $Y$ births again. This conclusion holds almost surely on recurrence, simultaneously for every smaller rational $q$. This bounds the liminf, even by counting only these unused copies. Positivity on survival also follows from the [population bound](population.md).

Finally, if $\theta(h)>0$ choose a bounded maximizing $Y$, reach it by a finite preparation and use **one** successful finite test at zero. With positive probability it makes $Y$ recur. The preceding argument then gives every smaller exponent on that same event. No intersection of separate positive-probability trials at successively higher rates is needed. At $\theta(h)=0$ the upper bound suffices. [Independent review](../qreview/rate.md)

This is a reduction. It gives neither the value of the exponent at birth 35 nor the sign of its survival probability. The [387-service exclusion](idle.md) concerns one type and a bounded range of tests.
