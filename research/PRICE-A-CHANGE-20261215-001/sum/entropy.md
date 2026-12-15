# How much uncertainty remains in one realized global sum

[Moment bounds and the supply of unequal parts](moments.md) · [Global allocation formula](../../CHANGE-THE-LOSS-20261215-001/signal/supply.md#units-and-exterior-competitors) · [Fresh fair switches](washout.md)

Let $\mathcal F_n$ be the full ranked past of the unrestricted draw, and $B_n$ the current unordered part sizes. Keep $Y$ in the common global units of the earlier forecast. Differential entropies in the proof use natural logarithms. With $\alpha$ the proved growth exponent, the bound is

\[
 h(Y\mid\mathcal F_n)\ \ge\ -(\alpha/2)\log(n+2)-C.
\tag{1}
\]

In particular $I(\mathcal F_n;Y)$ and $I(\mathcal F_n;Y\mid B_n)$ each have upper bound $(\alpha/2)\log_2(n+2)+O(1)$ bits. A separate upper bound on $h(Y\mid B_n)$ at the same scale immediately improves the conditional information bound by subtraction. Formula (1) concerns one realized $Y$ at arbitrary precision.

## Choose the earliest useful scale using present data

At rank $n$ test the size and stock conditions of the [bank supply lemma](moments.md#two-naturally-supplied-banks-at-a-later-cut) for each earlier dyadic rank $m$ between a fixed minimum and $n^{1/4}$. Compare large and small banks whose size ratio lies between two fixed constants, chosen with a sufficiently large lower ratio. Each has an observed ordinary tracked weight at least $\kappa$ times its size. If any scale qualifies, select the first one and two qualifying current parts. Write $S=s_L+s_S$ for their total size. The selection uses only the past and the current state.

Uniformly in the tested dyadic ranks the failure probability at one such rank $m$ is at most $C m^{q-2}+\exp(-cm)+Cm\exp(-cn/m)$, where $q=2\alpha$. For the first good scale $M_n$, the event $M_n>m$ on success is contained in failure at scale $m$. Therefore

\[
 \Pr\{\text{no qualifying scale}\}=O(n^{(q-2)/4}),\qquad
 \mathbb E[\log M_n;\text{a scale qualifies}]=O(1).
\tag{2}
\]

Indeed summing those failure bounds over dyadic ranks gives a convergent geometric first term and uniformly bounded other terms. On success

\[
 \log S\ge\alpha\log(n+2)-\alpha\log M_n-C,\qquad
 S\ge c n^{3\alpha/4}.
\tag{3}
\]

Also reserve two distinct current ready sixes, with a past-measurable choice. They are outside the two large parts. A lack of two reserves at rank $n$ costs $O(n^{q-2})$. Track no preferred birth in any of these tests.

## A reliable nonzero slope

Conditional on the complete cut, let $a,b$ be the two local squared-size amplitudes from the large and small parts, $T$ their combined global share, and $X$ the large part's fraction of that share. Conditional on all the local future histories and all allocation data except this fraction, $X$ has the beta density with shapes $s_L/4,s_S/4$. It is independent of $T$, the other shares and all the local future histories. The global sum is

\[
              Y=C_0+T^q\phi(X),\qquad
              \phi(x)=a x^q+b(1-x)^q .
\tag{4}
\]

By (2) in the moment record, the two amplitudes lie in the respective intervals $[c s_i^{2-q},C s_i^{2-q}]$ except with conditional probability $O(1/S)$. The combined share satisfies $T\ge S/(2N)$ with the same failure bound by its beta mean and variance, where $N=4(n+2)$. For these inequalities choose the past size ratio $s_L/s_S\ge 8C/c$. Fix $p=s_L/S$ and the interval $I$ of radius $(1-p)/4$ about $p$. On $I$ the first term of $\phi'(x)/q$ is at least $c(3/4)^{q-1}s_L/S^{q-1}$. The term subtracted is at most $C(5/4)^{q-1}s_S/S^{q-1}$. Thus throughout $I$, $|\phi'(x)|\ge c_1 S^{2-q}$. Because the ratio also has a fixed upper bound, $p$ stays in a fixed interior range and $\Pr(X\notin I)=O(1/S)$.

The beta density is unimodal with peak $M=O(\sqrt S)$. For a direct normalization proof its mode is bounded away from the endpoints. On a neighborhood of radius $c/\sqrt S$ about the mode, the second derivative of its log density is bounded in magnitude by $C S$. The density on that neighborhood is therefore at least a fixed multiple of its maximum. It follows that $h(X)\ge-\log M\ge-\tfrac12\log S-C$. The convexity bound

\[
        \phi''(x)\ge q(q-1)(a+b)\ge c_2 S^{2-q}
\]

gives $|\phi'(x)|\ge c_2 S^{2-q}|x-r|$ for the unique zero $r$ of $\phi'$. For the exceptional set $E=\{X\notin I\}$ of mass $\epsilon$,

\[
 \mathbb E[\mathbf1_E\log^-|X-r|]
 \le \int_0^\infty\min(\epsilon,2M e^{-t})\,dt
 \le \epsilon[1+\log(2M/\epsilon)] .
\]

This is uniformly bounded, so $\mathbb E\log|\phi'(X)|\ge(2-q)\log S-C$ on the good amplitude and allocation data. Changing variables on the two monotone branches of $\phi$ loses at most $\log 2$ of entropy. It gives

\[
 h(Y\mid\text{fixed data in (4)})\ge h(X)+q\log T+\mathbb E\log|\phi'(X)|-\log 2
 \ge -q\log(n+2)+\tfrac32\log S-C .
\tag{5}
\]

The branch accounting is valid even when the two images overlap. The event used to select this good future data leaves $X$ independent of it.

## Price the two sorts of failure

For any two ready sixes selected at an observed cut of rank $m$, reveal all the future locals and all shares except their internal ratio. That ratio has beta shapes $3/2,3/2$ and is independent of the revealed variables. Their total share $U$ has beta shapes $3,m-1$. If their local amplitudes are $a_0,b_0$, the same convex change of variables gives

\[
             h(Y\mid\text{revealed data})\ge q\log U+\log(a_0+b_0)-C .
\tag{6}
\]

Here the fixed beta density is bounded and $\mathbb E\log|X-r|\ge-C$ uniformly in $r$. The ready-six amplitudes have integrable negative logarithms by the [local tail estimate](moments.md#a-logarithmic-moment-from-a-ready-six). Also $\mathbb E\log U=-\log(m+2)+O(1)$. For the last claim the beta log moment is the difference of the harmonic sums at $m+1$ and $2$. The positive part of $-\log((m+2)U)$ has uniformly bounded expectation as well. The density of the scaled variable on $0<u<1$ is bounded by $C u^2$ directly from its beta normalization.

When the present supplies both pairs, first reveal all the local futures, the totals of the two pairs and the other shares. The two pair ratios are independent of these data and of one another by the gamma construction. Use the disclosed amplitudes and total share to decide which ratio to conceal. On good data reveal the reserve ratio and apply (5). On failure reveal the large ratio and apply (6). The failure may correlate with the reserve total, but the uniform expectation bound on $[-\log((n+2)U)]_+$ costs only $O(1)$ after weighting by the failure indicator. Thus the mean entropy on these data, weighted by their event, is bounded below by $-q\log(n+2)$ times that probability minus $O(1)$.

If the present itself fails to supply the large parts or reserves, use the first later dyadic multiple of $n+2$ with two ready sixes. This is an observed stopping cut $\tau$. The one-cut failure estimate gives $\Pr(\tau>2^j(n+2))\le C(2^j(n+2))^{q-2}$ up to an inessential fixed rank shift. In particular $\mathbb E[\log(\tau+2)-\log(n+2)]=O(1)$. The allocation theorem applies afresh conditional on the full stopped prefix. Revealing its nuisance data as in (6) costs $-q\log(n+2)$ times the probability of this past failure, plus $O(1)$. This argument works even when no ready sixes are available at the original cut and does not use a bound on discrete prefix entropy on that event.

## Integrate the conditional bounds

The total failure probability is polynomially small by (2), the ready-six supply and the $O(1/S)$ estimates. Equations (2) and (3) give $\mathbb E[\log S;\text{good past and future}]\ge\alpha\log(n+2)-C$. Combining (5) and (6) thus gives a lower bound $-q\log(n+2)+(3\alpha/2)\log(n+2)-C$ on the finer conditional entropy. This equals the right side of (1).

For a measure-theoretic check, use the reference density $e^{-y}\mathbf1_{\{y>0\}}$. The conditional laws just constructed have densities because the hidden beta variable enters a strictly convex map of positive scale. Their expected relative entropy to this reference is $\mathbb E Y$ minus their expected differential entropy, and is finite by the moment and logarithm bounds. Convexity of relative entropy then gives the same upper bound on the expected relative entropy after discarding the nuisance data. This justifies both the differential-entropy lower bound (1) and the mutual-information upper bound, without assuming a conditional density ahead of the construction. Conditioning on $B_n$ cannot increase the history information beyond the unconditional history bound because $B_n$ is a function of $\mathcal F_n$.

Using only the ready-six stopping cut in (6) gives the weaker history-information upper bound $q\log_2(n+2)+O(1)$ without selecting any large part. The improvement in (1) comes from selecting unequal naturally grown parts before observing their future allocations.
