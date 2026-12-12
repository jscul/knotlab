# Which pair costs select the period-73 words?

Give each distinct pair of names occurring together in a physical triple one positive cost for equal letters. Count each pair once. At period 73 there are 438 individual costs. Exactly 293 independent real directions keep every strict word tied. Of these, 292 assign a common contribution to the three pairs of one triple. The remaining direction adds a common amount on pairs at step 1 and subtracts the same amount on pairs at step 27. It permits strictly negative contributions from individual triples even with all 438 pair costs positive. The minimizer test below covers arbitrary individual costs, including ties with a violating word.

The [instrument](../instrument.md) specifies this reading. The [prior harmony proof](../../../proofs/ODD-FAMILY-20261112-001A/ODD-FAMILY-20261112-001A-P001_symmetric_steps/proof.md) gives the finite rosters. A fresh calculation and a separate exhaustive check are included here. All costs refer to the finite roster of alternatives.

## Pair counts on strict words

Write $p=73$, $t=27$ and take indices modulo $p$. For $d=1,t$ the law requires each triple $T_{x,s}=(x,x+s,x+2s)$, with $s=d,2d$, to contain both letters. Put $e_{x,s}=[w_x=w_{x+s}]$, $A_s=\sum_x e_{x,s}$ and $D=A_1-A_t$. An unordered pair is specified uniquely by its start and one of the six oriented steps $1,t,2,2t,4,4t$. Their residues are distinct up to sign. There are $4p$ distinct triples. Let $v_{x,s}$ indicate that a triple is constant, $V_s=\sum_xv_{x,s}$ and $V=\sum_sV_s$.

A mixed triple has exactly one equal pair. A constant triple has three. Thus on **every** word
$$
e_{x,s}+e_{x+s,s}+e_{x,2s}=1+2v_{x,s}.
$$
On strict words it suffices to keep the $2p$ entries from steps $1,t$. The displayed identity recovers the two doubled steps and then the two quadrupled steps.

| Classes under rotation and exchange of both letters | $A_1,A_t$ | $A_2,A_{2t}$ | $A_4,A_{4t}$ | Unit cost |
|---|---|---|---|---|
| One class, 146 words | 21, 21 | 31, 31 | 11, 11 | 126 |
| Four classes, 584 words | 27, 27 | 19, 19 | 35, 35 | 162 |

The word with $w_x=1$ just when $26x\bmod73<34$ costs 124. Uniform pair costs therefore exclude every strict word from the minimum. For weights $a,b,c>0$ common to each successive pair of columns in the table, equality on the two rows requires $a-2b+4c=0$. These, and only these, select all 730 strict words exactly. Indeed they are $(2u,u+2v,v)$ for $u=a/2>0$ and $v=c>0$, the costs supplied by giving each short-step triple contribution $u$ and each double-step triple contribution $v$.

## All individual costs that tie the roster

Let $q_{x,s}$ be the individual costs. A triple contribution $\lambda_{x,s}$ adds its value to each of the three pairs of $T_{x,s}$. Given $q$, recover all candidate contributions uniquely, starting from the longest pairs. For $d=1,t$ put
$$
\lambda_{x,2d}=q_{x,4d},\qquad
\lambda_{x,d}=q_{x,2d}-\lambda_{x,2d}-\lambda_{x-2d,2d}.
$$
The residual on a shortest pair is
$$
r_{x,d}=q_{x,d}-\lambda_{x,d}-\lambda_{x-d,d}.
$$
**All strict costs tie if and only if there is one real $\gamma$ such that $r_{x,1}=\gamma$ and $r_{x,t}=-\gamma$ for every $x$.** The strict words all have $D=0$, so these coefficients suffice. The extraction from the two longer steps proves that the $4p$ triple contributions are independent, and that this additional direction is independent of them.

For necessity it remains to find the dimension of the differences between the $2p$ shortest-pair rows. Their sums agree at the two steps, hence the rank is at most $2p-1$. Here is a certificate for the reverse inequality. Each strict row is an integer vector. Reduce its two lists of entries modulo 73 and write each as a polynomial with the entry at $x$ multiplying $X^x$. A rotation multiplies both components by the same power of $X$ in
$$
R=\mathbb F_{73}[X]/(X^{73}-1)=\mathbb F_{73}[X]/(X-1)^{73}.
$$
A polynomial whose value at 1 is nonzero is a unit here, by the finite geometric series. The full roster contains all rotations, so the span of its row differences contains all polynomial multiples of any two such differences.

