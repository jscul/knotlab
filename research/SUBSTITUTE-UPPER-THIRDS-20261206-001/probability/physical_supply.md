# How many all-grown old births the ordinary upper makes

Start at any finite faithful stage on \(V>4\) names whose written knots are connected by successive shared paying pairs. Call the names at that stage the forbidden set for this count. Let \(T_n\) be the first raw time with \(n\) present names, and let \(A_n\) count **accepted old births whose three names all arrived after the start**, through \(T_n\). The start may itself be a finite stopping time. Every raw draw selects a uniform distinct held pair. With \(q=9/10\) it offers a uniform existing name and with \(f=1/10\) it offers a fresh name. Refusals use a draw. The ternary test requires the six mixed words on every written triple and all eight words on every other triple. These conclusions concern the uncapped stream. [Draw and physical test](../../../research/RANDOM-UPPER-JOIN-20261206-001/instrument.md)

**Theorem.** There are positive finite constants \(c_V,C_V\) such that almost surely, for all sufficiently large \(n\),

\[
A_n\ \ge\ c_V\,\frac{n}{(\log n)^{C_V}},\qquad
\limsup_{n\longrightarrow\infty}\frac{A_n}{n}>0 .
\]

In particular the stream writes infinitely many pairwise name-disjoint, all-grown old knots. After any finite past, physically admitted old closings continue on arbitrarily late names. The proof examines whole-stage acceptance. A paid join also needs original and parent returns, the signed reading and its controls.

## Counting old draws which mention the start

Write \(P\) for the number of held pairs, \(G\) for the number admitting a fresh birth, and \(t\) for elapsed raw offers. At width \(n\),

\[
n-1\le G\le P\le {n\choose2},\qquad P_t\le P_0+2t .
\]

