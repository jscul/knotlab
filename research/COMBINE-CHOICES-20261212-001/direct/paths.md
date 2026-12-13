# Even a very late start and arbitrary pauses cannot protect growing groups forever

[Question](survival_question.md) · [Physical construction](proof.md) · [Check](../review/survival.md)

**Theorem.** Use either uniform eligible name then uniform partner, or uniform legal pair. At the creation of each continuing part, including each of its own updates, allow a specified reader of the past and present to list at most $A m^b$ candidate sets of its $m$ names, for fixed finite $A,b\ge0$. The reader may be a different function at every stage, specified before future draws. Each part may afterward split, and parts need not be serviced fairly.

Almost surely there is no single continuing line on which, for all sufficiently large $j$, a listed set of size $s_j\ge c j$ for a fixed $c>0$ remains together on that line with every member unspent from the chosen stage $j$ through the chosen stage $2j$. The chosen stages must advance by at least one birth on the line. They need not have bounded gaps. One may pick the stages, line and winning sets after seeing the entire run. The list supplied at any one creation cannot depend on later draws. The conclusion still holds if the number of candidates is bounded by a fixed polynomial in the number of earlier births on that line, as the proof shows.

## Counting the opportunities across all splits

By the [complete-menu result](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus), every part has at least two available names. Every two in it can meet. The missing words factor over parts. A birth in a part changes just that part, replacing it by one or more parts with combined size $m+4$. It cannot reunite earlier separated parts. Under each weighting, conditional on a current part being chosen for the next birth, the unordered pair inside it is uniform. This conditional statement holds at the next **global** draw, without conditioning on eventual service or success.

Represent only these successive replacements by a rooted tree, one child for each resulting part. An idle part stays at its existing node. At a node $u$ let $D(u)$ be the sum of $1/m$ over its **strict ancestors**, using the size just before each ancestral birth. This count depends only on past changes along the line. At depth $l$, since the ancestral sizes are at most $8+4i$ at depth $i$,
\[
 D(u)\ \ge\ \sum_{i=0}^{l-1}1/(8+4i)\ \ge\ \tfrac14\log((l+2)/2).
\]
In particular $D$ diverges on every line with infinitely many births. Here and below the logarithm is natural.

Give the root mass one. At each replacement allot its mass to the children in proportion to their sizes. This is a deterministic count, separate from the draw probabilities. Multiplication and cancellation give
\[
 w(u)=\frac{m(u)}8\prod_{\text{strict ancestors }v}
              (1+4/m(v))^{-1}\ \ge\ \frac{m(u)}8 e^{-4D(u)} .
\]
All nodes at a fixed depth have total mass at most one, even if some parts never act. For $D<r+1$ there are at most $2e^{4(r+1)}$ possible depths and at most $4e^{4(r+1)}$ nodes per depth. Also $m\le8e^{4(r+1)}$. Thus the total number of registrations at all nodes with $r\le D<r+1$ is at most $C_0 e^{C_1(r+1)}$, for finite constants depending on the listing bound. This bound holds for every outcome. A node does not acquire new opportunities merely because the rest of the system kept growing while it waited.

## Survival on a line that has not been chosen in advance

For a listed nonempty set of $s$ names, follow the unique descendant containing them all. Stop as a failure if any is spent or the set is split among children. A birth outside the current part neither harms the set nor increases its accumulated $D$. At a birth in that part the chance to avoid the set is at most $1-s/m\le e^{-s/m}$. Requiring it also to stay together only reduces this chance.

Until failure multiply the survival indicator by $\exp(s\,\Delta D)$, where $\Delta D$ is the increment since registration. At failure set this quantity to zero permanently. At a global draw its conditional expectation is no larger than its present value, including the possibility of acting outside the part. Starting at registration stop the multiplier when $\Delta D$ first reaches $x>0$ intact. Its expectation at each finite horizon is at most one by iteration. Taking increasing horizons shows that the conditional chance ever to reach $x$ intact is at most $e^{-sx}$. There is no factor for the number of future branches. Only one can keep all the names.

Choose $C>C_1+1$ and set $x=C(r+1)/s$. Apply this conditional bound to each registration as it occurs, using chronological order within the bin and zero contribution if the registration never occurs. The chance of even one excessive lifetime in bin $r$ is at most $C_0 e^{-(C-C_1)(r+1)}$. Summing from an arbitrarily late bin proves that almost surely all sufficiently late registrations satisfy
\[
  1+D_{\rm end}\ \le\ (1+D_{\rm start})(1+C/s)
\]
as long as their sets stay intact. This single event covers every retrospective choice from the lists. On a proposed succession $j,2j,4j,\ldots$ the product of the upper factors is at most $\exp(\sum_{i\ge0}C/(c\,2^i j))$, which is finite. This contradicts divergence of $D$. The same proof works whenever the reciprocals of the required sizes are summable along an unbounded succession of overlapping protected intervals.

## Application and limits

Register at the end of the two immediate deliveries from each public report $j$. A waiting $K_{d_{j,v}}$ occupies $4+4d_{j,v}\ge8j$ live names. The delayed use at occasion $2j+2$ still lies after the immediate deliveries of report $2j$ on occasion $2j+1$. In the direct construction the entire waiting set remains intact with the continuing calculation until that delayed use. It is not enough that an occasional six be usable somewhere. The same line has to carry the result.

For the literal scheduled births with arbitrary additional births between them, the [common-ancestry check](../review/survival.md) follows the successive reserve receipts to locate this one line. For unnamed replacements of ordinary groups the conclusion requires that the waiting group stay on the line carrying the calculation. A detached, idle part is covered by the [other first-name argument](dormant.md), not by counting births elsewhere toward its own lifetime.

There are two ways to list the relevant sets without predicting which line will continue.

- For actual physical doubles, take each of the at most $m/6$ intact terminal sixes in the part. Follow the two consumed inputs of its producing birth back whenever both came from a single earlier six. That six is unique. Try each possible length with $4+4d\le m$. In the earliest remaining four try each of the six ways to keep two names. In each later six keep the four not used by its outgoing double, and in the terminal six keep all six. Require all retained names still in this part. The other two of the earliest four need not already have been spent. Thus even an activation in an outside part does not require backdating a registration. This costs at most $m^2$ candidate sets per update. Half-completed or unrelated calculations elsewhere do not matter.
- For an intrinsic reading satisfying the [recognition hypotheses](identify.md), try each integral bound $L\le m$ in the parity removal test on this part. Take the whole factors of the result and register candidate supports of the required form. There are at most $m^2$ sets. This covers actual markers recognized without a supplied ancestry, including changes between valid matches.

Thus arbitrary pauses and unrelated births do not save an **intact** unbounded succession of this kind under either weighting. This says nothing against every fixed finite length under uniform first names. The theorem does not cover editing a waiting group and transferring its information to a replacement, survival of just six names in place of an unbounded group, or an observer who chooses arbitrary subsets after seeing the future. It does not prove that all random forms of accumulation fail.
