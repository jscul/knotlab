# An old decision survives as its two measured tables approach each other

**Claim.** After the [spent decision](../spending/proof.md) at even entrance, replace every intact six by three doubles, and repeat for $n\ge1$ generations. Use all opening spares too, after spending the outstanding opposite pair. On matching every output by its parents' matched positions, the maximum absolute difference of any corresponding entry of either whole table is at most
\[
 \tfrac12(47/48)^{2(n-1)}.
\]
Nevertheless two fixed proposals on current descendants of $W$ are both offered separately and jointly permitted exactly after $Y$. After taking the same first proposal, permission for the second differs. One individual offer across $V,W$ already differs before taking either. Weights give one unit per distinct missing word. This is a statement about precision per entry, with growing numbers of names. It is independent of the [earlier numerical family](../precision/proof.md).

## Counts through one replacement

The argument applies whenever all old names are in matched sixes and at each supported vector of parities the missing words consist of every product of mixed slices. Only the distribution of the old parities may differ. Call the two possible parities even and odd. Treat a six before the intervening generations as a root. For the $3^j$ groups now descended from one root by $j$ replacements, let $E_j,O_j$ count their full words at each root parity. The parity of every earlier group is uniquely recovered from its children's parities, so no interior variable is counted twice. Put $z_j=O_j/E_j$. From $E_0=30,O_0=32$ and the [three-double condition](../renewal/proof.md),
\[
 E_{j+1}=3E_j^2O_j,\qquad O_{j+1}=E_j^3+3E_jO_j^2,
 \qquad z_{j+1}=z_j+1/(3z_j).
\]
In particular $z_j$ grows without bound, since its square increases by at least $2/3$ each time. Conditional on its parent's parity, a child with $j$ replacements below it is odd with probability $1/3$ at even parent and $2z_j^2/(1+3z_j^2)$ at odd parent. Their difference is positive and less than $1/3$. The same two conditional values apply under any exterior weighting inherited from the other groups. Thus dependence of its marginal on an ancestor $a$ levels up is at most $3^{-a}$.

Fix any one available letter below a root. Let $F_j$ count words in the even list whose flip there lands in the odd list. Flipping back bijects the surviving lists. $F_0=30$. Across one more replacement all three one-odd patterns allow toggling the marked child. The unchanged children give
\[
 F_{j+1}=F_j(E_j^2+2E_jO_j),\qquad
 \frac{F_{j+1}}{E_{j+1}}=\frac{F_j}{E_j}\frac{2+1/z_j}{3}
 \le \frac{47}{48}\frac{F_j}{E_j}.
\]
At either root parity the surviving fraction is at most $(47/48)^j$.

## Every entry under one matching

Let $d$ be the fraction lost on exchanging two names, $u$ their disagreement share and $h$ the fraction surviving a simultaneous flip of both. Within one final six, $d=0$ and $u$ is either $8/15$ at even parity or $1/2$ at odd parity, averaged with its actual weights. Its difference between histories is at most $3^{-n}/30$. Between different final sixes, complementing the whole of either is a symmetry. Thus $u=1/2$ and $d=(1-h)/2$: the symmetry exchanges agreement and disagreement while preserving flip survival.

If two marks belong to different roots, each must survive its own flip up to its root. Conditional on the root parities the two branches fill independently. Thus $0\le h\le(47/48)^{2n}$. If instead their first common group is $j$ replacements above them, $1\le j\le n$, condition on that group's parity. The survival probability in either sector is the same in both histories, at most $(47/48)^{2(j-1)}$, by applying the bound in the two different child groups. The two sector weights can differ by at most $3^{-(n-j)}$. Hence
\[
 |d_X-d_Y|\le\tfrac12(47/48)^{2(j-1)}3^{-(n-j)}
 \le\tfrac12(47/48)^{2(n-1)}.
\]
No choice of matching, root by root or entry by entry, depends on any measured value.

## Actual permissions on the last descendants

A single marked letter can carry a change of parity at any depth. Give the two unused sibling groups even parity at every intervening level and choose mixed remainders at the terminal six. This supplies both orientations simultaneously. Two marks in the same terminal six can similarly take all four settings when its other four letters are mixed. Every unused subtree can be filled at its assigned parity.

* A cross of one mark below $V$ and one below $W$ fails after $X$, when both are forced even. After $Y$, $01$ and $10$ share a common exterior in the replaced part. For instance set the other thirteen output parities to zero in the [replacement equations](../unmarked/proof.md). Lift both flips to the final marks.
* Call the first three children of $W$ by $A,B,C$. Take a mark beneath each of $A,C$ and two different marks in a single terminal six beneath $B$. Pair the first mark with one middle mark and the last with the other middle mark. Two independent flips span all four parity triples on $A,B,C$ having the required total. Every later old parity is recovered by summing descendant parities with a constant, so no setting of the remaining letters avoids those four triples. At even $W$ they include the forbidden $111$. Each single flip still has a witness, using the two one-odd settings differing at its two children. At odd $W$ all four even-total triples occur. Lift them to the *same* terminal exterior as just described, keeping the middle remainder mixed. This works after $Y$ and proves refusal after $X$. Both orders are covered.

Thus exact permissions can continue to differ at arbitrarily small measurement discrepancies, with all pre-existing names spent. This argument alone makes no claim about hitting fixed rounding boundaries. In particular a threshold placed exactly at $d=1/2$ can detect the individual cross at every age.
