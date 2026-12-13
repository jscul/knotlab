# How deep a branching history appears by itself

**Theorem.** Start from the single eight-name knot. Draw a uniform eligible name and then a uniform legal partner, without any preferred birth. Almost surely, **every finite depth of binary causal branching occurs**, with both children needing the same actual parent and every parent receipt used after both children and before any grandchild. The starting loss can change. This holds simultaneously for infinitely many disjoint finite occurrences at each fixed depth.

There is a sharper distinction between two observations of these same legal preparations. Let $n$ be the total birth count from the seed. Begin an observation at the redemption of a separate opposite pair to a new independent mixed-even six. Use [the payment list](../returns/queue.py) from row six on, identifying that six with the six at row five, and take the version making two new sixteens. The ninth local payment is the root loss. Depth $d$ counts **links** below this root. Both tests require the seven-payment completion of every parent through depth $d-1$ including its retirement. All exterior growth runs freely.

* If all services of the six's entire family must follow this exact order and slot choice, the greatest depth completed anywhere by $n$ is almost surely
$$
             \log_2\log n-\log_2\log\log n+O(1).
$$
* If each separated child family can carry on irrespective of when the other one does, with the local test below, the greatest depth completed anywhere by $n$ is almost surely
$$
             \log_2\log n+O(1).
$$
Here unmarked logs are natural. These upper bounds concern the two tests only. Their lower bounds give actual examples in unrestricted growth. Neither test changes the process. They give no practical estimate of the size needed for a first occurrence.

## Why the links are real in either order

