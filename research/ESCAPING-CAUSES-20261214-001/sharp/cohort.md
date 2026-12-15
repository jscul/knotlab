# How many earlier choices can one count distinguish after replacement?

**Result.** For each fixed positive number \(d\) of replacements, each finite number \(m\) of messages and each desired positive error, there is one finite preparation size with the following property. Choose among \(m\) equally priced legal histories from one knot. The present unmarked relation agrees under a single matching. The union of the last \(n\) issues consists of \(6n\) available names in one part. Draw every later birth freely, by uniform eligible first name then uniform legal partner.

Let the observer mark this union as generation zero. Whenever two marks of the same generation pay together, mark the six they issue as the next generation. Otherwise issue no mark. In either case remove spent names. At one specified later size of the whole history, or as soon afterward as no marks of generations below \(d\) remain, count just the living marks of generation \(d\). This **one number** distinguishes the \(m\) messages with error below the chosen tolerance under every input. No choice of future payers, grouping of the marks, tally of past outcomes, observation of waiting time or test of identity enters the count. The observation requires following the marks. They are invisible to the law.

This is a bound for a collection. A single issue can have many different predictive laws while transmitting [bounded information at retirement](../cost/check.md). The distinction here is that an increasingly large batch can be prepared. The size sufficient at a given depth need not suffice at greater depths. The [design](../plan/cohort.md) does not require any particular pair to be drawn.

## The common start and its first service

Use the [construction](common.md) with \(K=2048\), \(n\) prepared contributions and \(\ell=n^3\) untouched spares. The last \(n\) births each give either the guarded issue \(G\) or an ordinary \(Q\), one per contribution. Use one tape per message, with the number of ordinary marks nearest to \(jn/(m-1)\) for \(0\le j<m\) when \(m\ge2\). One message is trivial. All the tapes have the same probability. This specifies what we compare. It is not the prior obtained by including every order producing each total. Histories differing only by a permutation of the contributions have the same prediction. Interchanging an ordinary marked issue with an equivalent older full group also preserves the entire law.

The first service of the prepared part crosses two different spares with probability
\[
 g_n=\frac{36\ell(\ell-1)}{s(s-1)},\qquad
 s=n(24K+14)+6\ell.
\]
Count all other choices as failures. Thus \(g_n\to1\). A successful cross leaves \(n\) separate parts of the required kind without touching any mark. Outside work can precede this first service. No later payment in one such part or its descendants ever takes a name from a different one. The unmarked parts themselves are identical across messages.

## A calculation on one prepared part

Use independent auxiliary rate-one clocks on first names with fresh uniform partner choices. The next ranked payment has just the required distribution. Total size increases by four at rate equal to the current size. Its successive holding times have divergent sum almost surely, since their variances are summable and their means have divergent sum. Separate parts and all their future internal histories are independent in this representation. We return to whole-history rank below.

Start one part with only one marked issue of six, of kind \(A=G,Q\) or a separate mixed even six \(E\). Write \(f_{A,d}(t)\) for the expected number of living generation-\(d\) names at time \(t\). Each unspent name has total payment rate two, so \(f_{A,0}(t)=6e^{-2t}\). Write \(\theta_A\) for the probability under suppression of one tagged original name's incident payments that it becomes an isolated pair with another original. All six originals are interchangeable. The [pair estimates](hazard.md) give \(\theta_Q>\theta_G\) and \(\theta_E\ge1/26\). They allow every intervening draw.

Here is why only the isolated pairs enter the leading term. The law conditional on a specified original still being present at \(t\) is exactly the suppressed process through \(t\). The removed departure rate is the constant two, so each path through \(t\) gets the same survival factor \(e^{-2t}\). A second specified original still alive under suppression has spending rate at least \(4/3\) until it is isolated with the first. If in their common part of size at least four, its rate is \(2-2/(s-1)\). In another part it is two. An isolated pair stays isolated and is frozen under suppression. The probability of the suppressed pairing event still to occur after \(t\) is at most \(5e^{-4t/3}\), by counting possible surviving mates.

Hence the mean instantaneous rate of actual payments on isolated pairs of originals is
\[
 h_A(t)=6\theta_A e^{-2t}+O(e^{-10t/3}).
\]
Each payment has rate two per pair and uses two names, cancelling the double count. The mean rate of all other payments on two originals is \(O(e^{-10t/3})\), by summing the same bound for being live but unpaired over ordered original names. These estimates require no independence of the six lifetimes.

Every isolated original pair issues a separate \(E\) with six marks. Its family then evolves freely. All these families are disjoint. For \(d\ge1\) their contribution to \(f_{A,d}(t)\) is exactly
\[
                   \int_0^t h_A(u)f_{E,d-1}(t-u)\,du.
\]
This follows by conditioning on each actual starting event. Later services in the original group need not be independent of the event that started a family.

