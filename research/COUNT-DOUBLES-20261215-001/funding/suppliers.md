# What a pair can fund through every later replacement

Use the [full drawing](../plan/main.md). Write \(M\) for an even lower bound on the **prepayment** size of a part at a counted funding payment. It imposes no restriction on any other draw, on the sizes of the daughters or on the time to the next payment.

Consider two particular currently available names. If both are still present and can meet in a part of size \(c\), their unconditional chance to pay on the next draw is \(2/[N(c-1)]\), where \(N\) counts all current names. The chance to spend at least one is \(4/N-2/[N(c-1)]\). Hence, at \(c\ge M\), the former is at most \(1/(2M-3)\) times the latter. At any other cut the specified large payment has probability zero on the next draw. Sum through every rank at which both names remain. Their first expenditure can happen only once. This gives

\[
 \Pr(\text{these two ever pay together at size at least }M)
 \ \le\ (2M-3)^{-1}.
\]

This is conditional on the entire prefix where the two names were specified. It includes waits, placement in separate parts, and all earlier small payments.

## Every generation of internal doubles

From a newly issued six register **every** subsequent payment of two of its own original names at size at least \(M\). It issues a new six. Apply the same rule to each new issue at its birth, however the six that funded it has changed in the meantime. The conditional expected number of immediate new issues is at most

\[
 \mu_M=\frac{15}{2M-3}.
\]

This sum pays for all fifteen pairs. Each paid pair issues once. Generation \(j\) has expected size at most \(\mu_M^j\) by summing over actual birth ranks and conditioning there. The state of a sibling need never be restarted. For \(M\ge10\) the total number of these funded issues has finite expectation and is almost surely finite.

There is a size-uniform obstruction to ignoring small parts. From **every** physical six its first internal double occurs almost surely. Each surviving name has hazard \(2/(N_0+4i)\) at draw \(i+1\), so all six names are eventually spent. If the first four uses were singles, the surviving pair must be opposite and separate. Its only possible use is its internal double. [Four singles and their redemption](../../AFTER-RESET-20261214-001/fourth/proof.md#locate-every-possible-earlier-cause) Follow the first internal double of the newly issued six and repeat at each actual birth. With probability one this gives an endless succession of internal doubles from the fixed issue. Every such endless succession, including ones chosen in hindsight, must visit payment sizes at most eight infinitely often by the preceding bound applied simultaneously at all finite births. These payments need not remove even one meeting between surviving names. The compulsory redemption of an independent pair removes none.

One can also quantify the frequency statement. Weight an internal-double child by \(z\) if its paying size is \(<M\) and by one otherwise, \(0<z<1\). There are at most three children in total, so the mean sum of child weights is at most \(\rho=\mu_M+(3-\mu_M)z\). At depth \(j\) multiply along each ancestry and sum. The mean is at most \(\rho^j\). For \(\rho<1\) and \(\alpha<\log(\rho)/\log(z)\), the probability that any such ancestry has at most \(\alpha j\) small services is at most \((\rho z^{-\alpha})^j\). Summability gives that lower frequency on all infinite ancestries simultaneously. For example \(M=42,z=1/16\) give \(\rho=13/36\). This concerns ancestry through two names of the same issue, irrespective of causal links.

## Returning to the complete type at birth 35

A payment of this type is the cross between the two sixes in the specified whole even fourteen, under a single matching of the relation and pair. It leaves an independent opposite pair and a sixteen containing two fives and its fresh six. Allow every payment at size at least \(M\) using any two of those sixteen original names. Register the new issue on each such payment, then all its recursively funded internal-double issues as above. Each initial pair can pay once. The first generation therefore has conditional mean at most \(120/(2M-3)\). If both initial payers must be in a single one of those three groups, there are only \(10+10+15=35\) initial pairs. For \(M\ge10\) the total expected registrations, **including** all first-generation registrations, are at most

\[
 \frac{L}{2M-18},\qquad L=120\ \text{or}\ 35 .
\]

These registrations allow work after exterior crossings and in already separated parts, with a fresh accounting from every new issue. The two names in the opposite pair can only pay in size two. A later funding payment of names from two different *new* issues is outside this rule.

There is a further entry price before any initial pair can pay at size \(M>16\). Follow the part containing both, dropping them if they separate or either pays. At its \(i+1\)st local service its size is at most \(16+4i\); no other family can increase this part. Conditional on service in a part of size \(c\), its chance to spend neither is \(\binom{c-2}{2}/\binom c2\), increasing in \(c\). At size two this chance is zero. Before reaching \(M\) the pair must survive at least \(\lceil(M-16)/4\rceil\) such services. At their completion apply the uniform pair bound to everything thereafter. Thus all initial and recursive registrations together cost at most

\[
  \frac{L\,d_M}{2M-18},\qquad
  d_M=\prod_{\substack{16\le c<M\\c\equiv0\pmod4}}
             \frac{\binom{c-2}{2}}{\binom c2}.
\]

The empty product is one. At \(M=42\) the successive upper sizes are \(16,20,\ldots,40\) and \(d_{42}<0.310\). This only charges the initial climb once for each pair selected at the sixteen. No recursively issued six needs to start at sixteen. Outside competition, intervening draws in siblings and genuinely earlier causal preparations can all be present.

At each registration one can count all private returns specified in the [separation-roster proof](../../NEXT-THREE-20261215-001/costs/private.md). The conditional return price for the marked fourteen with all names already at their own private separation was \(180/1183\). Thus the mean number of these renewed payments per starting 35 is at most \(180L/[1183(2M-18)]\), strictly below one for \(M\ge20\) with all first pairs or \(M\ge12\) with first pairs in one group. Overlapping accounts can only overpay a shared physical return. Repeat at actual returns, without sorting them on their future. This excludes an infinite succession of these returns from one fixed loss, even without the gap limit or any test of genuine dependence. [Pricing returns that also use later names](replacements.md)

The pair inequality is sharp for the instantaneous comparison at \(c=M\). The calculation gives \(15/13\) at \(M=8\); it does not decide whether the restricted genealogy with every paying size at least eight can survive. Nor does it price joins between different later issues, preparations already present at a newly reached loss, or all legal earlier replacements. The [prepared guards](../../NEXT-THREE-20261215-001/audit/guards.md) give genuine separate later losses from one such stock without tracing their funding to the two original payers. A bound on new funding cannot be applied retroactively to that stock. Without any retained-name or causal test, even the pair's redeemed family [recreates the marked fourteen infinitely often](no_roster.md).

If names from different later issues may fund a payment together, there is a [positive-probability counterexample at every finite size cutoff](pooled.md) to a finite total bill for such physical funding. The intervening fixed preparations use the factor that was just funded. Genuine causal losses remain subject to the separate comparison.