The [opening in a single six](../../RENEW-CAUSES-20261213-001/renewal/together.md#the-preparation-including-the-links) needs no input from before the six's issue. The restored root sections and [two-child induction](../returns/another.md#one-infinite-physical-order-from-the-fourteenth-birth) therefore apply inside any such independent factor. All draws outside it commute with the actual and single-omission comparisons.

For the second test require the first sixteen local services, nine through the root and seven to give both children and retire the root, exactly as displayed. Thereafter at a completed parent let each of its two new sixteen-name parts use its **own** next seven services, including all its descendant parts in that count. Ignore when other parts act. The seven services double two disjoint pairs of one five, cross the two issued sixes, do the same with the other five, and double an old receipt pair. The order of the two fives and the slots within each indicated payment may vary. Only start the separate clocks on these new children after all seven services have succeeded. Failure ends this trial, with no effect on the actual births.

This independence needs the omission check. In a sixteen write $t_A,t_B$ for the two effective sums on the doubled groups before their crosses, $s_A,s_B$ for their remaining singletons and $W$ for the parent receipt. The two actual crosses force $t_A=t_B=1$, leaving $s_A+s_B+p(W)=\kappa$ at the old prescribed total. Omit just the first cross. The second still forces $t_B=1$. At **every** actual old setting the original sum now forces $t_A=1$, so the two corresponding mixed sixes are unrestricted at that sum. The whole second child's actual relation works simultaneously. Interchanging the fives proves the other case. The same statement at the opening uses either opposite setting of the remaining pair. In each case the needed restored section persists through the retirement and every subsequent service of the discarded parts or sister, since the full actual exterior works through both backward orientations. Thus subsequent separate histories give the literal links even when interleaved. All watches are tested where the loss occurs.

## What each trial costs

In a family of $m$ names an unordered legal pair in a menu of size $c$ has conditional chance $2/[m(c-1)]$ at a family service. For the prescribed order there are $L_d=9+7(2^d-1)$ services at $m=6+4i$, $0\le i<L_d$. Bound each factor between $2/[m(m-1)]$ and $2/m$. Summing logarithms gives success probability $\exp[-\Theta(d\,2^d)]$ as $d$ grows.

For the second test let $p_0>0$ be the probability of the fixed first sixteen services. In each later block the family sizes are $16+4i$ at $i=0,\ldots,6$. The acting menus have sizes
$$
            c=(16,20,24,12,16,20,8).
$$
The first and second doubles in a five retain a single complete menu. After the first cross the sixteen separates. After both crosses the two old singletons are with the old receipt. The numbers of unordered pairs for the seven steps are
$$
            a=(20,3,36,10,3,36,15).
$$
There are twenty initial choices across the two fives, three pairs in the residual three, and $6\cdot6$ possible crosses. These are actual distinct choices. The checks are invariant under these slot permutations. The price of a complete block and the success probability to depth $d\ge1$ are therefore
$$
        p=\prod_{i=0}^6\frac{2a_i}{(16+4i)(c_i-1)}
        =\frac9{2864202880},
        \qquad p_0 p^{2^d-2}.
$$
Given the parental block, the disjoint children use independent local tapes and fresh waiting times. The stipulated whole-family order *inside* each block was paid. With the slots fixed instead, put all $a_i=1$, again obtaining $\exp[-\Theta(2^d)]$ for a depth-$d$ trial. Thus freeing the relative order of the separate continuations accounts for the different order of the logarithmic correction.

## Many roots on one unrestricted history

Write $F(d)=d\,2^d$ in the first case and $F(d)=2^d$ in the second. In either case a fresh trial has probability between $\exp[-C F(d)]$ and $\exp[-c F(d)]$ for positive constants and all $d\ge1$. There are at most $n$ new starting redemptions before birth $n$. Conditional at each birth the corresponding future probability is at most the stated upper bound. The chance of seeing depth $d$ completed by $n$ is at most $n\exp[-cF(d)]$ even allowing trial overlap. Take $n=2^j$ and the smallest $d$ with $cF(d)\ge3\log n$. The probabilities sum, so almost surely only finitely many violations occur.

For the lower bound use the [independent opportunities from the seed](../../RENEW-CAUSES-20261213-001/escape/sharp.md#many-independent-opportunities-by-a-given-birth-count). Here are the relevant details. Rate-one clocks on eligible first names give the required ordering. From a separate pair the continuing part can almost surely set aside three separate pairs in finite time, observing no subsequent service of those three families. Fix a deterministic time $T$ for which this succeeds with probability greater than half. On success continue on two of those pairs and reserve the third. The earlier proof shows that for some $\rho>1$, almost surely one of the seed's disjoint starts has at least $\rho^j/2$ reserved generation-$j$ pairs eventually, each issued by auxiliary time $jT$ plus a finite random offset. This selection reads only the designating tapes. Conditional on them the reserved families have independent unused local histories. No reserved pair is used to make a later reservation.

Use $d_j$ maximal with $F(d_j)\le\eta j$. Allow each reserved pair elapsed time $j$ for redemption and its whole trial. Its first local service redeems it. Conditional on successful local pair choices, the mean time for the first test is $1/2+\sum_{i<L_{d_j}}1/(6+4i)$. In the second test the elapsed time is bounded by the sum of durations over all blocks, of mean at most $C'(1+2^{d_j})$. The waiting times are independent of the pair choices since the full local sizes in each block are deterministic. Fix $\eta>0$ so small that either mean is below $j/2$ eventually and $C\eta<\log\rho$. Each trial then completes successfully in time with probability at least $\exp(-C\eta j)/2$. On the specified designating tapes the probabilities that all reserved trials fail are eventually at most
$$
        \exp[-(\rho e^{-C\eta})^j/4] .
$$
These bounds sum. Consequently every sufficiently late generation supplies such a finite history, in disjoint families, by auxiliary time $j(T+1)+O_\omega(1)$. Global birth $n$ occurs at time $\frac14\log(n+2)+O_\omega(1)$ by the same clock estimate. Using monotonicity between cutoffs for both bounds gives $F(d)$ of order $\log n$ at the maximum. Inverting gives the two depths stated above.

**Scope.** The instructions identify occurrences. The draws themselves never followed an instruction. The event of success at every depth from any **one** of these roots in either test has probability zero since its depth-$d$ probability tends to zero and there are countably many possible starts. This distinction survives arbitrary interleaving of the separated descendants. The unrestricted survival question permits other ways of obtaining a next loss. [Review](../first/occurrence_review.md)

## Check on the local probabilities

The [independent menu read](blocks.py) computes each acting size from two-letter flips of the whole physical missing table on the replay. The first sixteen sizes are $6,10,14,18,22,26,30,34,38,6,10,14,6,10,14,28$. This gives
$$
 p_0=1/10817811549395939093747510211802734375 .
$$
The next seven sizes reproduce the block calculation above, with $p=1/11136020797440000$ for fixed slots. These are probabilities of the specified local work. The chance of all arrangements producing a given depth is a separate question. The first ten births took 0.22 seconds to check. The full 28 took 0.77 seconds and 57,208 KiB.

    timeout 55s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/PAY-RETURNS-20261213-001/accounting/blocks.py

Even allowing a choice of branch after all draws, almost surely no fixed root gives **one infinite line** of completed blocks in the second test. Beyond the opening, the expected number that can continue is multiplied at each generation by $2p<1$. Each successful block leaves two intact child parts with the same next-block probability. Sum over the countably many possible roots. This last argument still concerns the tested blocks. [Independent check of both rates](../first/occurrence_review.md) · [Check of retirement and timing](../review/budget.md)