The first inequality follows because every held pair that fails the fresh test has a two-step replacement by fresh-admitting pairs. Thus the fresh-admitting pairs connect the names. The connected four-name stage carrying every triple is excluded by \(V>4\). An accepted fresh write has probability \(fG/P\ge 2f/n\), so every \(T_n\) is finite almost surely. [Fresh-payer and progress proofs](../../RANDOM-UPPER-JOIN-20261206-001/repetition/proof.md#enough-pairs-always-admit-a-fresh-name)

The raw probability of an old offer mentioning any of the first \(V\) names is at most \(q(Vn/P+V/n)\). There are at most \(Vn\) pairs with such an endpoint. The ratio to fresh acceptance is at most

\[
\frac qf\left(\frac{Vn}{G}+\frac{VP}{nG}\right)
\le 9V\left(\frac n{n-1}+\frac12\right)\le 18V=:D .
\]

Let \(J_n\) count these old offers before the next fresh acceptance at width \(n\). Stop at the next old offer meeting the first \(V\) names or at the fresh acceptance. Summing the two one-step hazards to that stopping time bounds the conditional probability of the old event by \(\rho=D/(1+D)\). The bound holds after every intervening history at that width, so \(\Pr(J_n\ge j\mid\mathcal F_{T_n})\le\rho^j\). With \(\eta=\log(1+1/(2D))\) its conditional exponential moment is at most \((1-\rho)/(1-\rho e^\eta)=2\). Iteration and Markov's inequality give

\[
\Pr\left\{\sum_{n=V}^{N-1} J_n> M N\right\}\le (2e^{-2})^N,\qquad M=2/\eta .
\]

Consequently the bound \(MN\) holds for every sufficiently large \(N\) almost surely. Every accepted birth adds at most two held pairs. The accepted writes before \(T_N\) consist of \(N-V\) fresh births, \(A_N\) all-grown old births and at most \(\sum J_n\) other old births. Set \(K=5+2M\). For all sufficiently large \(N\) on this event,

\[
P(T_N)>KN\quad\Longrightarrow\quad A_N>N .
\]

The deterministic finite \(P_0\) is absorbed by \(N\). This implication uses only the observed past at \(T_N\).

## A newborn pays for an old closing with many legal thirds

Take an integer \(N\) and a history at \(T_N\) with \(P(T_N)\le KN\). Use only the first \(4L\) future raw offers, where \(L=\lfloor N/8\rfloor\). The width stays below \(2N\) and \(P\le (K+1)N\) throughout. In any one of the first \(L\) raw positions which actually introduces a fresh \(p\) on \((a,b)\), designate \(b\) deterministically from that pair. Observe the following three successive events. Each has up to \(L\) raw offers and ends as soon as the desired offer occurs. Until then permit any offers avoiding the listed protected names. A draw touches a name if it is a payer endpoint or the offered old third.

| Step | Protected names | Desired actual offer |
| --- | --- | --- |
| 1 | \(p\) | Introduce fresh \(x\) on \((p,b)\). |
| 2 | \(p,x\) | Introduce fresh \(h\) on \((p,x)\). |
| 3 | \(p,x,h\) | On \((x,h)\), offer any grown existing \(y\ne p,x,h\) which shares no held pair with \(p\). |

In step 1 the sole holder of \(p\) includes \(b\). In step 2 the sole holder of \(x\) includes \(p\). The exact fresh test therefore passes despite every permitted intervening write. In step 3 every row containing \(x\) contains \(p\), while \(h\) has the sole holder \(N(p,x,h)\). The two-birth companion lemma accepts \(N(x,h,y)\) for **every** \(y\) in the indicated menu. To apply it after intervening writes, remove \(h\) and its sole row. Every solution of the residual stage extends by \(h=1-x\), so the residual stage is faithful. Reinserting \(h\) and then making the proposed offer is exactly the lemma. [Whole-stage two-birth proof](../../../proofs/DEEPER-GROWN-JOINS-20261206-001P/DEEPER-GROWN-JOINS-20261206-001P-P001_surviving_output/proof.md#the-two-native-births) · [Implemented sufficient test](../../../experiments/ROUGH-CLOSING-WEIGHTS-20261206-001E/ROUGH-CLOSING-WEIGHTS-20261206-001E-E001_larger_joins/faithful_replay.py)

There are at most four neighbours of \(p\), namely \(a,b,x,h\). The final menu therefore contains at least \(n-V-5\) of the current \(n\) names. They are all distinct legal old thirds and each makes a new written triple, since \(h\)'s previous row omits \(y\). For \(N\ge 2(V+5)\) their fraction is at least one half. At all three phases the desired one-draw probability is at least \(f/((K+1)N)\). At most nine pairs meet the current protected set, by adding the bounds \(4,3,2\) on the respective numbers of neighbours of \(p,x,h\). The probability of any raw touch is at most \(9/(N-1)+3q/N\le B/N\) with \(B=21\).

For a direct 11-name check, grow \(5,6,7\) on \((3,4)\), then \(8\) on \((0,1)\), \(9\) on \((1,8)\) and \(10\) on \((8,9)\). All three choices \(5,6,7\) as the old third on \((9,10)\) pass exhaustive whole-stage ternary checks. The general bound comes from the two-birth lemma. [Finite control](checks.json)

For \(N\ge \max(42,2(V+5))\), each desired first touch thus has conditional chance within its window of at least

\[
L(1-B/N)^L\frac{f}{(K+1)N}
\ \ge\ d:=\frac{f\exp(-B/4)}{16(K+1)}>0 .
\]

Here \(L\ge N/16\), \(L\le N/8\) and \(\log(1-B/N)\ge-2B/N\). This is a lower bound on unaltered random offers. It requires no intervention in the upper. The conditional probability of all three successful windows at each such actual fresh start is at least \(d^3\).

## Many possible starts on one tape

At each of the first \(L\) raw positions the conditional chance of a fresh birth is at least \(f(N-1)/((K+1)N)\ge f/(2(K+1))\). Start the preceding observation separately at each such birth using its actual \(p\). Their windows can overlap and there is no independence assumption. Two successful starts cannot count the same closing draw. Its actual unordered paying pair is \((x,h)\) and \(h\) is its later-born endpoint. The birth record of \(h\) identifies its paying pair \((p,x)\) and hence the unique starting \(p\).

Let \(X\) count successful starts. All its final writes are distinct and occur in the first \(4L\) raw draws, before \(T_{2N}\). By linearity of conditional expectation,

\[
E[X\mid\mathcal F_{T_N}]\ \ge\frac{f d^3}{32(K+1)}N=2\delta N.
\]

Since \(0\le X\le N\), its conditional probability of being at least \(\delta N\) is at least \(\delta\). Thus on a sparse start the chance of at least \(\delta N\) new accepted all-grown old births before width \(2N\) is at least \(\delta\).

At dyadic width \(N=2^j\), record success when \(P(T_N)>KN\), or when the count grows by at least \(\delta N\) before \(T_{2N}\). Each such event has conditional probability at least \(\delta\) and is determined by the next dyadic width. Hence the probability of any specified run of \(\ell\) consecutive failures is at most \((1-\delta)^\ell\). Put \(\ell_j=\lceil 3\log(j+2)/[-\log(1-\delta)]\rceil\). By summability almost surely every sufficiently late block of the \(\ell_j\) intervals immediately preceding \(2^j\) contains a success. A success starting at \(2^i\) supplies at least \(\delta 2^i\) total accepted all-grown old births by \(2^{i+1}\), using the already established eventual implication at dense starts. Therefore \(A_{2^j}\ge \delta 2^{j-\ell_j}\) eventually. Monotonicity between dyadic widths gives the theorem, for example with \(C_V=3\log 2/[-\log(1-\delta)]\). Infinitely many successful dyadic intervals give the positive upper limit separately. The constants price asymptotic lower bounds and are not finite-run estimates.

Apply the result conditionally after \(T_m\) with all those \(m\) names as the counted forbidden set, for every integer \(m\). These countably many probability-one statements hold together. Given any finite list of earlier chosen knots, some \(T_m\) contains every one of their names. A subsequent counted knot avoids them all. Recursion selects an infinite name-disjoint family without changing which original causes a paid join would have to restore.
