# Complete replacement under unrestricted draws

**Standard statement.** Start at the eight-name seed. A complete replacement of an actual fresh six spends all its names in three births, each using two of that six. Its children are the three sixes those births produce. Under either uniform eligible first name followed by uniform partner, or uniform legal unordered pair, there is almost surely no infinite line of complete replacements in which the chosen child is still untouched when its parent finishes. This covers choosing any of the three children after seeing the entire history. Arbitrary other births and arbitrarily long finite gaps are allowed. Even if replacements of successive generations overlap, there is almost surely no actual six whose **entire** descendant family keeps replacing all three children indefinitely.

Under uniform pairs, there are almost surely only finitely many individual sixes in the whole history that receive even two internal doubles. Under uniform first names, every finite number of full replacement generations occurs infinitely often in separate attempts. [Finite occurrences and the stronger uniform-pair exclusion](occurrences.md)

For the growing senders there is a further obstruction even to *one* pass through a long sequence of old fours. After $b$ consecutive residual fours are registered, the conditional probability that the first touch of every one uses two names from that same four is at most $1/\binom{b}{\lfloor b/2\rfloor}$ under either weighting. Previously touched groups can be changed in any way. At the indexed delayed reports this rules out indefinitely many successes on a single fixed producer and slot prescription even when the binary input word is selected retrospectively. [Interrupted replacements in a growing sender](intervals.md)

**Nearest known result.** Earlier bounds addressed intact large sets that wait on one ancestry and successive doubles in actual output sixes. Complete replacement instead permits every old name to be spent. The physical law allows the specified arbitrarily long replacements. The statements here are about two added draw rules. [Earlier survival tests](../../COMBINE-CHOICES-20261212-001/direct/survival_question.md) · [Physical turnover](../replacement/proof.md)

## A bound at one intact six

Every missing relation is a product on its complete permission components. All names are eligible. Components cannot rejoin, and the children of a birth in a component of size $m$ have total size $m+4$. Conditional on a component acting at the next global draw, its unordered pair is uniform inside it under **either** weighting. Every component has even size. Its projected missing relation has fixed parity and is nonempty, and complementation of all letters preserves the missing relation. An odd-size component would reverse its fixed parity. These facts concern the current physical state. None assumes that a given component eventually acts. [Complete menus](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

At any observed cut where all six names of a fresh group $Q$ are still live, its missing predicate is $M(Q)H(p(Q),z)$ for some exterior condition $H$. It has that form at birth. Each subsequent operation avoiding the six checks both old orientations at the same $Q$, preserving this form. Thus all six remain in a common component. At the first draw touching any of them, let $z_0$ count the other names of that component immediately before the draw. The fraction of touching pairs that use two of $Q$ is

$$
   \frac{15}{15+6z_0}=\frac{5}{5+2z_0}.
$$

Spending a name of the six with an outsider ends the attempt. After an internal use call the old four $R$ and the fresh six $U$. Their exact constraints are $M(U)$ and $M(R)\lor p(U)=0$ with the old exterior condition evaluated at $1+p(R)+p(U)$. If every group is mixed, all assignments with the same combined parity are interchangeable. Until either $R$ or $U$ is touched this last assertion continues to hold at every supporting exterior, since further two-orientation tests on other names preserve it. Any supporting assignment can be made mixed on $R$ at its same parity. Thus the ten names remain in a single complete component throughout that wait.

At a step touching these ten in a component with $z'$ other names, $24+4z'$ of its $45+10z'$ possible touching pairs use a name of $R$ with a name outside $R$. Such a use defeats complete replacement. Its share is at least $2/5$. At each global draw the bound holds conditional on that draw touching the ten. Summing over histories with no earlier touch gives probability at most $3/5$ for eventual success after the first internal use. No touch at all cannot finish the replacement.

The following refinements give a uniform upper bound **strictly below one third**.

- If $z_0=0$, $Q$ is its whole component. Its first double makes the ten-name component above. At its next local draw the six pairs within $R$ can all be counted as possible successes. The 24 crossing pairs fail. The 15 internal pairs of $U$ leave four names of $U$ and six new ones alongside $R$. These fourteen form one component. With all three groups mixed, every assignment at the prescribed total is supported, so all pairs may act. At the next draw there at least $4\cdot10=40$ of the 91 pairs spoil $R$. The upper bound in this case is therefore
  \[
                    p_*=\frac6{45}+\frac{15}{45}\frac{51}{91}
                         =\frac{437}{1365}<\frac13 .
  \]
- If $z_0=2$, the initial touching pair is internal with share $5/9$. Immediately afterward the component containing $R,U$ has ten or twelve names. At its *next local draw* the failure share is at least $\min(24/45,32/66)=32/66$. Any preceding birth in another component leaves these counts unchanged. The complete success share is at most $(5/9)(17/33)<p_*$.
- If $z_0\ge4$, the first internal share is at most $5/13$. Together with the bound $3/5$ after that internal use this gives at most $3/13<p_*$. Even component size exhausts the cases.

These are bounds at every possible next global draw that touches the old six, using the information available just before it. Summing them over the disjoint first-touch events, with zero success if no touch ever occurs, gives $\Pr(\text{complete replacement}\mid\text{given intact }Q)\le p_*$ at any finite stopping stage. The proof does not condition a local sequence on being served in the future.

## Choosing a child after seeing what happens

Completion of one parent, if it happens, is witnessed at the birth spending its last two names. For the question about an untouched chosen child, at this stopping stage there are at most three eligible children. Each child's six original names must still be present. Apply the preceding bound there, under the actual history through the parent's completion. A union over those children followed by induction shows that a given intact six starts a length-$h$ line of successive complete replacements with chance at most

$$
                          p_*(3p_*)^{h-1}.
$$

The bound tends to zero. It covers an arbitrary later choice among the eligible children at each step. A countable union over every actual birth covers a starting six chosen after seeing the whole history. It even suffices that the selected next child is untouched at the parent's completion. Other children may already have acted and other names may be used during each wait.

For an entire family that must keep replacing **all** its children, one can remove the restriction on overlap. Follow the child born by its parent's last double. This child is intact at that stopping stage. An infinite full family would require it too to finish and then require its own last child to finish. The conditional probability of $h$ such completions is at most $p_*^h$. Countable union again covers all actual origins. If just one child is to be selected and its own replacement has already begun before the parent finishes, that child's unfinished state need not have the intact-six success bound. The [two stopping-time estimates](overlap.md) below cover that more general single-line question under both weightings. The global two-hit count answers it under uniform pairs. [Counting the actual producers](occurrences.md)
