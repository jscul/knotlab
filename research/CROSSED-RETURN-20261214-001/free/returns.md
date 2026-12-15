# How much freedom can the 16-payment return tolerate?

Use the unchanged eight-name rule. Start each trial at the birth of an independent mixed even six, or when it first becomes independent with all six names unused. Follow its **whole family**. Allow a child to start only upon being such a fresh six. Count physical births, once per start even if they have many explanations. Within this section keep the [mixed second service and separating third](check.md). Call that third payment \(e\) and its six \(W\). Charge every such entrance, of weight \(a=88/455\), before asking if any rival actually works. Require complete expenditure of \(W\) before the later service we test. The [sixteen-payment example](../relay/proof.md) qualifies.

## Three bounds on renewal

Under each of the following **separate** conditions the probability of a continuing succession of returns from a fixed start is zero. The family can wait arbitrarily long for service against other parts. Every part of the family competes.

1. Charge every newly issued independent six from the first eligible later test through **39** family services. The expected count is below \(0.976\). At 40 this particular estimate exceeds one. That is not evidence of survival. This clock counts all births in every descendant part and does not include a six issued before the test and released later.
2. With **no time limit**, charge every new six paid for after spending \(W\) by at least one of the twelve older surviving names from \(e\). Count even a six that first becomes separately even later while still untouched. The expected number is at most \(20768/36855\). A return paid from a set-aside old pair qualifies. All ways of earning such a return count even if only noticed retrospectively.
3. Allow completely younger inputs too. After spending \(W\), each of the ten older slots in the continuing part still present then can nominate **two** later fresh-six starts. The detached pair if still present can nominate one further start between them. No deadline. The expected number is at most \(2794/2835<1\). The nominations must be made by the time each fresh six starts, using only the past, or must cover *all* possibilities by a pathwise count of that strength. This is a bound on a chosen class of observations. It does not impose any nominations on the law.

In particular the returns in (2) need no restriction on the number of earlier losses still effective, waiting time, or order of preparation. The third rule concerns the number of observed opportunities and need not be imposed when using (2).

### Why the bounds can be used repeatedly

At the entry to each fresh six, regardless of its preceding history, the conditional law of its family services is the same. Indeed growth in independent factors cannot affect the part, family size grows by four at each service, and the conditional first name given service is uniform there. Eventual service has probability one by the divergent sum of the hazards. At each physical start, the history that identified it is already available. Sum the next-generation conditional upper bound over all such starts. Do this first for finite lists and horizons and then take increasing limits. If there are shared successes, charging them to every applicable parent gives an upper bound. No independence across starts or disjointness of their families is needed. Equivalently count paths, where each extension is registered by its endpoint time. The expected number at depth \(d\) is at most \(r^d\) for the corresponding \(r<1\). An infinite line, even selected in hindsight, would require at least one path at every depth. This also bounds changing between these tests when **one test per parent** is specified on entry. A union of the different lists chosen afterwards would need its own price.

### The clock through 39

The [finite checks](check.md) exclude a later loss scoring the stronger non-bypass test at steps seven and eight. Nothing earlier allows the six to be spent. At family service \(j\), with \(h=6+4(j-1)\), let \(k\) denote the number of \(W\) still unspent before drawing. Each has hazard \(2/h\). The probability of two spent together is \(d\). For \(k\ge2\) the untouched slots are interchangeable since the future inputs have not yet distinguished them. An exchange between two different complete parts permutes those parts and fixes every other name. Since each part has at least two names, this is impossible. Thus with common part size \(s\), complement symmetry and fixed parity of each factor give even \(s\), and
\[
 \frac{k(k-1)}{h(h-1)}\le d=\frac{k(k-1)}{h(s-1)}
 \le\frac{k(k-1)}{h(2\lceil k/2\rceil-1)}.
\]
At \(k=1\), \(d=0\). The probabilities of one and zero are \(2k/h-2d\) and \(1-2k/h+d\).

