# Successive complete replacements may overlap arbitrarily

**Theorem.** Start at the eight-name seed and use either uniform eligible first name followed by uniform partner, or uniform legal unordered pair. Almost surely no actual fresh six begins an infinite line on which every six is completely spent in three internal doubles and the next six is one of its three actual outputs. This allows the child to begin, or even finish, before its parent finishes. Any number of ancestors can be unfinished at once. The line and the choice of child at each step can be selected after observing the whole history. For any specified still-intact six at an observed cut, the chance of a line of $h$ complete parents is at most $(40/19)(199/200)^h$.

**Nearest result.** The [single-parent bound](proof.md) suffices if the next child is intact when its parent finishes. Conditioning there would expose part of the chosen child's early history in the present problem. Instead, at the birth of a *first* child retain the requirement that its parent's four remaining names must still finish correctly. All estimates below stop as soon as the next candidate child is born. Every retention and every discarded requirement is specified at that cut. This closes the arbitrary-overlap single-line question left open in the preceding analysis. The stronger global finiteness of two same-producer hits is special to [uniform pairs](occurrences.md).

## Two finite-depth bounds

Say that a six is complete when all six original names have been spent in three pairs within that six. Rank its three children by the order of these doubles. Let $P_h$ be the supremum, over observed finite histories with a marked still-intact fresh six, of the conditional probability of a line of $h$ complete parents starting at it. Let $F_h$ use an observed cut immediately after the **first** internal double of a previously untouched six. Start the line at its fresh child $U$ and also require the previous parent's remaining four $R$ to finish internally. Both suprema are at most one at $h=0$. The future service of the marked component is left unconditional.

Three prefix bounds suffice.

1. From an intact six, the chance of producing its second internal child before any of its names is spent outside is at most $13/50$. Its third such child has the same upper bound.
2. In the setting of $F_h$, the chance that $U$ produces its first internal child before either $U$ or $R$ suffers an outside use is at most $19/50$.
3. In that setting the chance that $U$ produces its second internal child before either suffers such a use is at most $29/200$, also an upper bound for its third. A completed $R$ already satisfies its requirement.

To derive the recurrence, wait separately for the birth of the child of each rank, with any violation of the required prefix ending that opportunity. These are stopping stages. For a first child the continuing line requires that the current parent finish, so $F_h$ bounds it from that child's birth. For the second and third children use the larger freedom of $P_h$. In the second starting setting, also enforce the requirement on the old $R$ up through the new child's birth, then discard its remaining future obligations for the upper bound. A union over the three actual children now gives

$$
 \begin{pmatrix}P_{h+1}\\ F_{h+1}\end{pmatrix}
 \ \le\
 \begin{pmatrix} 13/25&1\\ 29/100&19/50 \end{pmatrix}
 \begin{pmatrix}P_h\\ F_h\end{pmatrix}.
$$

For $v=(1,19/40)^{\mathsf T}$ the matrix sends $v$ to at most $(199/200)v$ in each entry. The first entry is $199/200$ and the second is $941/2000<3781/8000$. At depth zero the vector is at most $(40/19)v$. Iteration gives the stated bound and hence zero chance of an infinite line from the marked six. Taking the countable union over every birth gives the retrospective assertion. No independence between the three children, or between a child and the eventual success of its parent, was used.

## Counting draws when some names must still be paid together