There can also be marks from the other original doubles. None can meet marks in the separated families. Their first issue rate in names is \(O(e^{-10t/3})\); a new name survives from \(u\) to \(t\) with probability \(e^{-2(t-u)}\). Thus their expected number alive at generation one is \(O(e^{-2t})\). If \(r_j(u)\) is the expected number alive among these remaining marks at generation \(j\), their next generation has birth rate in names at most \(6r_j(u)\). Every qualifying payment uses two such names and each pays at rate two. This includes meetings between marks from different issues, once each. Integrating the survival probability gives \(r_d(t)=O_d((1+t)^{d-1}e^{-2t})\).

By induction for every fixed \(d\ge1\),
\[
 f_{A,d}(t)=\frac{6^{d+1}}{d!}\theta_A\theta_E^{\,d-1}
                 t^d e^{-2t}+O_d((1+t)^{d-1}e^{-2t}).
\]
For \(d=1\) the integral of the leading rates is \(36\theta_A t e^{-2t}\). Each later integral adds the factor \(6\theta_E/d\) to the previous leading coefficient. Integrating the error in \(h_A\) costs only the preceding power of \(1+t\), since the extra factor \(e^{-4u/3}\) is integrable. This derivation bounds aggregate information in a count even though there may be several quite different ways to issue the marks.

## One observation with no time information

Write natural logarithms in the time formula and put
\[
 2t_n=\log n+(d-1/2)\log\log n .
\]
First measure at elapsed time \(t_n\) after the successful release. Given its occurrence the released parts have independent evolutions. If an \(x\) fraction of marks were ordinary, the mean counted over all parts is
\[
 \frac{6^{d+1}\theta_E^{d-1}}{2^d d!}
        [x\theta_Q+(1-x)\theta_G]\sqrt{\log n}
           +o_d(\sqrt{\log n}).
\]
The combined mean at smaller generations is \(O_d(1/\sqrt{\log n})\). One part can ever issue at most \(6\cdot3^d\) names of generation \(d\), since each two spent marks produce six at most once. Consequently the variance of the total at a given generation is at most this bound times the mean of that total. The standard deviation of the scored count is \(O_d((\log n)^{1/4})\), while the gap between adjacent message means is of order \(\sqrt{\log n}\) at fixed \(m\). Nearest-mean decoding therefore has error tending to zero by the variance inequality. The exact means are affine in the number of ordinary choices. Their difference per contribution is given by the same expansion with the difference \(\theta_Q-\theta_G\), so even \(m=o((\log n)^{1/4})\) evenly spaced choices suffice at fixed \(d\).

Use instead the first whole history size at least \(N_0 e^{4t_n}\), where \(N_0\ge6\ell\) is the total immediately after preparation. The auxiliary time to this deterministic rank has mean \(t_n+O(1/N_0)\) and variance \(O(1/N_0)\) by summing the holding times. The first service of the prepared part has mean time \(1/s\). Take a window of half-width \(1/\log n\) about \(t_n\) measured from that service. The rank falls in it with probability tending to one, by the two moment bounds. These are unconditional error estimates, including all competing draws. During this window after a successful release, the expected number of uses of marks through generation \(d\) is \(O_d(1/\sqrt{\log n})\) by integrating twice the sum of the displayed means. This covers all births of such marks too. No independence of the rank and observation is needed. With probability tending to one there is no change in the count anywhere in the window and every earlier mark is gone. If the score has to wait, all earlier generations do finish almost surely by the finite issue bounds and the constant individual spending rate. Even charging every such delay as an error changes the estimate by \(o(1)\).

The error bound includes \(1-g_n\). For a uniform prior on the selected tapes and error probability \(p\), information in the count is at least \(\log_2 m-H_2(p)-p\log_2(m-1)\) bits. Indeed one can describe the message given the count by first giving the error flag, then on error which of the other messages it was. This proves unbounded information across finite preparations at every fixed positive depth.

## What this does and does not preserve

A mark is a record kept by the observer. Its successor requires two physical payers, but their payment need not cause a later loss in the legal-replacement test. In particular, the isolated pair giving the main term can have been reached through [four single uses](../../CROSSED-RETURN-20261214-001/free/barrier.md), which erase the earlier legal influence on its family. The calculation is sensitive to *when* the pair pays without reading a clock as output. Dropping the marks and observing only the whole unmarked state at the fixed size gives exactly the same distribution for every message. Waiting for a mark-dependent condition is itself a different observation. No chosen later payment helps this effect. The preparation, counted generations and size of observation are supplied. There is no claim here of maintaining one message on one fixed history through infinitely many generations.
