# All earlier losses taken together

Let \(N_j=8+4j\). Cut the actual history just after payment m and start the [retained count](prune.md) with all \(N_m\) names. For a source specified by then we can use fewer whole parts if we already know all paths from it remain inside those parts. Let
\[
 b=2/1001,\qquad a=1-b.
\]
There is a numerical C so that for every \(j\ge m\), conditional on the prefix, the chance payment \(j+1\) is reached from **any** loss through m is at most
\[
 C (N_m/N_j)^b.
\]
The expectation of the count up through n after m is at most \(C' N_m^b N_n^a\). The size, delays, overlap and number of switches are all unrestricted.

## The rank calculation

Include pending opposite pairs in the estimate if desired, removing the six they issue only at redemption. A pair has rate two to redeem. Counting at most two new excluded pairs at each retained payment, the mean extra pending mass at time t from an initial v is bounded by
\[
 4\int_0^t \mathbb E M(u)e^{-2(t-u)}\,du.
\]
This leaves the upper order \(C v e^{4at}\) unchanged. No survival of any pending pair is required by the proof.

For the original count or the version with pending pairs, let \(d_j\) be its conditional mean at global rank j divided by \(N_j\), conditional at m. It is nonincreasing. Given the actual roster, a retained payment occurs with probability equal to its share of the names, and such a payment adds at most four to this count. Other births cannot add to it. Divide the conditional expectation by \(N_j+4\).

For \(N_j\ge 2N_m\), take \(e^{4t}=N_j/(2N_m)\). The holding times are independent of all the ranked choices. At t the expected population Z is \(N_j/2\), and its second moment is at most \( (1+4/N_m)(N_j/2)^2\) by the [family size calculation](../../WHICH-SEPARATION-20261214-001/free/supply.md#a-fixed-amount-of-auxiliary-time). Thus
\[
 \mathbb E[ Z\,{\bf1}_{Z\le N_j}]\ge N_j/2-\mathbb E Z^2/N_j\ge N_j/8.
\]
Averaging over the rank at t gives \(d_j N_j/8\le C v e^{4at}\), using \(N_m\ge8\). For earlier j use \(d_j\le d_m\). This proves the claim, with an extra factor \(v/N_m\) for a smaller initial collection. Summing the probabilities proves the count bound. The constants are sufficient, not fitted. For an isolated family starting at six, the same argument uses mean \(N_j/4\) and the corresponding second-moment factor \(1+4/6\).

## Almost sure bounds and their limitation

For each fixed earlier cut, the retained population and the cumulative number of payments it makes are \(O_\omega(n^{a+\epsilon})\) for every \(\epsilon>0\), almost surely. Apply the first-moment bound and Markov's inequality at dyadic n, sum the geometric probabilities and use monotonicity of the cumulative payments. The population is at most its initial value plus four times that count. The assertion holds at once for all fixed integer cuts and arbitrarily small rational \(\epsilon\). In particular the fraction reached from a fixed loss tends to zero almost surely **even on survival**, if survival has positive probability.

For \(m=\lfloor n^u\rfloor\), \(0<u<1\), the same argument gives order at most \(n^{1-b(1-u)+\epsilon}\) almost surely for the number of reached endpoints from the first m in \((n,2n]\). At each dyadic scale enlarge m to its value at the upper end of the scale and use the entire interval after that enlarged cutoff through twice the upper end. This covers the requested window for all sufficiently large scales. The reached sets are monotone in the allowed root list. There is no need to compare two different pruning rules pathwise.

This bound is about the **later endpoints** of lines from a specified earlier period. If survival has positive probability, a [positive fraction of all starts](../../ONE-HIDDEN-SUM-20261214-001/free/frequency.md) would support infinite lines almost surely. Those starts can be increasingly recent. An early start can influence a vanishing fraction of later births and still have infinitely many descendants.
