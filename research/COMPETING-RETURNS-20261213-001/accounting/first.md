# A succession that never runs out of suppliers keeps losing its earlier causes

**Theorem.** Under uniform eligible first name followed by uniform legal partner, begin with any physical six issued in the history. A single spends one of these six names with an outsider. A double spends two of the six together. Go to the six issued at the **first** double, then do the same again. Almost surely this gives an infinite succession from every such start. Yet at least $8/495$ of the steps in lower limiting proportion start an independent six from which **every single earlier omission has lost its effect**. No causal line from before such a step can enter that six's later work.

This extends to a restriction on arbitrary routes even selected in hindsight. Follow any succession taking the output of a payment using one or two names of the current supplier. An infinite succession avoiding these breaks must take a single or a later double on more than one step per thousand in the sense proved below. Physical descent need not mean causal descent.

**Previous results.** The [mixed collection argument](../../EIGHT-MAKERS-20261211-001/names/proof.md) supplies independent groups. The [ordinary crossing comparison](../../FREE-CAUSE-20261212-001/cross/draws.md) asks what one shortened group can pass on. Here the initial six can have an arbitrary exterior. We check *every* earlier single omission at a particular release and price the choices among replacement routes. [Independent check](../review/first.md)

## Why the fourth single matters

All calculations refer to the [physical missing relation](../../EIGHT-MAKERS-20261211-001/proof/identities.md). The six at its birth occurs only through its mixing requirement and its parity. Unrelated payments cannot change this form. After a single, both values of the spent slot are tested at the same surviving word. Thus the surviving slots still have to be mixed, and the other test uses their parity alone. More precisely, if a slot of $K$ meets an outsider $b$ to make $F$, the old constraint apart from mixing had the form $J(p(K),b,Z)$. The updated one is
$$
 M(K^-)M(F)\prod_{b=0,1} J(p(K^-)+1+p(F)+b,b,Z).
$$
All sums are modulo two. This identity applies until a double. After four singles the remaining two are opposite. Their orientation is unrestrained by everything else. They constitute an independent pair.

A waiting available name is eventually chosen or spent almost surely. If it remains, it has probability $1/(8+4n)$ of being first at the next birth after $n$ payments. Every name belongs to a complete menu of at least two. The divergent sum excludes perpetual waiting. Countably many names suffice. So the first double exists. After four singles it must redeem that pair, yielding exactly the independent mixed-even six.

Consider the omission of **any one** earlier payment on a legal matched tape through redemption. Omitting the supplier itself would leave missing inputs. Otherwise at most one of its original four singles is missing. If one is missing, its unspent original letter is fixed at a value $b$ on the omitted word. If none is missing take either $b$. An odd redeemed word would need both equal orientations on the final pair, including $bb$. In the backward test for each of the earlier retained singles choose that same $b$ on its original slot. Its partner then takes the required other value. This works as a formal sequence of choices even if later payments used earlier receipts. A failed orientation at any point already disqualifies the tested word. Otherwise all original letters have value $b$ at that supplier's birth, contradicting mixing. Thus **no odd word** of the new six works under any such omission.

Every supported exterior consequently allows exactly the actual mixed-even six. The new six enters only through mixing and parity. Subsequent actual work inside and outside that six factors in both replays, or the omission ceases to be legal. The redemption itself loses no old meeting. A later payment in the exterior cannot cause a loss inside an independent factor. Hence even a succession changing its immediate cause cannot carry any pre-redemption cause into that family's future. Several simultaneous omissions are a different test.

## A uniform chance, allowing all exterior waits

When $r$ slots have only seen singles, the first single's new receipt, and thereafter the most recent one, provides an intact mixed six as long as that receipt has not been touched. The last display joins the $r$ remaining names and this six only through their combined parity. For $r\ge3$ they share one complete menu. One can flip any selected pair by keeping the other letters mixed or making the two flipped letters opposite, fitting either combined parity. Outside service may change which combined parities are supported without spoiling this fact.

At the next touch of these $r+6$ names, with $z$ other names now in their menu, the conditional share giving another single on the original $r$ is at least
$$
 \frac{r(6+z)}{\binom{r+6}{2}+(r+6)z} \ \ge\ \frac r{r+6}
 \qquad (r=5,4,3).
$$
Summing the per-draw bounds through arbitrary waits is valid since some touch occurs almost surely. The newly issued receipt supplies the next six. Given a first single, the chance to reach four before any double is at least $(5/11)(4/10)(3/9)=2/33$.