Let $A,B,C$ be the first three period-73 representatives in the [certificate](certificate.json), sorted as binary words. Their components evaluated and differentiated at 1 are as follows.

| Row | Two values at 1 | Two derivatives at 1, modulo 73 |
|---|---|---|
| $A$ | 27, 27 | 72, 69 |
| $B$ | 27, 27 | 36, 29 |
| $C$ | 21, 21 | 68, 14 |

Set $u=A-C$, $v=B-A$. Then $u(1)=(6,6)$ and $v(1)=(0,0)$. The derivative at 1 of the determinant of the two rows is $6[(29-69)-(36-72)]=-24\ne0\bmod 73$. This determinant is $(X-1)$ times a unit. Since the first component of $u$ is a unit, invertible row and column operations give generators $(1,0)$ and $(0,X-1)$ up to units. Their span has dimension $73+72=145$. An integer minor nonzero modulo 73 is nonzero over the reals. The difference rank is therefore exactly 145 over the reals. On the full 438 pair entries the rank stays 145 because all longer entries are recovered affinely from the shorter entries. The 293-dimensional tie space has now been exhausted.

Adding a cost $h_x$ for letter 1 at each individual site supplies no further freedom. Comparing each strict word to its complement forces $\sum_x h_x(2w_x-1)=0$. The sign row of any strict word has sum $2|w|-p\ne0\bmod p$, since $0<|w|<p$ and $p$ is odd. Its rotations span all $p$ entries by the same unit calculation, so every $h_x$ is zero. A global additive constant has no effect.

## Which ties are strict minima?

With the coefficients above, subtracting the common strict cost leaves exactly
$$
2\sum_{x,s}\lambda_{x,s}v_{x,s}+\gamma D.
$$
A zero on a violating word is already a failure of exact recovery. Every triple can be violated alone. The following counts exhaust its assignments with the offending triple fixed to 000 and the start fixed to zero. Complementing gives the assignments with 111, and rotating covers every start.

| Step of the one failed triple | $D$ and number of words at each value |
|---|---|
| 1 | 2 on 24 words, 12 on 92, 14 on 1 |
| 27 | −14 on 1 word, −12 on 92, −2 on 24 |
| 2 | 0 on 18 words |
| 54 | 0 on 18 words |

Consequently when $\gamma=0$, exact selection is equivalent to **every individual $\lambda_{x,s}>0$**. For $\gamma>0$ the single-failure inequalities become $\lambda_{x,1}>-\gamma$, $\lambda_{x,27}>7\gamma$ and both doubled-step contributions positive. For $\gamma<0$ exchange the two short steps and use $|\gamma|$. Each bound on an individual coefficient is sharp when the others can be chosen freely. Make all others sufficiently large. Then any word violating another triple pays more than the possible $|\gamma D|$, and the chosen triple is covered by its single-failure test. The physical pair costs can all be made positive in this way.

For example, take $\gamma=1$, give $T_{0,1}$ coefficient $-1/2$ and every other triple coefficient 100. All 438 pair costs are positive, with smallest cost 100. A word failing only the chosen triple has excess cost at least $-1+2=1$. A word failing any other triple has triple excess at least 199, whereas $|D|\le72$. Thus exactly the strict words minimize these costs. The coefficient extraction makes the negative coefficient unique.

Unequal contributions can require **three simultaneous failures** to decide the minimum. Fix $\gamma=1$ and give all triples coefficient 100 except the indicated step-2 triples. Write their freely chosen positive contributions as $l_x$. A word failing any of the unmodified triples pays at least 200 before the skew, enough to cover $|D|\le72$. The single failures at the changed triples all have $D=0$. The [exact joint-failure counts](certificate.json) give the rest.

| Changed starts at step 2 | What can fail together | Exact criterion |
|---|---|---|
| 0 and 8 | Both fail with $D=-10$ in one complement class and with $D=0$ in nine. | $l_0+l_8>5$ |
| 0, 1 and 2 | Exactly two cannot fail. For separations 1 and 2 there is no such word. All three fail with $D=-2$ in 14 complement classes. | $l_0+l_1+l_2>1$ |

In the second case taking each changed coefficient to be $1/4$ passes every possible single and double test. The three simultaneous failures have excess $-1/2$. All physical pair costs remain positive. The distinct linear conditions in the table exhibit two forms of dependence on the locations of the changed costs.