Count **every** service after complete spending from nine through \(T\) as a possible new issue. Optimize the remaining expected count backwards starting with zero after service \(T\). For \(k=0\) add one if \(j\ge9\). Otherwise take the larger of the two endpoint averages over \(k,k-1,k-2\) just given. The expression is affine in \(d\). Use the exact subprobabilities of each \(k\) after six services, including both opening types and every intermediate payment. [The rational calculation](prices.py) and [results](prices.json) give \(0.9752\) to four significant digits at 39 and more than one at 40. Even relaxing \(d\) to the whole interval \([0,k/h]\) when \(k>1\) gives \(0.9807\) at 39. [Separate calculation](../review/window.md)

### Without a deadline

Fix one of the twelve older surviving names \(z\) just after \(e\). Stop on its expenditure or at complete expenditure of \(W\), whichever comes first. Winning requires that \(z\) is still available **after** the last \(W\) service. The following values bound the chance to win for \(k=0,\ldots,6\) remaining:
\[
         g=(1,1/2,1/2,3/8,1/3,5/18,1/4).
\]
For one remaining, the chance of using it first is at most one half by equal hazards. For \(k\ge2\), set \(g_k=\max\{k g_{k-1}/(k+1), k g_{k-2}/(k+2)\}\). At any live step the drift of the value, with zero for a lost race, is at most
\[
 (2k/h-2d)(g_{k-1}-g_k)+d(g_{k-2}-g_k)-(2/h)g_k.
\]
A simultaneous hit of \(z\) and a \(W\) only subtracts a nonnegative term. The displayed upper is nonpositive at \(d=0,k/h\), so summing to any horizon bounds the win probability. The starting bound is \(1/4\).

Use the actual first competition at \(h=18,s=16\). Here \(d=1/9\), the one-slot probability is \(4/9\), and a continuing \(z\) is spent with one of those slots with probability \(12/(18\cdot15)\). This gives \(131/540\) for each of the ten continuing names and \(79/324\) for each of the two detached ones. The latter two live or die together. Multiply \(a\) by \(10(131/540)+2(79/324)\) for (2) or by \(20(131/540)+79/324\) for (3). The reason (2) works without a nomination is that each old name can be spent **once**.

For comparison, accepting just the first five fresh starts at any later times gives \(5a=88/91\). After the stricter through-six success of [weight \(1280/5686681\)](check.md), the same argument covers the first 4,442 fresh starts **after** that six-service observation. Those limits count physical offers as encountered, not the first successes after choosing by their outcomes. If several older intact sixes become independent at once, count each or use an explicit order fixed by that cut.

## Why the unrestricted question is harder

Changing an earlier pair requires at least one other name from that part. It must still be unused at the later test. It need not be spent by the successful payment. A single name can support many successive alternatives. If \(N\) names are present initially, the chance it survives \(j\) more payments is \(\prod_{i<j}(1-2/(N+4i))\), of order \(j^{-1/2}\). It expires almost surely but the expected wait is infinite. Even requiring two available names gives a survival lower bound \((N-4)/(N+4j-4)\) when \(N>4\), by the union bound on their hazards. Charging all work before that deadline has no finite upper by this method.

Consequently any one actual loss in a finite history has almost surely only finitely many direct successors under same-part single replacements. Every potential rival needs at least one of finitely many extra names and each eventually expires. If paths of unbounded finite length exist from **that one loss on one actual realization**, an infinite path follows by successively choosing a child with unbounded remaining lengths. Occurrences elsewhere with different starting losses do not give this premise.

[The continuing-part construction](../relay/onepiece.md) explains why the cap on younger opportunities is consequential. It can put arbitrarily many affected sixes in disjoint parts before a single extra is spent. Assigning distinct extras just to successes found in hindsight would ignore how many other fresh attempts could have been tried. The free price of generating the many possibilities, across alternative preparations and switches, remains a separate question.
