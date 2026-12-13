# Getting both histories to approach from the same side

Use the [four additional decisions](extra.md), then replace all sixes uniformly for $n$ generations. We show that, for each matched root, its two odd probabilities in the complete weighted missing lists have limits strictly on the same side of one half. A root here means a six present immediately before the uniform replacements. Untouched identical independent factors need no comparison of signs, since their measurements agree exactly.

## Count the largest powers of the weight

Write $z=z_n$ from the [replacement counts](proof.md). Up to a common factor, an odd root has weight $z$, an even one weight 1. Thus among finitely many earlier parity rows, only those with the greatest number of odd roots contribute in the limit. This weights whole missing words uniformly. It does not weight growth histories.

Use the [fifteen-six equations](../unmarked/proof.md#the-fifteen-output-sixes). Denote the parity of $T$ by $a$ and the other cleanup single by $b$. The four lists of lengths $2,2,3,3$ each exclude the all-one pattern. Among their ten bits there are $C=2\cdot2\cdot3\cdot3=36$ settings of greatest weight six and $3C$ settings of weight five: losing one odd in a particular list gives the ratio $1/2,1/2,1,1$ respectively. Add $a,b$ to the ten. Let $A,B$ denote their twelve-bit weight polynomials for odd and even total. The leading terms are $5Cz^7$ and $Cz^8$ respectively. For $A$, either one of $a,b$ is zero or one of the four lists falls short by one.

For a single added $X$ at even entrance, its $V$ must have parity zero and these twelve bits have odd total. At odd entrance $V$ can be even with even total on the twelve, or odd with odd total. Its $K$ output and $W$ are fixed even. If the continuing output is itself replaced another $i$ times with effective odd/even weight ratio $r_i$, the ratio at this entrance is therefore
\[
 r_{i+1}=r_i+B/A,\qquad r_0=z,\qquad r_i/z\longrightarrow c_i=1+i/5.
\]
The factor for an even continuation cancels. An odd final output requires staying odd at every link. At odd entrance to this entire chain its conditional probability is exactly $z/r_i$, tending to $1/c_i$.

## Limits at the first decision

At $q=0$ after $X$ the other two designated outputs $v,w$ are zero. After $Y$ the full list is given by the odd total on $a,b,v,w$ and the ten bits, with **at most one** of $a,v,w$ odd. Indeed exactly one of $a,v,h$ is one and $w\le h$. These constraints also suffice. In particular $01$ and $10$ on $v,w$ still have a common exterior after replacing $T$: take $a=0$ in both and use the same completion of its substitutions. All the permission comparisons in the base proof still apply.

Let $c=c_i$ and $s=c$ on the first $X$ history or $s=c+2$ on the first $Y$ history. In units of $Cz^7$, after cancelling the common even factor, the leading mass is $1+4s$. With none of $a,v,w$ odd, $b$ and all four lists attain their maxima. With one of them odd (effective weight coefficient $s$), there is either a loss at $b$ or one lost odd in the lists. In this second case there are $1+3=4$ units per coefficient. The limiting probability that the original $a$ is odd is $4c/(1+4s)$. The **last** continuing six below $a$ therefore has limiting odd probability
\[
 \frac4{1+4s}=
 \begin{cases}
 20/41,\ 20/81 & i=4\quad(X,Y),\\
 20/37,\ 20/77 & i=3\quad(X,Y).
 \end{cases}
\]
Four suffice. Three still straddle one half by this test. The latter comparison does not by itself prove that rounding separates three.

The original $v,w$ are zero or have limiting odd probability $4/(1+4s)<1/2$ at $i=4$. The original $b$ has limit $(1+3s)/(1+4s)>3/4$. Each entry of a length-two list has limit strictly below $1/2$, since at maximum the list has one odd entry and it has a positive chance of losing it. Each entry of a length-three list has limit $(2-s/(1+4s))/3>1/2$ by the same count. The $K$ output is even.

## Limits at each added decision

The twelve ancillary bits in each extra $X$ have distribution given by $A$ unless the continuing parity drops from odd to even there, when they use $B$. In the limit the probability of that drop at a specified link is $\delta=4/[5(1+4s)]$. Indeed conditional on initial odd, the drop at any particular one of $i$ links has weight ratio $(B/A)/r_i$ by the recurrence. Given no drop, the $A$ maxima give either single probability $4/5$, each two-list member $9/20$ and each three-list member $3/5$. Given a drop the respective values are $1,1/2,2/3$. Mixing these with $0<\delta<1$ preserves all three strict sides. All new $K$ outputs and $W$ records are even. This exhausts the matched roots. The [rounding argument](rounding.md) turns these signs into eventual equality of all entries at each fixed positive binary precision.
