# The width of one minimally impossible word

**Standard statement.** A pin fixes the value of one original physical name. A word on a list of distinct names is *individually minimal* if it has no completion and erasing any one of its pins permits a completion. Write $M_n$ for the largest length of such a word in a legal history of $n\ge1$ knots, counting the seed. Use the [two-input law at six and eight](../instrument.md), with all odd words and both constant words allowed. The number of once-used names is $L_n=(r-4)n+4$.

**Nearest known result.** For a [full K1–K3 list](../extreme/proof.md), every word on each one-name omission extends. The [additional comparison](../extension.md) instead asks for the omissions of *one particular word*. The finite-component test for [a relation with pinned shared names](../../ODD-EXCEPTIONS-20261211-001/messages/proof.md#sufficiency-and-uniqueness) allows an internal name to belong to that word.

Over all legal histories at either arity,

$$
                     \max M_n=L_n+n-1.                         \tag{1}
$$

One order at each arity attains (1) at every size, with the pins chosen at the size observed. Every written knot is essential to each displayed obstruction. For the six-name law giving equal conditional chances to legal unordered pairs, almost surely

$$
    \liminf_{n\longrightarrow\infty}\frac{M_n-L_n}{n}\ \ge\ \frac14.
                                                                    \tag{2}
$$

The deterministic upper bound for this ratio is $(n-1)/n$. The coefficient $1/4$ below is the exact limiting proportion of outside plain quartets under this weighting. Bound (2) does not determine the limiting proportion for the widest word.

## Upper bound on all individual words

Take an individually minimal impossible word. Substitute its fixed letters and separate the knots into components joined by **unpinned** shared names. At least one component $S$ is impossible. Every pin belongs to a name incident to $S$, since erasing a pin elsewhere leaves its obstruction intact. There are at least $|S|-1$ unpinned internal names joining $S$.

For each holder $v$ outside $S$, the ordinary holders $S$ lie in a single component after $v$ is deleted from the full, unpinned physical incidence record. At most $r-2$ of its slots lead into that component by the [parity bound at a legal stage](../extreme/proof.md#charging-the-names-incident-to-omitted-holders). In particular $v$ has at least two slots on names disjoint from $S$. Such a name is unpinned and occurs at most twice. Counting these slots gives at least $n-|S|$ further distinct unpinned names. The two counts are disjoint. Among the $r+(n-1)(r-2)=L_n+2(n-1)$ original names, at least $n-1$ are therefore free. This proves the upper half of (1). It uses legality of the actual exterior word relation before imposing the proposed pins.

## A sharp construction with every knot essential

Number the ordinary holders $1,\ldots,n$ in birth order. Holder 2 takes two names from 1. For every $j\ge3$, holder $j$ takes one from $j-2$ and one from $j-1$. Each holder has at most four shared names at any prefix, so at least two names are still loose there. The last has at least four. To see legality, give every holder both a loose zero and a loose one. Choose the total loose parity opposite to $n$ by adjusting the last holder's mixed tuple. Both constant rows are then excluded everywhere. Summing odd equations counts each shared bit twice, a contradiction. The all-zero word is feasible. K2 on the loose list follows by leaving a spanning tree and one free loose name to fill, satisfying one knot at a time toward that name. Thus every proposed birth uses an actual permitted pair.

For $n\ge3$ leave unpinned each of the $n-2$ shared names between $j-2$ and $j$, $3\le j\le n$, and also the last name between $n-1$ and $n$. These $n-1$ names join all holders in a tree. In particular, the two incoming names at $n$ are unpinned. On deleting $n$ the remaining unpinned links join the odd indices below $n$ in one chain and the even indices below $n$ in another. Both are nonempty, and either may consist of a single holder. Every other shared name joins these two classes, including both names between 1 and 2. Pin exactly one of these other shared names to one and the rest to zero. At each holder below $n$ pin the loose letters to a word of weight one. At $n$ pin them all to zero.

All holders below $n$ must be odd because their loose pins are mixed. The total loose weight $n-1$ prevents an all-odd completion, so holder $n$ must take its all-zero word. In each remaining chain the loose bit of weight one at each holder already contributes its required odd parity. The fixed shared names between the two chains contribute an odd total in each. The only links to $n$ are now zero. The equations in each chain are inconsistent.

* Erase any loose pin and change its value. The total loose parity now agrees with $n$. Assign the unpinned tree links to make every holder odd. Existence follows by satisfying the equations up the tree, with the final equation given by the total parity. The pinned internal links, counted twice, give no further condition.
* Erase any fixed shared pin and change its value. The pinned links between the chains now have even total on each side. With the two inputs at $n$ zero and all its loose bits zero, take its constant row. On each remaining chain satisfy the odd equations on its unpinned links. This works also on a one-holder chain, where the parity condition itself supplies the sole equation.

There are two initial cases. At $n=1$ pin a nonconstant even word, for example of weight two. Flipping any one bit gives an allowed odd word. At $n=2$ keep **one** of the two parallel names free, pin the other to one, use a mixed loose word of weight one at holder 1, and pin all loose bits to zero at holder 2. The first holder requires the free bit one and the second requires it zero. Flipping any loose pin permits an all-odd completion. On freeing the pinned shared bit set both shared bits to zero, giving the first holder an odd word and the second its constant zero word. In the empty record there is a single empty assignment and no impossible word. A seed with no previous holder has no lower stage bearing an earlier impossible word.

As a finite check, enumerate the $2^{n-1}$ assignments to the unpinned names and test each holder directly for odd weight, weight zero or weight $r$. At both arities and every $1\le n\le8$, the announced word had the stated length and no completion. Flipping each of its pins in turn gave a completion in every case. The two-holder pilot took less than 0.001 seconds, and the check over both arities took less than 0.02 seconds with a 192 MiB address-space cap.

At every nonempty size this fixes all but $n-1$ names, proving (1). Deleting any single written knot also frees the entire pin list when interpreted on the same physical names. After deletion each remaining component of the unpinned tree has an unpinned name formerly shared with that holder. Any prescription of the pins extends by K2 toward those newly free names. There is no component left to fill when the deleted holder was the seed alone.

At $n\ge2$ the pin list in this construction contains the entire once-used list plus a shared name. It consequently fails K2: after erasing that shared name, the measured list still contains the originally constrained once-used list. Individual minimality concerned the particular values just given. Nevertheless, the requirement that **every written knot matter** also holds here. This differs from the corresponding criterion for complete K1–K3 projections.

Every older projected relation and all its one-name omissions persist after future births, since each old assignment extends by choosing a permitted fresh tuple. The new exterior therefore beats every earlier individually minimal word precisely when $L_{n+1}>M_n$. The first possible equality occurs at birth four for six names (width 12) or birth six for eight (width 28). An older word can first strictly exceed the new exterior one birth later, at birth five or seven respectively. Strict comparison with all earlier K1–K3 lists has the [different first equalities](../extreme/proof.md#earlier-readings-and-essential-holders) at births five and seven.

## Making one additional pin at each selected untouched holder

Use either arity and any fixed legal prefix. Select any collection of nonseed holders whose $r-2$ fresh names are all still loose. Suppose there is a missing word on the current exterior whose fresh word at each selected holder is nonconstant and even. At six this means weight two. Let $b$ be the number selected. We will produce an individually minimal word of length $L_n+b$.

Remove these $b$ holders temporarily. Their inputs become available names again. No selected holder supplied an input of another written knot, so the retained core contains the seed and remains connected by the birth order. The pairs of restored inputs are disjoint. Call the other loose core names $R$. On $R$ retain the values of the chosen missing word. At each removed holder its nonconstant even fresh word excludes both constants and permits exactly the two mixed input orientations. Hence **every** word on the core exterior with the prescribed $R$ and mixed values on all restored pairs is impossible. A core completion would extend through all removed holders using those very fresh words. The core enjoys K2 on its full exterior by the connected spanning-tree argument.

Choose one mixed orientation $(1,0)$ on each restored pair, designating which name is first. This gives a single missing core word $w$. For the original history pin $R$ according to $w$. At each selected holder pin its first input to one and all its fresh names to zero, leaving its second input free. Its only allowed input is now $(1,0)$. The resulting word again forces $w$ and cannot extend. It measures every original loose name plus one shared pin per selected holder. Each omission can be checked directly:

* Erase a pin in $R$. Complete the core by K2 with all the other letters of $w$ fixed. All reattached holders retain their mixed inputs.
* Erase the first input pin at one holder. Change that core input to zero, keeping the other at zero. Since $w$ is missing and core K2 allows a completion when this one position is free, its only other binary value admits a completion. Attach the selected holder on its constant zero row.
* Erase one fresh zero pin. Put a one there and change the unpinned second input of this holder from zero to one. The same one-position core argument completes the resulting core word. The reattached holder has input $(1,1)$ and exactly one fresh one, so is odd.

The other selected holders always use their old $(1,0)$ with all fresh bits zero. The unpinned links still connect all original knots: all core links are free and each reattached holder has its second input free. Deleting any one written knot therefore frees the whole fixed list by K2, using one of its former free links in each remaining component. If $b>0$, erasing just an extra pin still leaves the actual constrained once-used list as a subset, so this larger pin list fails K2.

## How many such quartets are present under uniform pairs?

The [six-name classification](../../SIX-CHOICES-20261211-001/proof/proof.md#the-missing-words-and-the-menu) describes the missing words as follows. One continuing family has exactly one exceptional set. Outside it, each plain pair or quartet has exactly half its letters one. Each other outside set consists of two odd groups, each of size one or three. A pair menu is complete on the whole continuing family and complete separately on each outside set. Available names from a physical maker remain one plain set or one odd group. Thus every outside plain quartet except possibly a four-name remainder of the seed is the full four fresh names of a single untouched nonseed holder. **Any** missing word has weight two there. If $X_n$ is the number of such outside plain quartets including any seed remainder, the preceding construction gives $M_n-L_n\ge X_n-1$ at every size.

Let $Y_n$ count outside plain pairs and $K_n$ count draws in the continuing family up to size $n$. Under equal conditional chances for the legal unordered pairs, the [physical draw bound](../../SIX-CHOICES-20261211-001/probability/proof.md#returning-to-a-bounded-family-and-counting-in-physical-time) gives $K_n=O(\log n)$ almost surely. The family starts at six names and gains at most two in any family draw. A new set of two odd groups can be created only by a draw in the family. In such a set each of its triples can be shortened only once and a draw across its two halves dissolves it. Hence by size $n$ there have been at most $3K_n$ draws on outside sets of odd groups. The total number of names currently in such sets is at most $6K_n$. The total number of names in the continuing family is at most $6+2K_n$.

Let $Q_n$ be the current number of legal pairs. Write $O_\omega$ for an eventually bounded ratio on almost every drawn history. Counting names and offers separately gives

$$
     2X_n+Y_n=n+O_\omega(\log n),\qquad
     Q_n=6X_n+Y_n+O_\omega((\log n)^2).
$$

In the first count the once-used list has length $2n+4$. In the second count the continuing family contributes a quadratic term in its size, and each outside set of odd groups contributes at most fifteen offers. In particular the conditional probability of a draw on an outside plain pair is

$$
    p_n=\frac{Y_n}{Q_n}
        = h(X_n/n)+o(1),\qquad
    h(z)=\frac{1-2z}{1+4z},                                    \tag{3}
$$

almost surely. The denominator is of order at least $n$.

On a draw from a plain outside pair, that pair is replaced by an ordinary outside quartet and $X$ increases by one. A draw from a plain outside quartet replaces it by a plain pair and a new plain quartet, leaving $X$ fixed. At all other draws there is no loss of an existing outside plain quartet. The cumulative number added on these other draws is $O(1+K_n)$. Indeed newly born quartets on these draws have makers from the continuing-family draws or from the at most $3K_n$ outside draws on groups of odd sizes. Quartets transferred to the outside by a family reset can be charged once to their distinct makers. Each such maker was born in the family or is the seed, because outside sets never rejoin the family. This cumulative bound allows a single reset to release many groups.

For the indicator $I_n$ of a plain-pair draw at the next birth, $\sum_{t<n}(I_t-p_t)=o(n)$ almost surely. Its centered increments have conditional mean zero and absolute value at most one, so the variance of the sum is at most $n$. Chebyshev's inequality along $n=j^2$ has summable exceptional probabilities for any fixed relative error. The intervening at most $2j+1$ increments give the conclusion for all $n$. Using the cumulative bound and (3) therefore gives

$$
          X_n=\sum_{t=1}^{n-1}h(X_t/t)+o(n)
$$

almost surely. Put $z_n=n^{-1}\sum_{t<n}h(X_t/t)$. Then $z_n=X_n/n+o(1)$, and

$$
        z_{n+1}-z_n=\frac{h(z_n)-z_n+o(1)}{n+1}.
$$

The variables $X_n/n$ lie between zero and $1/2+1/n$, so $h$ is uniformly continuous on a neighborhood of their limiting range. There is exactly one root of $h(z)=z$ there, at $1/4$. The drift $h(z)-z$ is strictly decreasing. Outside any fixed interval about $1/4$ the drift points inward with magnitude bounded below, while individual increments tend to zero. If $z_n$ stayed on one side outside the interval forever, summing the inward increments would contradict the divergence of $\sum1/n$. After entering it at a sufficiently large size, any excursion beyond it is bounded by one increment before the drift points back. Thus $X_n/n\to1/4$ almost surely. Together with the simultaneous pin construction this proves (2), at all sufficiently late sizes on the same history.