If the first touch is a double, the old four $R$ and the new six $Q$ satisfy
$$
 M(Q)\,[M(R)\text{ or }p(Q)=0]\,J(1+p(R)+p(Q),Z).
$$
Until the next touch of either, all ten stay together. For pairs of watched names use ordinary mixing on both lists, possible at either total since both sizes are at least four. At that touch the share giving $Q$ a single is at least $6(4+z)/(45+10z)\ge8/15$. Consequently in the next **two** steps of the succession of first doubles there is conditional probability at least
$$
                  \delta=(8/15)(2/33)=16/495
$$
of a four-single redemption. This is conditional at each **issue**, irrespective of the earlier history. It does not require conditioning on the success of any later payment.

Group steps in twos. If $I_j$ records a break in block $j$, for $t>0$ the conditional mean of $\exp(-t I_j)$ is at most $1-\delta(1-e^{-t})$. For any $a<\delta$ choose $t>0$ small enough that $e^{ta}[1-\delta(1-e^{-t})]<1$. Iteration bounds the probability of fewer than $aj$ positive blocks in the first $j$ by the $j$th power of this number. These probabilities sum. Taking countably many $a$ increasing to $\delta$ proves the lower proportion $\delta/2$ per step. This is a bound on one process, for all countably many starting suppliers.

## Even if the ancestry is selected afterwards

For a current supplier specify its first, second or third double, or one of its first four singles. There cannot be more singles since four force an opposite pair when no earlier double was used. An unavailable choice ends that candidate. Each choice is recognized at the actual payment. A fixed word of $n$ such choices with $j$ exceptions to first doubles has at least $\lfloor n/2\rfloor-j$ disjoint two-step blocks of first doubles. The probability that this word is realized without the specified break is at most
$$
                (1-\delta)^{\lfloor n/2\rfloor-j}.
$$
Apply the conditional bound at the start of each such block. No exceptional choice is assumed independent of a previous success.

For $x=1/1000$ the sum of these bounds over $j\le xn$ is at most
$$
  (n+1)\,(6e/x)^{xn}\,(1-\delta)^{\lfloor n/2\rfloor-xn}.
$$
This uses $\binom nj6^j\le(6en/j)^j$ for $j>0$. The bound is summable since $x\log(6e/x)+(1/2-x)\log(1-\delta)<-0.006$. Almost surely from each start, every sufficiently long path avoiding a break has more than $n/1000$ exceptions. In particular the lower limiting proportion is at least $1/1000$.

If a fixed loss has infinitely many actual subsequent effects, trace their physical suppliers from the finite cut after that loss. Every later payment uses names descended by these steps from some supplier represented at the cut. Each supplier has finitely many direct users. Repeatedly choose one with arbitrarily late such effects below it. This yields an infinite supplier succession with no break after the cut, since a whole family beyond a break cannot contain those effects. Starting at the first completely fresh supplier on the path discards any partial initial information. The necessary proportion applies. This gives **no sufficient condition** for survival and imposes no density in global birth time.

In particular the two recurring roles in the [unequal histories](../rhythms/rates.md) must follow first doubles throughout. Their required surviving pair excludes a four-single redemption. Almost surely no such infinite realization is possible, even if the ratio, subsequent switches, slots and interleaving are all left undecided. The argument counts all starts and even allows unused opportunities. It does not exclude a different way to move the roles.

## Control drawing legal pairs uniformly

Under uniform legal pairs, almost surely only finitely many first doubles can be followed by *any* double on their newly issued supplier. In fact allow any first payment on two slots of a given supplier, with at most three such choices of ordinal. A second hit is one of at most fifteen pairs of the new six. This is the [two-hit bound with replacement](../../MOVE-CHOICES-20261212-001/free/occurrences.md#two-hits-on-the-same-producer-under-uniform-pairs). To account also for a second or third ordinal at the first payment, sum directly over supplier birth $t$ and payments $t<u<v$. At cuts with at least $c u^2,c v^2$ legal pairs the ordered probability is at most $(15/c)^2/(u^2 v^2)$ by conditioning first at $v$ and then at $u$. The sum converges. The earlier [quadratic menu theorem](../../RANDOM-WIDTH-20261211-001/rate/proof.md) gives such a fixed positive rational $c$ eventually, on a countable union of probability-one tests. Each early exceptional payment has only finitely many such uses. The broader [uniform-pair extinction theorem](../../FREE-CAUSE-20261212-001/turnover/pairs.md) already handles every causal path.
