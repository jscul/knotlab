# Agreement after successive uniform completions

**Theorem.** Start with a uniform allowed word on the seed. At each birth take a uniform allowed completion at the two actual inputs. Use the odd-or-constant rule on an even number $q+2$ of names, $q\ge4$, adding $q$ fresh names each time. Show only the available names at the stopping stage, across independent assignments to one fixed history. Pairwise agreement alone determines the partition of those names by maker and the number of shared names between each two makers still represented, including makers with only one name left. There is no restriction on how many other knots have disappeared from this observation.

Write $s_x=(-1)^{x}$, $r(x,y)=\mathbb E[s_xs_y]$ and $h=2(2^{q-1}+1)$. At the seed $r=1/(h-1)$ on each distinct pair. Indeed all the odd words contribute zero in sum, and both constants contribute one. At a later knot with inputs $i,j$, the new signs have conditional means $(s_i+s_j)/h$ and the product of any two different new signs has conditional mean $(1+s_i s_j)/h$. To see this, for either input parity there are $2^{q-1}$ ordinary completions. Their sum for any one fresh sign or any two-sign product vanishes by flipping one measured and one other fresh bit. An equal pair of inputs permits one more row, the matching constant. Mixed inputs have no extra row.

Consequently at a birth, writing $a,b$ for two fresh names and $x$ for any untouched available name,
$$
    r(a,b)=(1+r(i,j))/h,\qquad
    r(a,x)=(r(i,x)+r(j,x))/h.
$$
Later births preserve the full earlier distribution under successive choices. The induction starts with $R=1/(h-1)$ at the seed. Every distinct physical pair of simultaneously available names has $0\le r\le R$, since $(1+R)/h=R$ and $2R/h<R$. Pairs of the same maker have $1/h\le r\le R$ and those of different makers have $r\le D=2R/h$. Hence thresholding gives the true maker groups, including singletons.

For a pair from two makers let $a$ come from the later one, and $x$ from the earlier. The birth inputs differ from $x$ since $x$ is still available. Exactly $j=0,1,2$ inputs were made by the maker of $x$ if and only if the two physical knots share $j$ names. Applying the two intervals to the second formula gives
$$
\begin{array}{c|cc}
j & \text{lower} & \text{upper}\\\hline
0&0&2D/h\\
1&1/h^2&(R+D)/h\\
2&2/h^2&2R/h .
\end{array}
$$
They are strictly disjoint since $h\ge18$. The test need not be told which maker came first. The calculation only used the placement of the two actual inputs, so it also covers every legal order without assuming anything about how its offers were drawn.

**A cost in examples.** For fixed $q$ let $g>0$ be the smallest interval gap. Independent samples of the exterior give a sign average on each pair. For $v$ visible names, $O_q(\log(v/\delta))$ samples suffice for all averages to be within $g/3$ with probability at least $1-\delta$. Indeed a centered sign has exponential moment at most $\exp(t^2/2)$, by bounding the second derivative of its log moment by one (the tilted variance). Apply the exponential bound to both signs of the error, then sum over the pairs. No independence within one sample is assumed. The same estimate applies with the gap for [uniform whole assignments](physical/proof.md) for identifying the groups alone at eight.

Here is a matching lower bound for recovering even just the partition on arbitrarily renamed groups. Make a chain by always taking two names from the latest knot. Each predecessor keeps at least $q-2$ visible names, at least two. It is legal throughout. Fix mixed visible values at every knot so every total has to be odd, with the sum of the visible parities opposite to the number of knots. For $q=4$ the middle knots each keep exactly two visible letters so their mixed parity is fixed. Either end has at least four and permits either mixed parity. The hidden terms cancel and give a missing word. A single forgotten letter allows completion toward it along the chain. The all-zero physical assignment witnesses nonemptiness. This is the [paired control](../SOURCE-CHOICE-20261211-001/weightings.md).

Inside each visible group renaming its letters leaves the law invariant. For a sharper counting argument on $n$ makers, arbitrary renamings of the $v$ names give $v!/(n!\prod_i m_i!)$ or more different partitions, where $m_i$ are the visible group sizes. Each $m_i$ is bounded and $v=(q-2)n+4$. The logarithm of this number is $\Omega_q(v\log v)$ by bounding the sum of logarithms by integrals. A transcript of $k$ whole visible words can give at most $2^{kv}$ answers for any fixed internal random coins. Average over one representative per partition. The average success probability is at most that number of answers divided by the number of partitions, so fixed confidence costs $\Omega_q(\log v)$ samples.

For the dependence on $\delta$, exchange a visible name of the seed with one made by the next knot. Compare the two resulting laws with labels fixed. With constant positive chance these two letters agree in one sample. For successive choices just ask for both initial knots constant zero. For uniform full assignments at eight, the [backward one-letter bound](../SOURCE-CHOICE-20261211-001/weightings.md#a-bound-that-survives-uniform-weighting-at-a-distant-cutoff) gives a uniform positive probability to these same two rows, including the seed by conditioning the unrestricted continuation counts on a permitted row. On the event of equality in every sample each transcript has the very same probability under both histories. At least one error probability is at least half that event's probability. Thus $\Omega_q(\log(1/\delta))$ samples are necessary in the worst case as well. These lower bounds concern unrestricted renaming of the observed columns and target the visible grouping. They grant no method for recovering a completely hidden knot.
