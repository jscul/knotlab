# Nearly every opportunity can work for many generations

**The finite result.** Fix \(R\ge1\) payments per link, a depth \(d\ge1\), and an error allowance. There is a reachable finite starting loss such that with probability as close to one as specified the first \(R\) services of each source through \(d\) generations are **all** distinct, directly reached losses in different daughter families. At a single rank fixed in advance in the original family, all \(R^d\) final losses are still fresh. Each has its entire resulting family unserved. Every link uses a legal single replacement. This is maximal branching at that gap, even at \(R=2\) where [every continuing line dies out almost surely](../../PAY-THE-FAMILY-20261215-001/costs/proof.md).

**Common final kind.** With a different finite start, one can in expectation have at least \((36/91-\epsilon)R^d\) fresh reached copies of the original fourteen-name loss at birth 35 at a single preassigned rank. This matches the complete prepayment relation and pair. It is *not* the type at the beginning of these \(d\) generations. At gap three there is a paid entrance from that very 35 to each of these starts. Its price is essential.

## The drawing

Use the [exact preparation and legal comparison](../costs/nested.md). For the first assertion take a cross in \(F_{d+1}(0)\). For the second take a cross in \(F_d(0)\). Use \(m\) a multiple of three, larger than \(R+2\). Write \(b=14m\) in the first case and \(b=14\) in the second, so each terminal payment acts in \(b\) names. There are \(V=b m^d+4\) names after the initial loss. All earlier preparation, including the already separated groups of 22, is paid. The clock in this proof starts at that loss and counts its full family. Outside work is unrestricted.

At each internal source the acting size is \(ms\) where \(s\ge b\) is a child's size. After \(j<R\) good services the next service selects a still-untouched spectator with probability
\[
 \frac{(m-2-j)s}{ms+4+4j}.
\]
Require only a cross in different immediate children at every such selection with further nested preparation. Its conditional probability is \((m-1)(s/m)/(s-1)>1-1/m\). In the second assertion simply record which pair was drawn on the fourteen at the last step. Every possible pair remains in the probability. The actual rank is paid whether or not it helps.

There are \(T=1+R+\cdots+R^{d-1}\) internal sources. The chance of any failure of the selection and cross requirements is at most \(TR(4+2R)/m\), by the displayed conditional prices and \(s\ge14\). One way to make this union bound precise is to test each possible position once, conditional only on the past when its source is born. The direct tests of the first \(R\) services of that source have their ordinary law. Test a position as soon as its own path has been discovered, even if another requirement later fails. Never condition a child's future on its siblings succeeding. If all tests succeed then no earlier sister was served again before the last selected sister, exactly the intervening work allowed by the matched comparison. The same changed pair can serve all children of one source. Each comparison ends at its own target, with no simultaneous change of multiple causes. Each birth is counted once.

## One common rank

In the uniform-first drawing, independent exponential waits of rate one at the names followed by uniform partner choice reproduce the exact ranked law. A family with \(v\) names has rate \(v\) and adds four each time. Its own gaps in this auxiliary time are independent exponentials of successive rates \(v+4j\), regardless of other work. This follows by racing the current waits and restarting them by memorylessness. There is no finite accumulation since the sum of the mean gaps diverges and the sum of the variances is finite.

Put \(L=2(R+\log(mT))\) using the natural logarithm and
\[
 t=\frac{2dL}{bm},\qquad n=\lfloor Vt\rfloor .
\]
For each internal source the conditional probability at birth that its \(R\)th service takes longer than \(L/(bm)\) is at most \(2^R\exp(-L/2)\le1/(mT)\). Indeed the rates are at least \(bm\), and the exponential moment at half that rate costs at most two per wait. Except on probability at most \(1/m\), every reached terminal is born by \(t/2\) when the selection tests pass. The probability that any terminal family receives a further service by \(2t\), counted from its own birth, is at most \(2t(b+4)R^d\) by its initial rate. This pays even for the earliest terminal. These bounds do not require independence of tests across generations.

Finally the original family's rank \(n\) occurs with mean time between \(n/(V+4n)\) and \(n/V\), and variance at most \(n/V^2\). For \(t\le1/32,\ Vt\ge16\), the mean is between \(3t/4\) and \(t\). The chance of missing \([t/2,2t]\) is at most \(16/(Vt)\). Thus the total error is at most
\[
 \eta=\frac{TR(4+2R)+1}{m}+2t(b+4)R^d+\frac{16}{Vt}.
\]
This tends to zero. The observation rank is deterministic. Reading the clocks neither orders the payments nor biases their partners.

For the common-kind claim preassign an independent uniform draw of one of the 91 pairs to each potential terminal position. Reveal it only on arrival there. This generates the ordinary law since the selection of that fresh fourteen precedes the draw within it. Even if failure depends on revealed draws, at most \(R^d\) successes are lost on failure. Thus the expected fresh copies of the 35 kind are at least \((36/91-\eta)R^d\). The same statement with \(60/91\) counts both fourteen-name loss kinds. No independence assumption after conditioning on the completed experiment is needed.

## How expensive is this?

For fixed \(R\ge2\) one may, for example, take \(m\) the next multiple of three at least \(R^{2d}+R+3\) as depth grows. Then \(\eta\to0\). The supplied size is \(\exp(O_R(d^2))\). At gap three the [named path from 35](../costs/nested.md#a-genuine-entrance-from-the-same-fixed-loss-and-its-cost) pays for the entire preparation during genuine links. With \(a\) prescribed services from 35, its chance is at most \(9^{-a}\) and strictly positive. Even multiplying by \(3^d\) leaves this one route below one. No lower bound uniform in depth has been shown for reaching the favorable state. A return criterion comparing like with like has to include that expense or find another entrance. Counting only the favorable interval can be misleading at **every** fixed observation depth.
