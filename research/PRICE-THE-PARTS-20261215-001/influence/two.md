# Two immediate events distinguish subsets of different physical losses

Within a large pure ordinary part of size \(v\), put \(k=3\,\#\{\text{triple groups}\}\). The whole opening size is \(N=8+4n\). On making the switch in [the physical comparison](proof.md#from-one-physical-payment-to-a-uniform-interval-of-responses) the post-payment sizes agree. The low setting \(X\) shortened a four to a triple, while the high setting \(Z\) shortened a six to a five. Both released one opposite pair by hitting a triple. Thus the triple-name count changes from \(k\) to \(k-3\). We have kept spare untouched groups throughout and \(6\le k\le v\).

## A complete count of the first paying roles

Let \(U\) be the six issued on the first draw **after the opening**. For a same-group double with old remainder \(R\), the [two allowed input orientations](../../EIGHT-MAKERS-20261211-001/proof/identities.md#groups-that-can-still-meet-one-another) give the new restriction that \(U\) must mix and either \(U\) is even or \(R\) is mixed. With a one-name \(R\), the fresh even six separates, and the one survivor enters only the remaining total parity. With at least two names in \(R\), all names, including the old survivors and \(U\), remain in the same part. For a flip between an \(R\)-slot and a member of a spare ordinary group, take \(U\) mixed even so \(R\) has no restriction. For a flip between \(U\) and a spare group, keep \(R\) mixed and the other \(U\) letters mixed. Further spare letters fit the total. The other groups stay mutually connected. These flips put all names into one complete permission part. In either double there is no loss of a meeting between old survivors.

| First pair in this ordinary part | Number of unordered pairs | Size of the new part containing \(U\) | Old survivors losing meetings |
| --- | ---: | ---: | --- |
| Two slots within one triple | \(k\) | \(6\) | None |
| Slots from different triples | \(k(k-3)/2\) | \(v\) | Two distinct opposite pairs separate |
| One triple slot and one nontriple slot | \(k(v-k)\) | \(v+2\) | One opposite pair separates |
| Two nontriple slots | \(\binom{v-k}{2}\) | \(v+4\) | None |

The table exhausts \(\binom v2\) pairs. The first named unordered pair has global price \(2/[N(v-1)]\). Every daughter and every unchanged whole part supplies competing names at the second draw.

**A two-row event with no opening data.** Let \(D_n\) say the second unordered pair spends two slots issued by the first. It can be scored from these two rows, forgetting all old names and without seeing either relation. After the first payment, if the receipt's part has size \(u\), the conditional chance is \(30/[(N+4)(u-1)]\). Therefore this one ordinary opening part's contribution to \(\Pr(D_n)\), multiplied by \(N(N+4)/60\), is
\[
  {1\over v-1}\left[
   {k\over5}+{k(k-3)\over2(v-1)}
    +{k(v-k)\over v+1}
    +{(v-k)(v-k-1)\over 2(v+3)}\right].              \tag{2}
\]
Every other part has its own contribution with the same exterior on both histories.

**A two-payment event that observes lost old meetings.** In \(E_n\) of the [late comparison](proof.md#simultaneous-free-predictions-at-every-sufficiently-late-rank), precisely the third row of the table passes the first test. After its single opposite-pair release, the old main remainder of size \(b=v-4\) is together with the six new names in a part of size \(v+2\). The second pair hits this old remainder with probability \(b/(N+4)+6b/[(N+4)(v+1)]\), allowing either orientation. Thus this one part contributes to \(\Pr(E_n)\), in units \(2/[N(N+4)]\),
\[
       k(v-k)\,{(v-4)(v+7)\over(v-1)(v+1)}.             \tag{3}
\]
Only (2) requires just the two paid rows. The test (3) also uses the before-and-after meetings of survivors.

## One denominator for each actual payment

Take \(v=p+1\) for an odd prime \(p>11\). Subtract the result at \(k\) from that at \(k-3\) in (2). The term with denominator \((v-1)^2=p^2\) has new minus old numerator
\[
  [(k-3)(k-6)-k(k-3)]/2=-3(k-3).
\]
This numerator is nonzero modulo \(p\), since \(6\le k\le p+1\). All other terms in (2) have at most one factor \(p\) in their denominators. At another selected odd prime \(q\ne p\) of the same size range, its denominator may also contain \(p\) in \(q+2\) or \(q+4\), but to at most the first power when \(q+4<p^2\). Thus a signed sum over differing settings cannot vanish. To see this, multiply by a common denominator and reduce modulo \(p\) for any selected index on which the settings differ. The coefficient at that index alone survives after clearing the fractions with exactly two factors of \(p\). The common global normalization is the same on every route.

In (3) the single change contributes
\[
       -3(v-2k+3){(v-4)(v+7)\over(v-1)(v+1)}.
\]
At \(v=p+1\) its numerator stays nonzero modulo \(p\). Indeed \(k\) would have to equal 2 modulo \(p\), impossible for a multiple of three in \([0,p+1]\). Restrict the chosen primes so none divides another selected prime plus two. Clearing denominators again distinguishes all settings. The restriction is unnecessary for (2) but makes both scores work on the same set.

For completeness there are at least \(c x/\log x\) suitable primes between \(x\) and \(4x\) for all sufficiently large \(x\). Here is an elementary count. Put \(L(y)=\sum_{p\le y}\log p\). The primes strictly between \(m+1\) and \(2m+1\) divide \(\binom{2m+1}{m}\), and the analogous even bound uses \(\binom{2m}{m}\). Splitting in halves gives \(L(y)\le 2y\log 2+O(\log^2 y)\), paying \(O(\log y)\) per rounding. Conversely \(\binom{2m}{m}\ge4^m/(2m+1)\). In the prime expansion each power of \(p\) contributes at most one to its exponent by subtracting the two floor sums in the factorials. Powers beyond the first have combined log contribution at most \(\sqrt{2m}\log(2m)\). Hence \(L(y)\ge y\log 2-O(\sqrt y\log y)\). It follows that \(L(4x)-L(x)\ge c x\). Of the resulting primes discard conflicts of the form \(p\mid q+2\). For a given \(p\in[x,4x]\) there are at most five possible \(q+2\) in this interval shifted by two, and a given \(q+2\) has at most one prime divisor at least \(x\) for large \(x\). Greedily retaining one prime and removing its conflicts loses at most a fixed factor. Also \(q+4<p^2\) uniformly.

Put \(x=n^\eta/5\) for the positive exponent in the [occurrence proof](supply.md). At every sufficiently large \(n\) on one free history we have one actual last loss and later matched witness per selected prime, all in separate families. Every changed prefix has positive physical probability. Contributions from the untouched exterior cancel for these comparisons even when their own denominators contain a selected prime. Equations (2) and (3) are therefore injective on the full set of settings for each statistic separately, including the fixed-count subfamilies. The independent [literal physical replay](../controls/switch.py) checks a smaller control with 435 main pairs and both detached pairs per opening. At \(v=30\) the counts of main pairs giving fresh-part sizes \((6,30,32,34)\) are \((6,9,144,276)\) and \((3,0,81,351)\). The measured global probability difference in (2) is \(99366/92630263\).

## What precision buys

These are distinctions between exact probabilities. Among \(2^d\) probabilities in the unit interval some two are within \(1/(2^d-1)\). The same argument applies to the central fixed-count layer with its binomial size. Resolving every distinct setting by estimating just this scalar can therefore require exponentially fine precision in \(d\). Repeated independent observations starting on respective copies of two such states have total variation distance at most the number of repetitions times the one-trial probability gap, by coupling the two Bernoulli outcomes. This gives an exponential worst-pair lower bound on the repetitions for a fixed advantage using only this event.

Indeed for any prior over openings of the same size, one observation of \(D_n\) has at most \(6/(N+4)\) bits about the opening. The second pair can spend two new slots only when its first payer lies among the six. Hence its conditional probability \(p\le\epsilon_0=6/(N+4)\). Generate the same Bernoulli law by activating independently with probability \(\epsilon_0\), and producing a Bernoulli of parameter \(p/\epsilon_0\) on activation. Giving away the activation can only increase information, and yields at most one bit when active. Exact odds, one observed event and the quantitative information in long remote tapes are different statements.

One coarse ceiling for any such collection is \(O(\sqrt{N\log N})\) independent exact bits of variation in either additive immediate probability. This bound concerns the two formulas on disjoint pure ordinary parts. Up to a common constant, the denominator of every difference divides the square of the least common multiple of all \(v_i-1,v_i+1,v_i+3\). For \(v_i\le y\), its logarithm is \(O(y)\) by the upper prime count just proved and the \(O(\sqrt{y}\log y)\) cost of higher powers. For \(v_i>y\), summing the individual logarithms costs \(O(N\log y/y)\) since \(\sum_i v_i\le N\). Take \(y=\sqrt{N\log N}\). The range of the unnormalized scores is polynomial in \(N\), so only \(\exp[O(\sqrt{N\log N})]\) distinct rational levels can occur. The optimal exponent for exact distinctions under free growth remains open.
