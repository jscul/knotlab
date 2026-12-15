# Moment bounds and a free supply of unequal large parts

[Whole-population weight drift](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together) · [Ordinary collection drift](../../AFTER-THE-DOUBLE-20261215-001/stock/bound.md#proof-with-exits) · [Ready-six supply](../../WHICH-SEPARATION-20261214-001/free/supply.md)

Use the uniform eligible first name followed by uniform legal partner. Write $q=2\alpha\in(1,2)$, $\lambda=4\alpha$, and $Y_s$ for the limiting sum of squared sizes of a whole family initially of size $s$, in its own units $(j+s/4)^\alpha$. An arbitrary compatible history can stand at this initial cut. All estimates below refer to the unrestricted future in this family, including every daughter.

## A uniform second moment and a concentrated upper size bound

Use the wider weight $V$ of the size proof. It satisfies $c/10\le V\le c/4$ in a part of size $c$. Set $F=\sum V^2$, $N_j=s+4j$, and $Q_a(j)=\prod_{\ell<j}(1+a\lambda/N_\ell)$ for $a=1,2,4$. These products are comparable, with constants uniform in $s\ge2$ and $j$, to $((s+4j)/s)^{a\alpha}$, by summing the squared logarithm errors. Write $F'_*$ for the following upper bound on the one-step value $F'$:

\[
 F'_* = F - V^2 + (V+D)^2 + 1/2.
\]

Here $V$ is the chosen part's old weight and $D$ is the bounded increment in its children before adding any newly released opposite pairs. This is the actual total weight of the other children, so its square bounds their squared sum. The at most two released pairs cost at most $1/2$. Consequently $F'\le F'_*$ and both are nonnegative. The proved conditional estimate $\mathbb E[D\mid\text{chosen part}]\le(\lambda V+C)/c$ gives

\[
 \mathbb E_j(F'_* - F)\le 2\lambda F/N_j+C,\qquad
 |F'_*-F|\le C(\sqrt F+1).
\]

Squaring the nonnegative upper bound now gives $\mathbb E_j(F'^2)\le (1+4\lambda/N_j)F^2+C(F+1)$. The earlier first-moment drift yields $\mathbb E F_j\le Cs^2 Q_2(j)$ since $F_0\le s^2/16$ and $\sum_jQ_2(j)^{-1}=O(s)$ for $q>1$. Dividing the squared drift by $Q_4(j+1)$ and summing uses

\[
  \sum_j \frac{\mathbb E F_j+1}{Q_4(j+1)}=O(s^3).
\]

Fatou and the comparison of $F_j$ to the squared size sum prove the bound

\[
                 \mathbb E Y_s^2\le C s^{\,4-2q}.
\tag{1}
\]

The same dominating increment gives more than a moment upper bound. Write $M_j$ for the martingale whose increments are the centered $F'_*$ increment divided by $Q_2(j+1)$. Then at every rank

\[
 F_j/Q_2(j)\le F_0+Cs+M_j,\qquad
 \sum_j \mathbb E(\Delta M_j)^2
 \le C\sum_j(\mathbb E F_j+1)/Q_2(j+1)^2=O(s^3).
\]

The square maximal bound, first at finite horizon and then by passage to all ranks, gives $\sup_j F_j/Q_2(j)\le C_1s^2$ with failure probability $O(1/s)$. In particular $Y_s\le C_2s^{2-q}$ on that event. Using the upper one-step quantity before centering is necessary here because the true $F$ can have large decreases on division.

## A local lower bound from a currently large ordinary collection

Suppose the current part has an ordinary tracked collection of weight $H\ge\kappa s$ for fixed $\kappa>0$. Track its weight $A_j$ until its exit at stock below 32. Until exit the increment has bounded magnitude and conditional lower drift $(\lambda A_j-C)/N_j$. Use $Q_1$ and stop the normalized process at the exit. Its predictable cumulative loss is at most $C\sum_j 1/(N_jQ_1(j+1))=C/\lambda$. The centered normalized martingale has total expected square increments $O(\sum_jQ_1(j+1)^{-2})=O(s)$. The square maximal bound gives $A_j/Q_1(j)\ge H/2$ at all ranks with failure $O(s/H^2)=O_\kappa(1/s)$. For large $s$ this event prevents exit since the recorded weight is at most 31 on exit. The tracked names supply a part size at least a fixed multiple of $A_j$. Thus $Y_s\ge c_\kappa s^{2-q}$ on that event.

This lower bound allows arbitrary untracked names in the original part. It uses the narrower weight and its bounded increments directly. Together with the upper bound above, it gives

\[
 \Pr\{c_\kappa s^{2-q}\le Y_s\le C_2s^{2-q}\mid\text{present}\}
                    \ge 1-O_\kappa(1/s).
\tag{2}
\]

Only the lower bound requires the ordinary collection. For a fixed sufficiently large clean initial bank made by a named finite history, the two martingale bounds can be applied at every local rank from its launch. They give a positive probability of a continuing part having size between fixed positive multiples of $(1+j)^\alpha$ for every $j$, with tracked weight at least a fixed fraction of its size. The finite initial bank can be obtained by repeating the ordinary six-to-six preparation, then stopping with sufficiently many intact ordinary groups. [Preparation from one ready six](../../WHICH-SEPARATION-20261214-001/checks/supply.md)

## Two naturally supplied banks at a later cut

Let $m\to\infty$ and $m=o(n)$. The ready-six supply theorem, applied to this fixed bank preparation, gives at least $cm$ disjoint live copies at rank $m$ except with probability $O(m^{q-2})$. Choose their main parts prospectively by a birth-order rule. Their initial sizes are a common fixed $s_0$. Future internal histories of those parts are independent. Their allocation from $m$ to $n$ is a multinomial sample conditional on Dirichlet shares, independent of those internal histories. Use independent gamma numerators of shape $s_0/4$ for the chosen parts. The total gamma denominator lies between fixed multiples of $m$ with exponential error.

Fix two positive compact intervals for those numerators with a sufficiently large constant ratio between the second interval's lower endpoint and the first one's upper endpoint. Each interval has positive probability. Independently, each bank has a positive chance of the all-rank tracked growth event of the preceding paragraph. Except with probability $\exp(-c'm)$, both intervals contain banks with that event. Conditional on the allocation shares, binomial concentration for each family's marginal service count and a union bound show that each such bank receives a number of services between constant multiples of $(n-m)/m$ in its respective interval. For every $m\le n/2$ the error here is at most $Cm\exp(-c''n/m)$. The intervals can be separated by any fixed factor before the draw, so the two resulting actual part sizes $s_L,s_S$ can have any required fixed lower ratio. Both remain between fixed positive multiples of $(n/m)^\alpha$, also bounding that ratio from above. Both still have the tracked weight required in (2).

The observer can select these parts at rank $n$ by testing the resulting size and tracked-weight bounds on observed bank histories. The all-rank event bounds the existence probability for this observed test. The overall failure bound is $Cm^{q-2}+\exp(-cm)+Cm\exp(-cn/m)$. The entire bank history retains the true allocation among all other parts. In the fixed-scale and geometric-scale switch experiments the completed cells have at most a polylogarithmic number of names at rank $n$, so neither large part belongs to any switched cell.

## A logarithmic moment from a ready six

For the local law from one independent mixed even six, write $A=Y_6$. The ready-six proof applies to this local ranked process with the same polynomial one-cut error. Its argument uses the uniform newly issued-six test and the squared sum drift, which holds from this fixed finite entrance as well. At local rank $m$ take $cm$ newly available ready sixes on the supply event. Every such part has a fixed positive chance of an internal limiting square sum at least $a_0>0$, by the finite bank launch and its positive stock event. For the chosen parts these future internal tests are independent and independent of the allocation from this cut. With exponential error a positive fraction of them pass. Conditional on those indices, their total Dirichlet share exceeds a fixed positive constant except with probability $O(1/m)$, by its mean and variance. If $k$ of them pass and their total share is $T$, then by convexity $A\ge a_0k^{1-q}T^q$. Here $k=O(m)$ and $T$ is bounded away from zero on the good event. Thus $\Pr\{A<c' m^{1-q}\}=O(m^{q-2})$. Taking an exponentially growing sequence of $m$ gives $\mathbb E\log^- A<\infty$. The positive log moment follows from (1).
