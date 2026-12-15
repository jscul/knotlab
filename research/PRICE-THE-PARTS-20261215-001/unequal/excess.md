# How much the long waits must pay in total

For an actual causal link let \(T\) be the sum of \(1/(c-1)\) over every service in the preceding loss's whole family through the target, with \(c\) the size of the part acting at that service. Allow any number of services. Fix one finite starting loss of size \(s\). For a path \(\pi\) give **each link** a free allowance \(u\ge0\), and put
\[
 H_u(\pi)=\sum_{i\in\pi}(T_i-u)_+.
\]
Let \(H(v)\) be the least such cost on a path reaching the physical payment \(v\). All older choices and rival tests may be reconsidered in hindsight. Each admissible prefix is finite, so the minimum exists for a reached payment. One may relax any requirement to match the incoming and outgoing watches at an intermediate loss in this upper bound.

Write \(u_*\) for the unique positive solution of \(10u=(1+5u)e^{-6u}\), approximately \(0.0854703\). For every \(u<u_*\) there is \(\lambda>0\) with
\[
 E\sum_{v\ {\rm reached}} e^{-\lambda H(v)}<\infty .
\]
The expectation is taken at the fixed starting state under uniform eligible first name and then uniform legal partner. In particular, **uniformly over the length-\(n\) paths** from that start, \(\lambda H_u(\pi)-\log n\longrightarrow+\infty\) almost surely, interpreting an empty set of paths as imposing no constraint. At \(u=1/16\) one can take \(\lambda=64\). This bounds the accumulated *excess* over the allowance on the individual links. The [earlier per-link condition](../../COUNT-DOUBLES-20261215-001/audit/exposure.md) only gave a lower bound on their limiting supremum.

## Integrate budgets over every competing route

Stop at a finite global horizon first. For each \(x\ge0\) explore all paths of total cost at most \(x\), retaining whole parts as in the [physical rank count](../../COUNT-DOUBLES-20261215-001/payments/count.md). After a source at minimum cost \(d\), its next family services incur additional charge \((T-u)_+\) cumulatively. Before revealing a pair, reveal its actual acting part, advance \(T\) and suspend this source if the budget would be exceeded. Retain a service if *any* previous reached source can still use it. Whole families still run and spend their actual costs and affect rival comparisons even when their payments are absent from the rank count. A part inactive for every source cannot reopen, since costs are nondecreasing within a link and separately acting parts cannot rejoin. For a shared payment a cheaper earlier path may be used without paying for any prior loss twice at this threshold.

At threshold \(x\) call a reached loss \(A\) when an affordable incoming change restores a meeting using a newly released clean opposite pair. Call the remaining losses \(B\). Count only post-opening losses and count \(D\) as in the physical rank proof, the retained first doubles on new suppliers before a fourth single. That proof gives \(B_x\le s/2-1+D_x\). Weight each count by \(\lambda e^{-\lambda x}\,dx\) and integrate, denoting the three results by \(A',B',D'\). The rank deposit remains \(s/2-1\), and \(A'+B'=\sum_{v\ne h}e^{-\lambda H(v)}\). A loss may be \(B\) at some thresholds and \(A\) at others; this integration allows it.

At a source let \(T_j\) be the reciprocal sum through its \(j\)-th family service. The potential receipt for one physical candidate's fourth single has conditional distribution bounded by \(\Pr(T_{\rm hit}\le t)\le1-e^{-6t}\) at each \(t\), by the [one-candidate hazard proof](../../COUNT-DOUBLES-20261215-001/audit/exposure.md). A failed candidate has cost infinity in this receipt. Integration in the remaining budget gives
\[
 E e^{-\lambda(T_{\rm hit}-u)_+}\le 1-\frac{\lambda}{\lambda+6}e^{-6u}=:a.
\]
The first-double probability at the next draw in the selected part is bounded by \(5(T_j-T_{j-1})\). Multiplying by \(e^{-\lambda(T_j-u)_+}\) is legitimate before its pair is seen. This decreasing price times each step is bounded by its integral across that step. The full expected first-double bill per source, before its incoming discount, is consequently at most \(b=5(u+1/\lambda)\). This holds even if the services continue forever. Paying for all such doubles at all eligible sources can only overpay the union count.

The incoming discount of a reached source at cost \(d\) is \(e^{-\lambda d}\); \(d\) is known at its physical birth. If it is ever of kind \(A\), at least one payer already finished a clean fourth and there is at most one future fourth it can cause. A general source has at most two. Thus its number of candidates times the incoming discount is bounded by its own integrated \(A\) count plus twice its integrated \(B\) count. The opening source may use two. Summing conditional estimates at their observed ranks gives
\[
 E(A'+wB')\le w(s/2-1)+(2a+wb)+(a+wb)EA'+(2a+wb)EB'.
\]
Here each integrated double is needed only once, without having to identify which exceptional later loss used it. For any \(w\ge1\) with \(a+wb<1\) and \(2a+wb<w\) the two expectations are uniformly bounded. Such a weight exists if \(a(1+b)+b<1\). As \(\lambda\to\infty\) this is strict for each \(u<u_*\). For \(u=1/16,\lambda=64\) one has \(a\le3/7\) by \(e^{-3/8}\ge1-3/8\), \(b=25/64\), and \(w=10/7\) works. At longer observation horizons each earlier classification and minimum cost through its birth is unchanged. Increasing the horizon proves the finite-mass assertion.

For a path of \(n\) links its last \(\lceil n/2\rceil\) payments all have global rank at least \(\lfloor n/2\rfloor\) after the start. Each contributes at least \(e^{-\lambda H_u(\pi)}\) to the mass there. The tail of the finite sum tends to zero, simultaneously for every choice of these paths. Countably many starting births can be included.

## What holds without causation

With **no free allowance** there is a stronger elementary bound needing no causal test. On a physical descent discount each service of its own successive parts by \(e^{-\lambda/(c-1)}\). Its children have total size \(c+4\). For \(\lambda>4\),
\[
       c \ \ge\ e^{-\lambda/(c-1)}(c+4+\lambda-4)
\]
by \(e^y\ge1+y\). Telescoping this size account over the full physical tree bounds the discounted count of all subsequent services by \((s+4)/(\lambda-4)\), deterministically; the opening payment has already issued four net names. The actual cumulative whole-family cost of any causal path through a payment includes every service on this physical descent and possibly more. This deterministic argument explains why merely integrating the original reciprocal cost would give little information about causal dependence. It cannot give each link a fresh positive free allowance. A uniform positive reward for *each paid loss* meets a separate [prepared-stock obstruction](bank.md).