A sharp solvable case is a common contribution $L$ on every triple, with an arbitrary additional $\gamma$. **Exact selection holds precisely when $L>7|\gamma|$.** A single failure witnesses equality and failure at the boundary, with either sign of $D=14$ in absolute value. For the upper bound, summing the triple identity twice at either axis of steps gives
$$
4D=A_4-A_{4t}+4(V_1-V_t)-2(V_2-V_{2t}).
$$
Thus $|D|\le 73/4+V$. For $V\ge2$ this is strictly less than $14V$. Single failures attain the sharp ratio $|D|/(2V)=7$.

**An exact finite test for arbitrary costs.** Extract the coefficients and apply the tie and single-failure tests first. For each realizable nonempty set $S$ of failed triples let $d_-(S)$ and $d_+(S)$ be the least and greatest $D$ among words failing exactly that set. The remaining necessary and sufficient inequalities are
$$
2\sum_{T\in S}\lambda_T+
  \min\{\gamma d_-(S),\gamma d_+(S)\}>0 .
$$
Only sets of size $k\ge2$ with $2\sum_{T\in S}\lambda_T\le|\gamma|\min(72,73/4+k)$ need checking. Entire sizes can be omitted by testing their $k$ smallest coefficients. The [membership procedure](membership.py) implements this reduction for arbitrary rational costs. For the residual sizes it uses one exact Boolean satisfiability query for a violating word with excess at most zero. Its input has one cost list per indicated step, in increasing order of the start. The result is a complete membership decision. An irredundant list of all inequalities from simultaneous failures remains unevaluated.

## Period 61 control

Here $t=11$. All 122 strict words are rotations or complements of one word. The count $A_1=25$ is nonzero modulo 61, so its shortest-step row generates 61 independent rotations over that field. Their differences span 60 dimensions. The complete roster has only 61 distinct pair rows, giving the matching real upper bound of 60. Thus the tied costs have dimension $366-60=306$, with **62** directions beyond the 244 independent triple contributions. The argument for site costs again forces every $h_x=0$. Uniform costs tie this entire roster at 150, but the word with $w_x=1$ precisely when $20x\bmod61<26$ costs 120. Thus uniform costs exclude every strict word here as well.

Around the costs produced by unit contribution on every triple, every sufficiently small perturbation inside the tied space keeps exactly the strict words. At that point any non-strict word exceeds the common cost by at least two. In particular the three positive class weights $(2,3,1+1/1000)$ preserve the strict minimizers. The perturbation changes a cost difference by at most $122/1000$. These weights cannot be supplied by any individual triple coefficients, since the two longer steps force the same coefficients everywhere of each scale and hence would require $a-2b+4c=0$. This gives a full-dimensional neighborhood within the tied space at 61, as it also does within the smaller tied space at 73.

## Reproduction and scope

From the repository root run the following commands. The producer outputs the stored certificate. The checker uses exhaustive binary branching with direct propagation inside mixed triples, independently of the producer's SAT solver. A partial assignment with two equal letters in a triple forces the third opposite, and every unassigned name is tried both ways. It checks the complete rosters, all single failures, the specified two- and three-triple failures, every reported witness, the rank certificate, and positive pair costs in the negative-coefficient example. The initial SAT pilot took 0.05 seconds and about 20 MiB. The full producer and independent check used less than a second each under a 256 MiB limit. They cover both periods and all four kinds of isolated failure. The optional weight-procedure check exercises both signs at the sharp boundary, nonzero site biases, and deciding examples on each side of both simultaneous-failure bounds. Changing one certified derivative from 72 to 1 made the independent check reject. [Producer](calculate.py) · [Independent checker](verify.py) · [Exact certificate](certificate.json)

~~~sh
ulimit -v 262144
.venv/bin/python -B research/ODD-RECOVERY-20261211-001/competition/calculate.py
python3 -B research/ODD-RECOVERY-20261211-001/competition/verify.py
.venv/bin/python -B research/ODD-RECOVERY-20261211-001/competition/verify.py --membership
~~~

This is a finite inverse calculation on the declared strict words. The positive coefficients weight equality of letters in a pair. The individual triple contributions and the single extra difference describe which choices of those weights reproduce the roster. The calculation supplies no physical growth or selection of a weighting.
