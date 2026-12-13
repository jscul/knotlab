# Can swapping the two sides of a one-zero restriction hide its position?

*Earlier step.* The [general reconstruction](../general/proof.md) uses these intermediate calculations and addresses the remaining physical cases. Limits below refer to this step alone.

I found no obstruction from rearranging four fixed rooted branches around a trivalent one-zero site \(Q\) joined to a trivalent parity site \(P\). Such a rearrangement **cannot** preserve all named pair measurements if it changes which pair of branches meets at \(Q\). The branches may be different from one another. The result assumes that, under the comparison, each branch keeps its own conditional word sets at its boundary, up to a fixed reversal of that bit. The general problem supplies neither this matching of branches nor their conditional lists. [Instrument](../instrument.md) · [Physical tie on four products](../../TWO-COUNTS-20261212-001/transfer/vanishing.md#a-quartet-tie-on-an-actual-one-zero-table)

## Unequal free counts always leave a conditional pair signal

Cut a link in the normalized physical tree. In the branch write \(M_0,M_1>0\) for the numbers of fillings at its boundary bit, with the other side removed. If \(M_0\ne M_1\), there are two available names inside this branch for which the probability \(h\) of a simultaneous flip differs at the two prescribed values. This concerns the free counts of the **branch itself**. A branch with \(M_0=M_1\) may be insensitive even if its physical neighbor subsequently gives the bit very unequal probabilities. Four free letters with their parity prescribed are an example: both classes have eight words and all two-letter flips work within both. [Normalized tables](../../TWO-COUNTS-20261212-001/reduced/normal.md)

Prove the claim by induction toward the ends. A boundary with unequal counts is invariant under complement, since a changing one pairs every filling with a filling at its opposite bit. At a \(P\), unequal counts in the parity of the children require every child to have unequal counts. Fix one child. The parity of the other children has a nonzero bias, so conditioning on the two parent values gives two different probabilities for the chosen child's bit. This follows directly by writing that bit plus the independent remaining parity as the parent bit, up to a sign. By induction there is an internal pair with different \(h\)'s in the two child slices. Flipping its two names preserves the child bit, so the parent-slice \(h\) is the weighted average of precisely those two values. The different weights distinguish the parent slices. A single available letter as child is balanced.

At \(Q\), setting the parent port to zero forces every child port to one. A pair of leaves from distinct children cannot flip together there. When the parent port is one, the unique zero may transfer between these two children. For each selected leaf its branch has a filling admitting its flip together with the attachment bit. Choose those fillings, use opposite attachment values, and fill the other child ports at one. The conditional \(h\) is now positive. This argument includes a contracted \(Q\) of any arity. [Simultaneous branch fillings](../../TWO-COUNTS-20261212-001/review/permission.md#a-fresh-and-an-old-name)

At a \(C\) with at least four changing places, all of those places are children because the parent is invariant. Choose two changing children and one leaf in each. Write \(w_x,w_y>0\) for the free chances of flipping each leaf with its attachment. Successful child flips have balanced attachment values. The two marked bits were already balanced and independent in the free product. At parent one there are no holes and \(h_1=w_xw_y\). At parent zero the two excluded child rows have positive equal mass \(e\). Their translates by flipping the two selected places are distinct from both originals, since at least four places change. Each translate has the same mass. Thus
\[
       h_0=w_xw_y\frac{1/2-4e}{1/2-2e}<h_1.
\]

Only the all-invariant \(C\) of arity four remains. Its three children have independent free probabilities \(p_1,p_2,p_3\) of bit one. Let \(T_b\) be the free probability of satisfying the local table at parent \(b\). Parent zero requires exactly two child ones; parent one allows any odd child word. For two marked children \(i,j\), leaving \(k\) unmarked, the conditional flip probabilities are \(w_xw_y p_k/(2T_0)\) and \(w_xw_y/(2T_1)\). If all three such comparisons agree between the slices, every \(p_k=T_0/T_1=p\). Substituting gives
\[
       3p^2(1-p)=p[3p(1-p)^2+p^3],\qquad p=3/4 .
\]
The chosen child's posterior for one is then \(2/3\) at parent zero and \(5/6\) at parent one. Its own free bit is biased, so induction supplies a pair inside that child whose conditional \(h\) differs. Reversing a link bit merely exchanges the condition labels. This proves the claim in every case.

## Eliminating the core link

First let \(A,B\) be the two branches on the \(Q\) side and \(C,D\) the other two. Here the four letters stand for entire disjoint sets of available names. Give the \(Q\) arms defect flags equal to one when their \(Q\)-side bit is zero. The core condition becomes \(A B=0\) on their two flags, together with one fixed parity \(p\) of all four flags. The \(P\) flags may use either boundary convention; any reversals change only \(p\). Give each arm its free uniform filling. Let \(T\) be the probability the core accepts and \(w_x\) the free leaf-and-port flip chance of a name \(x\) in its arm. At a success the port flag is fair. Hence for leaves \(x,y\) in different arms, \(2T h_{xy}/(w_xw_y)\) takes the following values:

| Marked arms | Value under the free product of the unmarked arms |
| --- | --- |
| \(A,B\) | \(\Pr(C+D=1-p\bmod 2)\) |
| \(A\) and either \(P\) arm | \(\Pr(B=0)\) |
| \(B\) and either \(P\) arm | \(\Pr(A=0)\) |
| \(C,D\) | \(\Pr((A,B)\ne(1,1))\) |

For example two \(Q\) arms must have opposite flags before and after the flip. A single marked \(Q\) arm can take both flags exactly when the other \(Q\) arm has flag zero. The factors \(w_x,w_y\) are positive and fixed under the hypothesized branch matching. These formulas use all outside fillings at once. The preceding transfer theorem recovers \(h\) from the two named measured matrices. [Two-letter transfer](../../TWO-COUNTS-20261212-001/transfer/proof.md)

Suppose one former \(Q\) arm \(A\) and one former \(P\) arm \(C\) change sides, leaving \(D\) at \(P\). Divide the comparisons to \(D\) by the corresponding \(w_xw_y\). The value for \(A,D\) is strictly smaller than that for \(C,D\), since the latter also counts \(A=0,B=1\). After the interchange the strict inequality reverses. This rules out a full measurement match, irrespective of the four free count ratios.

## The only possible tie when both sides move

Now suppose the second presentation makes \(C,D\) the \(Q\) arms and \(A,B\) the \(P\) arms. Define each arm's flag in its own \(Q\) convention, retaining it also in the presentation where that arm is at \(P\). Denote by \(T_1,T_2\) the two core acceptance probabilities, allowing either total parity in each. In a putative match, the four comparisons between the two pairs force the free defect odds of \(A,B\) to be equal, say \(x>0\), and those of \(C,D\) equal, say \(y>0\). For instance the old \(A,C\) and \(A,D\) entries agree after division by their \(w\) factors, while the new entries measure the probabilities for \(D\) and \(C\) respectively to be zero. The same four comparisons give \(T_2/T_1=(1+x)/(1+y)\).

For two arms of equal defect odds \(t\), their two parity probabilities have numerators \(1+t^2\) and \(2t\) over \((1+t)^2\). Put \(G_y=\Pr(C+D=1-p_1)\) and \(G_x=\Pr(A+B=1-p_2)\), with parity sums understood. Equality of the \(A,B\) and \(C,D\) comparisons, using the displayed ratio of normalizers, gives
\[
  G_y=\frac{1+2y}{(1+x)(1+y)},\qquad
  G_x=\frac{1+2x}{(1+x)(1+y)} .
\]
Substitution of the two possible parity numerators means that \(y\) maps to \(x\), and \(x\) maps to \(y\), by one of
\[
  f_{\rm even}(t)=\frac{t(3+t)}{1+t^2},
  \qquad f_{\rm odd}(t)=t+\frac12+\frac1{2t}.
\]
The actual normalizers are \(T_1=[1+(2x-1)G_y]/(1+x)^2\) and \(T_2=[1+(2y-1)G_x]/(1+y)^2\), by separating zero and one defect on the \(Q\) pair. Reinserting their required ratio gives
\[
                      (x-y)(4+x+y-5xy)=0 .
\]
If \(x\ne y\) and one exceeds two, the other equals \((x+4)/(5x-1)<2/3\) when \(x>2\), with the roles exchangeable. Both functions exceed one at any argument above two. Below two both functions strictly increase the argument; at two neither decreases it. Thus values at most two can map to one another only when both equal two, using the even numerator. This is also the only positive fixed point. Both effective total parities are then odd.

At these free odds, give flag configurations weight \(2^{\#\text{ defects}}\). With \(A,B\) the \(Q\) arms the total admitted weight is 24. A given \(Q\) arm has defect weight 10, while a given \(P\) arm has defect weight 18. Thus each arm's posterior changes between \(5/12\) and \(3/4\) when the two sides are exchanged. Its own free odds two are unequal. The conditional visibility result supplies two actual names **inside that arm** with different conditional flip probabilities. Their full \(h\) is the posterior average of the two conditional values, and therefore changes. This removes the sole candidate left by all cross-arm comparisons.

The 49-birth tie equates three products from four named leaves. It provides no identical rooted arms or evidence of equality of the full named matrices. The proof above rules out further candidates using unchanged arms and different core groupings. It does not identify the arms from the measurements when a proposed name bijection cuts across them, or exclude compensating changes of their conditional word sets. These are the remaining obstacles to turning this argument into an unrestricted prediction.
