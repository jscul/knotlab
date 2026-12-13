# What can enter one small part?

**Theorem.** Fix a reachable loss $h_0$ and its entire physical prefix. Draw uniformly from eligible names and then uniformly from legal partners. For **positivity**, the survival question reduces to a finite set of possible tests at entrances of fewer than $K$ names, for the [same fixed $K$](bounded.md). Each test uses one table of actual missing words, one subset of receipt names, and **one section of one omission**. We give both an exact limiting test and quantitative bounds on the effect of the exterior. Which tests are attainable from $h_0$ is part of the question. This is not a finite-state description of all subsequent growth.

## The data and the test

Take **any** finite continuation from $h_0$. Take a loss $h$ reached from $h_0$ by actual [links](../instrument.md), possibly $h_0$ itself, whose receipt $H$ is untouched. Select a current permission part $B$ descended from the part acting at $h$, of size $b<K$. This may be the cut immediately after $h$. Save the following.

1. The actual missing factor $M$ of $B$.
2. $D=B\cap H$. An intact six is a single group of mutually offered names, so it is wholly inside or wholly outside. The test below would also make sense with just a subset.
3. In the full physical omission of $h$, fix **all** letters outside $B\setminus D$, including both restored inputs of $h$, to one setting. Save the resulting missing-word predicate $S$ on $B\setminus D$. Try every setting, separately. Identify tests only by one consistent renaming of all three entries.

Call these data attainable. There are only finitely many different triples of entries at bounded size. This neither bounds the original prefix nor gives an algorithm deciding when all attainable triples have appeared.

Now grow the **entire** family starting at $M$, including every part it subsequently produces, by uniform eligible first names and uniform partners. In particular, no draw is restricted to the child one wants to follow. Run $S$ beside it on the same payments, with both old completions required and the receipt mixed as [usual](../information/update.md). Until a name of $D$ is used, count every actual loss $f$ whose refused surviving pair is common and is possible after the payment in this evolving section. Equivalently, the four rows for the payment and the watched meeting must all occur at one setting in the section just before $f$. This supplies the omitted precondition too. Spending a name of $D$ ends this first comparison, including on that draw.

Require some such $f$ to begin an infinite actual line on the same tape. All subsequent comparisons are fresh literal omissions of their respective causes in the actual local history. They impose no further condition on $D$ or $S$. No future draw is chosen. Call the probability of this event $p_\infty$ for that test.

## Why this preserves positivity

Actual parts have [independent missing factors and complete menus](../../FREE-CAUSE-20261212-001/turnover/names.md#how-to-follow-one-part). The family of $B$ has $b+4i$ names after $i$ services regardless of their outcomes. Its next service, when observed, has exactly the stated local law. Almost surely every finite service index is reached, since even a part of constant size has divergent summed first-name chances. Withholding a payment within this family can make no difference in a part already separate at its entrance. In particular once $f$ has been reached, future causal links from it all stay within this family and are tested there exactly, no matter what happens outside.

Suppose a global line survives. Almost surely it enters a part of size below $K$ between losses, by the bounded-return theorem. Here and below a visit can occur **between** the payments that are losses, long before the part next loses anything. At this visit choose the last loss $h$ on this line and its next one $f$. The link requires $H$ to be unused right through $f$. Every intervening physical payment is either in the family of $B$ or in its exterior. In the omitted history the predicates need not factor across this division. Nevertheless their payment operations on disjoint names commute, since each requires a conjunction of both old orientations, with its own parity determined by its own output. The restored inputs are never paid.

Take the four rows in the actual omission witnessing the link. Pull them back through every exterior payment. All four rows have the same exterior, hence one can take the **same** backward orientations for all four at every exterior payment. This gives one exterior assignment at entrance supporting the four local rows after the intervening local payments. It supplies exactly one of the saved sections, even when other exterior assignments would give different answers. No actual intervening payment was changed in this argument. Since the cuts, choices of $h,B$ and assignments form a countable list, positive global survival entails positive $p_\infty$ for some attainable test.

Conversely, positive $p_\infty$ implies a finite local word through a qualifying $f$ with positive conditional probability of survival from $f$. Use the finite prefix witnessing attainability. Until $f$ require only that this particular finite word be next, with no exterior work. If it has $j$ services and there were $N$ actual names at entrance, the extra factor for staying local is
$$
                     \prod_{i=0}^{j-1}\frac{b+4i}{N+4i}>0 .
$$
The saved exterior therefore works literally at $f$. All retained payments are legal in the omission, also directly by the [two-completion identity](../information/update.md). Thereafter unrestricted service in the whole family has the local future law and all tests from $f$ agree. This proves the converse. It uses the finite delay once. Multiplying such a delay over infinitely many returns would be unjustified.

## A limit using the real cost of waiting

If $D=H$, the first comparison already expires almost surely at a local service. Use no extra restriction. If $D$ is empty, independently allow the next local service while waiting for this first handover with probability
$$
                         (b+4i)/(b+4i+6)
$$
at service count $i$ so far. A failed trial ends only the opportunity for a **first** handover. Already reached losses go on with the unrestricted draws. This deadline is finite almost surely, yet admits every finite word with positive probability. Thus it preserves positivity by the same countable union over $f$.

There is also a quantitative reason for this particular deadline. On the full tape while $H$ is outside, at any intervening draw the rate of serving the family is $b+4i$ and that of touching $H$ is at least six, in units of inverse total size. Through arbitrary waits the chance that service beats touch is at most the displayed ratio. Conditional on that service its identity has the unchanged local law. One can first generate the local tape and use separate uniform numbers for each successive race, running the exterior conditional on the race outcome. The upper deadline then covers every service before expiry simultaneously. For this fixed entrance and $h$, the chance of an infinite line through some such $f$ is at most the probability of the union over sections with this common deadline. Using instead the product above, step by step, gives a lower event for the same union by ending first opportunities on **any** exterior service. Both statements concern just the first transfer into this family. Later deadlines, where required, are the actual ones on the local tape.

For one test let $p_d$ be the chance that one permitted first handover and enough further actual links to reach $d$ links in total exist, using the upper deadline when needed. Then
$$
 \Pr(\text{survival from }h_0)>0
 \quad\Longleftrightarrow\quad
 \text{some attainable test has }\inf_{d\ge1}p_d>0 .
$$
Indeed only finitely many first hits precede the deadline almost surely. Each later receipt also expires almost surely, simultaneously for the countably many payments. Thus every node has finitely many children. Existence to all finite depths on **one sample** gives an infinite path by repeatedly taking a child with unbounded remaining depth. Continuity of probability for decreasing events proves the formula. For fixed $d$ these probabilities admit certified approximations in principle. Expand the finite tree of histories, keeping all actual comparisons. Stop a branch at success or when all routes to depth $d$ have expired. For fixed $d$ the undecided probability tends to zero by the same finite-branching argument. Rational lower and upper sums therefore converge. This gives no uniform error estimate for replacing infinite depth by a finite one.

The [earlier physical limit](../../FREE-CAUSE-20261212-001/turnover/frontier.md#one-fixed-earlier-birth) works from a whole fixed root. Here the potential starting data have bounded size independent of that root. A single real six can serve as an upper price on the waiting period for one entrance even if the original outside has grown arbitrarily large. Several such tests can depend on one exterior receipt. Running independent copies of the deadline for different entrances has not been justified.