Every current permission component is a complete menu of even size. After a local birth its children have combined size four greater than the old component. Outside births cannot reunite separated components. Conditional on a specified component acting at the next global step, its unordered pair is uniform inside it under either weighting. Conditional on the draw touching some still marked names in that component, the touching pairs are therefore equally weighted. Bounds on the share of permissible touches apply at the first such touch by summing over histories with no previous touch. Where we count the *next local draw* instead, its component stays unchanged until it acts. If the required touch or draw never occurs, the counted prefix cannot succeed. [Physical menus and parity](proof.md#a-bound-at-one-intact-six)

Write $M(G)$ for a group containing both bit values, and $p(G)$ for its parity. A fresh six $Q$ that remains intact has predicate $M(Q)H(p(Q),z)$, including any old exterior restrictions in $H$. After its first internal double the exact requirement on $R_4,U_6$ is

$$
 M(U)\,[M(R)\ \lor\ p(U)=0]\,H(1+p(R)+p(U),z).
$$

At least one combined parity is supported, and all words at that total with $R,U$ both mixed are available. A constant four can be made mixed at its old parity. Both properties survive arbitrary births outside these ten names. Thus the ten stay in one complete component up to their next touch.

We use small local calculations in which several groups of size at least three have all their mixed words at a given combined parity. All such groups then share one component. For a flip in two different groups take mixed unmarked tails and fit the total. With a three-place group the other, larger groups supply either parity. A mixed pair can be held opposite while applying this argument to the larger groups. When membership of the pair itself is needed below we give a separate witness.

## Producing a second child from an intact six

At a possible first touch of $Q$ let $z_0$ be its number of outside partners in its current component. This number is even. The internal share of touching pairs is $15/(15+6z_0)$. After an internal first touch the initial state is the $R_4,U_6$ state above. Until either of these is next touched the share of touching pairs that use $R$ with a name outside $R$ is $(24+4z)/(45+10z)\ge2/5$, with $z$ the current number of additional names. Such a use already defeats a second internal child.

If $z_0\ge4$ the chance of the required prefix is consequently at most $(5/13)(3/5)=3/13$. At $z_0=2$, the first internal share is $5/9$. The ten then form a component of size ten or twelve. For a size-twelve component, at the next local draw there are six pairs within $R$, fifteen within $U$, and thirteen involving only the other two names and $U$ with at least one of the two outsiders. The remaining 32 spoil $R$. In the $U$-internal case the resulting groups $R_4,B_4,V_6$ support their entire all-mixed sector at a combined parity. The two doubles require mixing on $R$ and $B$ only conditionally, so making both mixed suffices. They lie in one component of size fourteen or sixteen. At its next local draw at least $2/5$ of pairs use $R$ with an outsider, as $40/91$ and $48/120$ both meet that bound. The chance of making a second $Q$ child after the first internal touch is thus at most $(6+15\cdot3/5+13)/66=28/66$. In a size-ten component the same count gives $(6+15\cdot3/5)/45\le28/66$. Including the $5/9$ first share gives less than $13/50$.

If $z_0=0$, after the first double all ten names constitute one whole component. Count its six $R$-internal pairs as successes. If one of the fifteen $U$-internal pairs occurs instead, the next local draw is in the entire fourteen-name component $R_4,B_4,V_6$ just identified. Six pairs there are $R$-internal, and 45 pairs are entirely away from $R$. After any of the 45, $R$ still has a component of size at least sixteen and at most eighteen. To check this explicitly, the double within $B$ leaves group sizes $4,2,6,6$; the double within $V$ gives $4,4,4,6$; and the cross of $B,V$ gives $4,3,5,6$. In each case mixing every group suffices at the combined total. The original four and the other groups of size at least three therefore share a component, including when the pair is held opposite. At its next local draw the share that avoids using $R$ with an outsider is at most $97/153$, attained in the size-eighteen count. This gives the upper bound

$$
 \frac6{45}+\frac{15}{45}\frac{6+45(97/153)}{91}
    =\frac{6029}{23205}<\frac{13}{50}.
$$

This proves the first prefix bound. Each calculation bounds success from the specific draw at which the initial touch occurs. An arbitrary wait before that touch allows the number $z_0$ to change and does not affect the bound.

## Producing a child while the old four must also finish

At a possible first touch of $R_4,U_6$ there are $45+10z$ touching pairs, where $z$ counts the others in their component then. For $U$ to produce an internal child while its old parent is still viable, this first touch must use an internal pair of $U$ or of $R$. Their counts are 15 and six. In particular the required share is at most $21/(45+10z)$.

After a $U$-internal first touch the new groups are $R_4,A_4,V_6$, all in one component. The next local draw, if a second internal child of $U$ is ever to be born before either obligation fails, must use a pair within $R$, within $A$, or entirely outside $R,A$. There are respectively $6,6,\binom{6+z'}2$ such pairs, where $0\le z'\le z$ are the extra names in this new component. This counts some draws that will fail later.

After an $R$-internal first touch the groups are $R_2,U_6,V_6$. Along with the two mixed sixes the precise condition is

$$
 [M(R_2)\ \lor\ p(U)=0\ \lor\ p(V)=0]\, H(p(R_2)+p(U)+p(V),z_{\rm ext}).
$$

They too all belong to one component. Keep $p(V)=0$ to flip a letter of $R_2$ together with a letter of $U$ at an admitted total, with mixed terminal tails. Keeping $R_2$ opposite connects $U,V$. The next local draw must use a pair within $R_2$, within $U$, or entirely outside both, giving respective upper counts of $1,15,\binom{6+z'}2$. This is necessary even to produce $U$'s *first* internal child with $R$ still viable. Both formulas come from the same two backward orientations. Before either first touch the earlier outside draws preserved the displayed old predicate.

For the first-child bound, if $z\ge2$, $21/(45+10z)\le21/65<19/50$. At $z=0$, a first $U$-internal pair immediately produces the child, while a first $R$-internal pair still requires the just-described permissible next draw. This gives $(15+6\cdot31/91)/45<19/50$.

For the second-child bound at $z=0$, either first internal touch still needs a permissible next draw. The upper share is

$$
 \frac{15\cdot27+6\cdot31}{45\cdot91}=\frac{591}{4095}<\frac{29}{200}.
$$

For $z>0$, in either case the admissible share at that next local draw is at most

$$
 g(z')=\frac{16+\binom{6+z'}2}{\binom{14+z'}2}
       =\frac{z'^2+11z'+62}{z'^2+27z'+182}.
$$

This increases for $z'\ge0$, since its derivative has numerator $16z'^2+240z'+328$. The two shares together are bounded by $(21/65)(44/120)$ for $z=2$ and by $(21/85)(136/276)$ for $4\le z\le10$. For $z\ge12$ the first-touch share $21/165$ alone suffices. All are below $29/200$. This proves the second and third prefix bounds used in the recurrence.

The result charges physical pairings of names from an actual producer. It allows arbitrary other births, including ones in the same component and work by early children. A successful finite line may be arbitrarily long in different occurrences, as the [finite restart calculation](occurrences.md#an-exact-restart-under-uniform-first-names) shows. The proof gives no exclusion for a different way of copying information which does not complete each parent by three internal doubles.
