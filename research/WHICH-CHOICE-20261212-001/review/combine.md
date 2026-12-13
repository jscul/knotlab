# Referee derivation for a succession of actual competing choices

The proposed construction implements conjunction. Start on a six whose missing words, at each supported setting of all other names, are every mixed word of its prescribed parity $q$. Give the current carrier value 1 when only even is possible overall. Both proposed births are legal at every such entrance, and they exclude each other with both rival inputs still available. After the same further write on both histories, the next carrier value is 1 exactly when the previous value was 1 and the first pair was chosen. [Physical two-completion rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

## Exact local conditions

All sums of letters and parities in the calculation are modulo two. Fix any supported entrance exterior. Double two names of its six, leaving four original names $G$ and a fresh six $H$. Write $g=p(G),h=p(H)$. The result requires $M(H)$, $g+h=q+1$, and $q=1$ or $M(G)$, where $M$ means both letters occur. Indeed a constant remainder has even parity. In this case the old pair must be opposite to protect mixing in both orientations, which is possible precisely at odd entrance.

Perform the double and then the cross on $H$ specified in the construction. The three surviving groups have sizes 3, 5 and 6. Only the three-name group $R$ has a mixing condition dependent on $h$. It must be mixed if $h=0$. Two further crosses between the five and six leave $K$ of size three and $L$ of size four and produce $M,N$ of size six. Write $r,k,l,m,n$ for their five respective parities, in the order $R,K,L,M,N$. At the proposed choices the exact conditions are

$$
\begin{aligned}
g+h&=q+1, &h&=r+k+l+m+n,\\
q=1\ &\text{or}\ M(G), &h=1\ &\text{or}\ M(R),
\end{aligned}
$$

with $K,L,M,N$ all mixed. In a cross each of the two shortened groups must stay mixed when the removed letter takes either value. Each such cross reverses their joint total after adjoining its output. The two reversals cancel in the expression for $h$.

Number the surviving $K$ names $K_1,K_2,K_3$ in their original order on both histories. These are the original $K_4,K_5,K_6$ in the two-output construction. Take $X=(K_1,G_1)$ or $Y=(K_2,M_1)$. Both would require the two bits $K_1,K_2$ to flip independently. One of the four combinations then makes them both equal to $K_3$, violating $M(K)$. Individual witnesses, including all preparatory prefixes, follow from the explicit fillings below. Disjointness makes the refusal independent of order.

In both histories take $V=(G_2,G_3)$. Write $v=p(V)$, and $d$ for the parity of the output made by the earlier choice. The two choice outputs are distinct sets of names. On $X$ the two backward orientations of that choice force $K_2\ne K_3$ and $M(R)$, since $h$ varies with $K_1$. For $q=0$ they also require $G_2,G_3,G_4$ to be mixed. Requiring both old orientations for the common $V$ then forces $v=0$. On $X$ the complete remaining parity equation is

$$d+G_4+r+l+m+n+v=q.$$

The other requirements are the stated opposite pair, mixing of $R,L,M,N$ and both fresh outputs, and $q=1$ or $v=0$. In particular, they admit either $v$ if $q=1$.

On $Y$ put $m_*=p(M_{2:6})$. Its backward orientations require $K_1\ne K_3$ and $M(M_{2:6})$. Here $h$ stays fixed, since $K_2,M_1$ flip together within its parity sum. After the common double the two expressions for $h$ are

$$h=r+l+m_*+n+d=q+G_1+G_4+v.$$

There remain the constraints $h=1$ or $M(R)$ and $q=1$ or $v=0$ or $G_1\ne G_4$, together with the indicated mixing of $L,N$ and the two outputs. Thus the two residual $G$ names can protect both orientations even when $q=0$ and $v=1$.

For explicit witnesses set $G_4=K_3=0$, the surviving one of $K_1,K_2$ to 1, and $R,L,M_{2:6},N$ to mixed even words. On $X$ put its remaining $M_1=0$ and give its choice output any mixed word of parity $d=q+v$. This realizes every $v\le q$. On $Y$ put its remaining $G_1=1$ and give its choice output a mixed word with $d=q+v+1$. This realizes both values of $v$. Any mixed $V$ of the designated parity works. All genuinely common unmarked letters in these fillings have the same values. A specified parity of $V$ may require a different private decision-output word, as the equations show. The numerical preference used to select between offered births, if any, plays no part in their legality.

## Consequence and scope of iteration

Taking the union over supported entrance exteriors is legitimate because every operation uses only the designated six and its descendants. At each supporting new exterior the full mixed slice of $V$ of its prescribed parity occurs. If no odd $V$ is possible, $V$ is an independent mixed-even factor. The table proved above gives $b'=b\,\mathbf1_X$, where $b=1$ means the input admits only even. In particular the $Y$ result can be odd even when the input could only be even.

The common write making $V$ consumes the same two actual names on $X$ and $Y$. Recursion uses only that $V$. Every later preparation and each specified comparison therefore has the same producers and names even when one previous choice is changed. The disjoint pairs made distinct choices on every round, including after an earlier $Y$, since $M(K)$ was unconditional. Starting at an independent even six, the output after $n$ rounds is 1 precisely when all $n$ actual choices were $X$. For each one of those choices, replace it alone by its legal competitor, retain every other choice, and the final six admits odd words. On a history already containing another $Y$, this individual replacement need not change the result. Different histories with a $Y$ can give the same answer.

To read the answer as a permission, the known two-double test uses two disjoint proposed crosses, each individually possible. They are jointly possible in either order exactly when the carrier admits an odd slice. Two final trial names were made by the common birth of $V$, and two were made by the subsequent preparations. Prescribing an infinite sequence of the actual choices defines legal histories with all those finite prefixes. The conjectured accumulation is therefore valid on a single prescribed route for each sequence. [Two-double test](../../READ-THE-NEXT-SIX-20261212-001/criterion/proof.md#the-shorter-preparation)

## Reading individual earlier choices after a second common write

I also checked the extension that spends two specified $R$ names to make a disjoint fresh six $W$ of parity $w$. On $X$ the whole $R$ triple had to stay mixed, so $w=0$ and $v\le q$. On $Y$ the new condition is $w\le h$. With $\gamma=G_1+G_4$ the parity equation gives $\gamma=q+v+h$. At $q=0$, $v=h=1$ would force $\gamma=0$ and would allow both the consumed and the surviving $G$ pairs to be constant together, spoiling mixing. All remaining cases extend. Indeed take $h=w$, use the forced $\gamma$, and set the fresh decision-output parity using the remaining total. Thus $Y$ gives exactly $vw\le q$. In each permitted sector the two fresh groups admit every combination of mixed words of their designated parities at one supporting local exterior. [Two-output construction](../carry/archive.md)

Eliminating successive continuing parities backwards gives $w_j=0$ for each $X$ and $s\prod_{j:Y}w_j\le q_1$, with $s$ the final continuing parity and $q_1$ the original entrance. At $s=0$ all $Y$ records can be odd together. At odd $s$ and even entrance at least one $Y$ record must be even. Hence the indexing and the joint restriction matter when the earlier choices are read individually.

The three-double query consumes all six original names of a record. Its two proposed crosses add the independent parity changes $(1,1,0)$ and $(0,1,1)$ on the three fresh groups. The four combinations cover the required parity class. The excluded triple $(1,1,1)$ belongs to that class precisely for an even entrance. Thus both crosses are possible exactly at odd entrance. Taking just one cross leaves its untouched six with the full set of outgoing parities $d'\le d$. The sector relation above is closed under lowering any one bit, so existentially replacing $d$ by such a $d'$ preserves the whole projected relation. The choice $d'=d$ supplies the reverse inclusion. Each supported sector still has one exterior supporting the product of its mixed slices, allowing later operations. Consequently refreshing the first $n$ records after decision $n$ is legal at every finite stage and revisits each fixed record infinitely many times on that itinerary. The record index and the schedule are supplied. The joint support also specifies where different records depend on one another.
