# How long until the later payments settle every prediction?

Use the whole opening roster of \(N=8+4n\) available names. Keep the correspondence of the inputs and the six new names from each payment. The observer receives every later payment. The [rule](../futures/proof.md) gives the following certificate from this list alone. Form the pieces of the input roster and count those in which both sums are possible before imposing the unknown opening table. Write d for that count and \(k=N/4\). Stop at the first time \(T\) when \(d=k\). This calculation may be expensive. No old meaning or order is attached to a name by the rule.

For \(m=0,1,\ldots\), let
\[
 a_m=\prod_{\ell=0}^{m-1}\left(1-\frac{2}{N+4\ell}\right),\qquad r_0=N-k.
\]
In number of unrestricted subsequent payments, the certificate time satisfies
\[
          a_m \le \Pr(T>m) \le
          \min\{1,\tbinom{r_0+1}2 a_m\}.
\]
Consequently the exponent is exactly \(1/2\) at every **fixed** opening size. In particular this time is finite almost surely but has infinite mean in whole births. This is the time to the certificate, not a lower bound on distinguishing two specified starts. In the rate clock with a draw at rate equal to the whole current roster, its mean lies between \(\tfrac12\log N-O(1)\) and \(\sum_{j=1}^{r_0}1/(j+1)\).

## Independent derivation of the count and a dimension estimate

For a viable input-sum tuple, a full class of opening words with those sums belongs to the opening missing table. The word of smallest weight in that class has as many ones as the tuple. Reverse an actual earlier payment on this word. If its six have odd weight choose equal old payers 00, otherwise choose opposite payers. Both completions occur in the predecessor table, since these are missing words. Each reverse step drops at least one 1 because the six are mixed. The original mixed even seed requires two. Thus there are at least \(n+2=k\) ones. A piece allowing just one raw sum has only zero, by the [even-sum fact](../../CROSSED-RETURN-20261214-001/relay/twotriples.md). In particular \(d\ge k\). At equality the tuple is forced.

Conversely take any viable tuple. When checking a payment backwards, merge the pieces hitting its issue into one on their other names and the two earlier payers. Its sum is one plus the binary sum of their labels. The requirements on the fillings within that issue depend just on the pieces lying wholly in it. In order to exclude both constant words, either there is an even such piece of sum one or there are two odd ones of opposite sums. Either condition can be kept by one affine equation on the d starting labels. Repeat through each of the n original payments and at the seed, also retaining the seed's total parity. The currently chosen tuple therefore lies in an affine subset of viable tuples of dimension at least \(d-k\). This uses the exact [backward test](../futures/proof.md) and works with odd pieces too. If \(r=d-k>0\), at least \(r+1\) coordinates vary. An affine subset of this dimension cannot have fewer varying coordinates because their total parity is fixed.

## The clock

A variable piece has at least one permission part with x names of the piece and y others, both positive. Otherwise parity is fixed on the union of its parts. Its rate of mergers with other pieces is at least \(2xy/(x+y-1)\ge2\). Each payment can contribute to at most two such rates. Any merger involving a variable piece actually joins **two** variable pieces, since a legal meeting toggles both current sums. Such a merger lowers d by at least one. No private payment can raise d and no other merger can raise it either. Indeed every raw sum after an internal use was available before it, and on joining pieces their original sums add. Thus r has rate at least \(r+1\) of dropping while positive. This comparison accounts for all other payments in the history.

With \(F(r)=r(r+1)/2\), each drop saves at least r and \(F(0)=0\). The conditional mean of F after one draw is at most \(1-2/(N+4\ell)\) times its present value. This proves the upper probability. A specified original name remains untouched with probability exactly \(a_m\), since every name has inclusion rate two. It would still form an odd singleton, which prevents pinning by complementation. This gives the lower probability, and summing logarithms gives \(a_m=\Theta_N((1+m)^{-1/2})\).

For the mean in the rate clock, the upper bound adds the waiting prices \(1/(r+1)\). For a lower bound let X count untouched original names at time t. Its instantaneous mean change is \(-2X\) and its squared jumps have total rate at most \(4X\) because each draw removes at most two. Thus \(E X=Ne^{-2t}\) and the variance is at most \(2Ne^{-2t}\) by integrating the squared-moment inequality. The chance of already being certified is at most \(2e^{2t}/N\). Integrate its complement up to \((\log N)/2\) to get the stated lower bound. The clock is a bookkeeping device. Nothing changes which payment growth selects.
