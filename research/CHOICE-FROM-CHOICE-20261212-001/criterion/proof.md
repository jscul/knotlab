**Standard statement.** After either first choice in the earlier-cross preparation, each of the next two births is possible and taking either rules out the other. Postponing the same first choice lets both next births occur in either order. The postponed first birth is then refused. At the stage where all three are available, every proper subset can be taken in every order. The full set can be taken in the earlier-double preparation. Moving the first choice past the thirteen preparatory births gives the same full relation when that choice is taken in both histories. [Frozen test](../instrument.md)

**Nearest known result.** The [preceding competition](../../FIXED-PARENTS-20261212-001/criterion/proof.md#how-outside-writes-can-erase-the-difference) gave the two incompatible first births. The [four-write test](../../LOSS-DEPENDENCE-20261212-001/criterion/proof.md#what-the-last-four-births-test) gave their parity requirement. Here the intact second output on the unchosen side supplies a second such comparison, with the same later inputs whether the first choice is taken or withheld.

## Two local calculations

Write $p(H)$ for the parity of a group and $M(H)$ when its letters include both values. On an intact six $Q$, at any complete exterior supporting missing words the table consists of all mixed words of one parity $q$. At the start $Q=39$–$44$ the earlier-cross preparation admits only $q=0$. The earlier-double preparation has exteriors of both parities. All constructions below work at each fixed original exterior of the stated parity. [Starting tables](../../MEETINGS-AND-RETURNS-20261212-001/partners/proof.md#a-distinction-on-two-new-sixes)

After the five prescribed births, let $b,c,d,e$ be the parities of their outputs $B,C,D,E$, and $r$ the parity of the two surviving $A$ letters. All four outputs must be mixed. The remaining conditions are

$$
 r+b+c+d+e=q+1,\qquad
 r=1\ \text{or}\ c=0\ \text{or}\ e=0,\qquad
 q=1\ \text{or}\ b=0\ \text{or}\ d=0,
$$

where the sum is modulo two. This is the [exact double-order table](../../FIXED-PARENTS-20261212-001/criterion/proof.md#the-exact-lists-after-both-births). Thus $B,D$ can have exactly the parities satisfying $bd\le q$, using ordinary multiplication and order on bits in this inequality. For sufficiency take the surviving pair opposite, $c=0$ and $e=q+b+d$ modulo two. At that exterior every mixed $B,D$ word of those respective parities works, in every combination. This statement is symmetric between the two sides.

On either such side let $t$ be its entrance parity. After its four preparatory births call the outputs $P,S,T,W$ in the registered order. Precisely $S,T,W$ must be mixed, with the additional requirements

$$
 M(L)\ \text{or}\ p(T)=0,\qquad t=1\ \text{or}\ p(S)=0,\qquad
 j+p(L)+p(S)+p(T)+p(W)=t.
$$

Here $j$ is the sixth letter of the side and $L$ the three surviving letters of $P$. This is the [four-write table](../../LOSS-DEPENDENCE-20261212-001/criterion/proof.md#what-the-last-four-births-test). It gives two different facts needed in the comparison.

- The further trial on the first names of $S,T$ succeeds precisely on an odd entrance. On an even entrance it would have to flip $p(S)$ away from zero. On an odd entrance keep $L$ mixed and keep the other five letters in each of $S,T$ mixed. The two selected letters can flip together at a fixed sum. Taking the actual trial therefore leaves a nonempty descendant table precisely for $t=1$.
- If the trial is withheld, $S$ stays wholly available. Every parity $q'\le t$ is attained on it. Choose $L$ mixed, $T,W$ mixed even and set $j$ for the required total. At that same setting **every** mixed word on $S$ of parity $q'$ works. Since no name of $S$ was spent, all further internal writes can start from exactly that mixed parity slice.

These calculations compose on disjoint groups. Fix their entrance parities and the remaining old letters. The two-completion tests on one part use only its own inputs and fresh letters. In a later word, the part's total parity plus the number of writes made within it recovers its entrance parity modulo two. In particular different backwards orientations for a single new word cannot use different entrance parities to complete a trial. Nonempty terminal slices yield legal prefixes by pulling back the two required completions at each birth. Fixed total missing parity supplies K2 and the all-zero physical assignment supplies K3. An empty full missing list means the attempted birth fails K1. [Physical test](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

## Both directions of the matched test

First the two proposed births are individually possible at either original parity. Each requires odd entrance on its own side, and taking both would require $b=d=1$. They therefore exclude one another at $q=0$ and coexist at $q=1$. On the original names their input pairs are $(81,87)$ and $(105,111)$.

Call either one $X$. Write $a$ for its side's parity, $h$ for the other side's parity and $q'$ for the parity of the other side's intact group $S$. Let $x=1$ request the actual birth $X$ and $x=0$ leave it open. A zero request imposes no parity condition. The exact condition for the selected request and an outgoing parity is

$$
                              xq'\le q. \tag{1}
$$

Indeed $X$ if taken requires $a=1$, the other side supplies $q'\le h$, and $ah\le q$. Conversely assign $a=x$ and $h=q'$. The first five writes admit all the required mixed words simultaneously, and the two four-write calculations give the requested trial and every mixed word of the prescribed parity on the untouched $S$. In particular, at even entrance taking either choice forces this $S$ even at every supporting exterior and leaves it with all mixed even words at each such exterior. Withholding $X$ also permits odd $S$. The thirteen later births use this very group and descendants of its names. They consume its first letter, which is one input of the *old unchosen trial*. That old alternative cannot subsequently be retested on its original inputs. The postponed $X$ uses the other side, whose two trial inputs remain available.

On this $S$, prepare the next pair of trials $Y,Z$. If their request bits are $y,z$, their exact joint condition is $yz\le q'$ by the same two local calculations. Eliminating $q'$ using (1) now gives the full delayed test

$$
                              xyz\le q. \tag{2}
$$

Necessity follows by following any three requests all equal to one. For sufficiency take $q'=yz$, then take the entrance parities of the two new sides to be $y,z$. Every required slice has a simultaneous completion. All thirteen preparatory births on $S$ work even when none of the trials is requested.

At $q=0$, in each of $XYZ,XZY,YXZ,YZX,ZXY,ZYX$ the first two writes are legal and the third is refused. Every input of the refused write is still available. Taking $X$ before the second preparation makes $Y,Z$ incompatible. Withholding $X$ lets $Y,Z$ occur together, after which $X$ fails. Either choice of the original side gives exactly these outcomes. At $q=1$ the three writes succeed in all six orders. This last slice supplies the result for the unpinned earlier-double preparation, even though its originally even exterior settings retain the even answer.

The named full relation also agrees when moving a *taken* $X$ from before to after the thirteen preparations. For two births on disjoint input pairs that use neither one's outputs, undoing both requires their two mixed outputs and all four combinations of the two backwards orientations at the same other letters. The order of the two tests does not affect that full table. Since $X$ uses no input or output of the thirteen preparations, it can be moved past each birth in turn. Identify fresh letters by their producing birth and their position, keeping all old names fixed. The same argument applies to any reorder of a jointly legal subset at the delayed stage. When $X$ is withheld altogether, its inputs remain available and its output has not been created.

The three offers need not share a witnessing missing word. In fact at $q=0$ there is **no** missing word whose individual flips on each of the three pairs are all missing. Such a word would already give odd entrance on each of the three tested sides, since a flip within a side preserves its entrance parity. It would require $a=1$, both new sides odd, hence $q'=h=1$, contrary to $ah\le0$. Witnesses can agree on all letters outside the six test inputs while taking different words on those inputs. The deferred test concerns joint permission for actual births, which requires all of the corresponding backwards orientations together.

## Corollary for any fixed finite route

Start with an intact even-only six having the mixed-slice property. At each round prepare the two trials, take either one and follow $S$ on its opposite side. By (1) that $S$ is again intact and even-only with the same mixed-slice property. To use the sibling’s first two names, give them opposite letters and put one more 1 among its other four names. Swapping the two opposite letters gives the second mixed even witness at the same exterior. Thus the next prescribed first pair is offered even though the earlier meeting with a name from $T$ was refused. The local tables supply the remaining twelve births on either route. Thus any prescribed number of such decisions can be made successively. Choosing a side at each stage does not require knowing future choices.

More strongly, fix an itinerary of $m$ earlier choices of side. Withhold their selected trials $X_1,\ldots,X_m$ if desired, prepare all the indicated next groups on the respective *opposite* sides, and reach the two terminal trials $Y,Z$. All $m+2$ input pairs are disjoint, and every postponed input survives the later preparations. Write $x_i$ for the request to take $X_i$. If $q_1$ is the initial source parity, their exact joint condition is

$$
                        \left(\prod_{i=1}^{m}x_i\right)yz\le q_1. \tag{3}
$$

To see this, at each earlier round impose $x_i q_{i+1}\le q_i$, and at the terminal round impose $yz\le q_{m+1}$. All ones force $q_1=1$. Conversely for $m\ge1$ choose $q_{m+1}=yz$ and successively $q_i=x_iq_{i+1}$ for $i=m,\ldots,2$. Then (3) is exactly what the first round requires. Each chosen transfer admits every mixed word of the outgoing parity, so the witnesses extend through the whole finite list. For $m=0$ the terminal two-trial calculation applies directly.

At even entrance **any proper subset of these $m+2$ named trials is jointly legal in any order once prepared**. Withholding even one earlier choice lets all the other chosen trials and both terminal trials succeed. Attempting the withheld trial last then fails. Thus every earlier decision on this fixed route is individually necessary for the incompatibility of the two terminal offers when the other earlier decisions are kept. At odd entrance even the full set is possible. This consequence counts the selected earlier trials and the two terminal ones. Following an opposite $S$ has physically spent an input of each earlier *unchosen* alternative.

## One setting for all proper subsets on the fixed route

The finite-route corollary also holds at one assignment of every available name outside the $2k$ proposed inputs, where $k=m+2$. Defer all $k$ trials. Fix an original exterior admitting the chosen $q_1$. At each five-birth preparation set the surviving $A$ pair opposite, $C$ mixed even and $E$ mixed odd. Now the two side parities obey $b+d=q_i+1$ modulo two. When $q_i=0$ they are opposite, and when $q_i=1$ they coincide. Both possibilities in each case pass the remaining tests.

At each four-birth preparation set $j=0$, $L$ mixed even and $W$ mixed even. On the side followed to the next round also fix $T$ mixed even. The four-write table then gives $q_{i+1}=h$, the entrance parity of that side, and imposes exactly mixing and that parity on its intact $S$. On each of the $k$ sides with a deferred trial, fix the last five names of each of $S,T$ mixed even. The two unfixed first letters form its trial pair. Its admissible words are $00$ at side parity zero, and $01,10$ at side parity one. Indeed their sum is the side parity and the first letter must be zero on the even side. These prescriptions use disjoint names and account for every other available letter.

Let $a_i$ be one for a mixed trial pair and zero for $00$. At each earlier round $q_{i+1}=q_i+1+a_i$ modulo two. The last two $a$ values sum to $q_{m+1}+1$. Eliminating the intermediate parities shows that the number of $00$ pairs is odd for $q_1=0$ and even for $q_1=1$. Conversely every such word supplies the indicated intermediate parities and satisfies every original table. This describes the **entire** missing list at the common setting. Of the $3^k$ words on $00,01,10$, the count with an even number of $00$ pairs exceeds the odd count by $(2-1)^k=1$. The even entrance therefore has $(3^k-1)/2$ words and the odd entrance $(3^k+1)/2$, giving 13 and 14 for the registered three trials. The internal fixed letters can be identical across the two counts. Their original exterior must support the entrance parity being tested.

For a proper subset at even entrance, put $00$ on one omitted pair and allow either mixed orientation independently on every other pair. At odd entrance all pairs may be independently mixed. Giving every requested output a mixed even word requires exactly its two opposite input orientations. All those completions occur at the single exterior just constructed. At even entrance the omitted $00$ pair is the one whose individual flip cannot work at these particular words. Changing which pair is omitted changes the witnessing words while keeping the exterior fixed.

The matched histories establish that taking one offer can make two later offers mutually exclusive. The same histories also realize those two later offers first and exclude the earlier one last. The choices do not have a required chronological order once their inputs have been prepared. The construction supplies the initial six, the ordered pairs for each of the thirteen births, the choice of side and the rule to continue on its opposite $S$. Equation (3) concerns these prescribed routes and actual shared names. It gives no weighting or selection rule for unconstrained growth.
