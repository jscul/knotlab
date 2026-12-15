# A bound for every beginning, every daughter and every legal payment

Start with one actual loss in a finite history. Count **every payment** among all descendants of its paying part, even after a division. Let \(j\) include the proposed target but exclude the source. Require that all six of the source's names have already paid strictly before the target. Use the [unchanged legal change](../plan/main.md), or any stronger condition. Then:

* Almost surely no infinite succession eventually has \(j\le11\) at every link. The whole set reached with this cap from any fixed source is finite in mean. This includes the shortest four-payment mechanism even if every alternative is allowed alongside it.
* On every infinite succession the lower limit of the mean of the \(j\)'s is greater than \(7.849\), almost surely. There is no upper limit on the individual \(j\)'s in this test.
* Writing \(v\) for the total initial size of the family after each source, the lower limit of the mean of \(j/v^{3/4}\) on any such succession is at least \(4/(e\,48^{1/4})\), where \(e=\exp(1)\). Below we give a further bound on variable delays using which payments can cause a loss.

The [independent calculation using the physical first turns](../audit/family.md) strengthens the cap to twelve and the lower limit to strictly above 8.6. One can also allow [arbitrary waits on particular fourth uses](mixed.md). The [size-adjusted bound](budget.md) applies with no cap. These are necessary conditions. The observation does not choose any of the payments.

## Three fictitious pairs give an upper bound

Here \(v\ge10\) since the [smallest possible loss](../../PAY-FOR-A-LOSS-20261215-001/earnings/three.md#the-five-charges) acts at size at least six. At family turn \(i+1\) the population is \(N=v+4i\). Work elsewhere can intervene but neither changes this count nor biases the next family pair. Each name in the family has chance \(2/N\) to be spent on that turn. Every such family has arbitrarily many future payments almost surely, since even the initial size gives a divergent sum of conditional chances if it waits forever.

Suppose \(r\) of the six remain just before the turn. Let \(q\) be the conditional chance to spend two of them. If a current part of size \(s\) contains \(u\) of the \(r\), its contribution to \(Nq\) is \(u(u-1)/(s-1)\le u\). For odd \(u\) this is at most \(u-1\), because every part size is even. Thus \(Nq\le2\lfloor r/2\rfloor\), and the probability of spending one is \(2r/N-2q\).

For any finite list of remaining turns use a comparison drawing with three marks. At each turn each mark has chance \(2/N\), mutually exclusive within a turn and independent from turn to turn. Write \(F_k\) for the probability of seeing each of \(k\) specified distinct marks in the list. Then \(F_0=1\), and these four values are decreasing and convex in \(k\). Indeed the second difference is the probability that the first \(k\) marks appear and the next two are both absent. Put \(H(2k)=F_k\) and interpolate linearly at odd \(r\).

The chance of fully spending the real \(r\) in this list is at most \(H(r)\). At an empty list this is immediate, even though \(H(1)=1/2\) there. Given the bound for the list after the next turn, the new upper estimate is
\[
 H(r)+{2r\over N}[H(r-1)-H(r)]
       +q[H(r-2)-2H(r-1)+H(r)] .
\]
Drop missing terms of zero probability. Convexity permits the upper value of \(q\). At even \(r=2k\) the increment is \(2k(F_{k-1}-F_k)/N\). At odd \(2k+1\) it is the average of the increments at \(2k\) and \(2k+2\). These are precisely the comparison updates. The proof does not treat the real six as three fixed pairs.

By inclusion and exclusion, each family turn \(j\) can therefore contribute a distinct next loss with chance at most
\[
 b_j(v)=1-3A_1+3A_2-A_3,\qquad
 A_l=\prod_{i=0}^{j-2}\left(1-\frac{2l}{v+4i}\right).
\]
The comparison probabilities decrease with \(v\), since one may delete marks independently at each step. No restriction on pairings, daughter sizes or timing of the work elsewhere enters this estimate. It counts even a turn which would in fact be a nonloss or fail every rival test.

## A single estimate that can be used again

Let each possible next link have nonnegative weight \(a(v,j)\) and suppose \(\sum_{j\ge1}a(v,j)b_j(v)\le\rho\) uniformly. The expected sum of products of these weights over all actual length \(d\) paths from the source is at most \(\rho^d\). This follows by successive conditioning at actual target ranks, when each link and the complete history it used are known. The outgoing family then begins at the new target. Sum over all ranks using nonnegative terms. This counts a candidate once for each distinct incoming line, never per restoring rival. It permits every switch among lines. It requires no independence between descendants. In particular neither a chosen line nor a collection of hindsight selections can escape the resulting bound.

At \(a=1\) through eleven and zero afterwards the exact comparison is
\[
          \sum_{j=1}^{11} b_j(10)={32558648\over37182145}<1,
 \qquad   \sum_{j=1}^{12} b_j(10)={40449322\over37182145}>1.
\]
The former gives a convergent sum even over all generations. The latter is a limitation of this comparison only. A larger cap is possible when the initial size is larger, including different caps on the same line, provided the upper sums stay uniformly below one.

For \(x=82/125\) take \(a=x^j\). Summing the first 80 terms and using \(x^{81}/(1-x)\) for the tail gives \(\rho<0.036542<x^{7.849}\) at the smallest opening. Thus even for some \(u>7.849\) the chance of any line of length \(d\) with average at most \(u\) is at most \((0.036542/x^u)^d\), a summable bound. The [rational arithmetic](turns.py) checks both inequalities by integer powers and the exact sums by two formulas. A six-size pilot took 0.01 seconds. The full calculation took 0.03 seconds at 11 MiB with a 512 MiB limit. Run with `python3 -B turns.py` in this directory.

Finally, assigning distinct positions for the three marks gives \(b_j(v)\le48\binom{j-1}3/v^3\). With \(x=\exp(-\lambda/v^{3/4})\) the sum with weights \(x^j\) is at most
\[
 {48\over v^3}\left({x\over1-x}\right)^4\le {48\over\lambda^4}.
\]
Taking \(\lambda=e\,48^{1/4}\) and summing as above proves the normalized assertion. Countably many fixed starts suffice also for eventual statements. A fixed higher service bound has not been ruled out by these tests.
