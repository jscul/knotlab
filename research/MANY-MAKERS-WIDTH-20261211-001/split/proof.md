# Separating the makers of equal-sized groups

**Standard statement.** At size $n$, choose from the observed past $m$ groups of the same size in one tracked collection for the eight-name law. Mark their $m$ distinct physical makers. A balanced coloring of the holders puts between $m/3$ and $2m/3$ marks in each color. Its cost counts all physical names shared between different colors, with parallel names counted separately. For absolute constants $\epsilon,c,C>0$, under the [uniform eligible first name, then uniform partner](../instrument.md),

$$
 \Pr\bigl(\text{some balanced coloring at size }2n
       \text{ costs at most }\epsilon m\mid\text{the history at }n\bigr)
 \ \le C e^{-cm}.
$$

The unmarked holders, old and new, are free to take either color. The lower bound at size $2n$ persists at every later size for the same marked makers. Conversely, putting just $\lceil m/3\rceil$ marked makers in one color costs at most $8\lceil m/3\rceil$ for $m\ge2$, even on a longer history. Thus this separation has order $m$ on the stated event.

**Nearest known result.** The [weighted support argument for a refutation](../../RANDOM-WIDTH-20261211-001/count/proof.md#one-proof-splits-any-induced-subset) charges every shared name crossing from a physical subcollection balanced on prescribed marks. The full physical cut used here includes links to later unmarked holders. The new estimate uses exchange of equally sized groups in the [mixed-group identities](../../EIGHT-MAKERS-20261211-001/proof/identities.md#groups-that-can-still-meet-one-another). It does not assume an equal probability for physical pairs.

## Which exchanges the old reading permits

Number the holders by birth, with the seed at size one. A nonseed birth consumes two distinct available names and introduces six fresh ones. Let the selected groups be $G_1,\ldots,G_m$, each of size $s\in\{3,4,5,6\}$. The missing words on the current available list have the form

$$
\bigwedge_{i=1}^m M(G_i)\quad\land\quad
B\left(z,p\left(\bigcup_i G_i\right)\right),
$$

where $M$ requires both letters, $p$ is parity and $z$ denotes all remaining names. The predicate $B$ may include other groups, other factors and their restrictions. This form follows by retaining just the selected groups in the tracked collection and absorbing everything else into the arbitrary predicate. The groups used here are the residual names of individual physical makers. A fresh six starts together, shortening retains a subset at its original maker, and an internal use that abandons a group cannot create another group at that same maker. In the [restart with a retained remainder](../../EIGHT-MAKERS-20261211-001/proof/identities.md#a-start-from-an-arbitrary-factor), the remainder likewise belongs to its original maker, distinct from the maker of the fresh six. No two simultaneously marked groups come from the same holder.

The displayed reading is unchanged by permuting entire selected groups, with their $s$ positions put in any fixed correspondence. The menus and updates depend solely on this reading and the identities of the chosen inputs. Concretely, a resulting word is missing exactly when its fresh six is mixed and both old input rows of the required parity were missing. Consequently all future moves commute with a renaming of the old available names, fixing every fresh name at its own chronological birth. This is a symmetry of the available-word relation. Old makers can have different physical histories.

Give the selected names temporary group labels and slot numbers, leaving every other available name unchanged. Starting from this labeled reading, generate $n$ further births, recording both input names and the six canonical fresh names at each one. Independently choose a uniform permutation assigning the $m$ temporary groups to the $m$ original marked makers, taking the corresponding slot at its maker. Keep the actual old history. Replacing temporary names at their later uses by this assignment gives exactly the conditional law of the physical history from $n$ to $2n$. Indeed this holds for *each fixed* permutation by the symmetry and the equivariance of the two draws, so it holds when the permutation is left independent of the recorded temporary-name history. In particular, that record need not disclose whether a temporary name and another old input came from the same physical maker.

## Enough distinct groups are used

A selected group is new to the record until one of its names is used after size $n$. At each stage the untouched groups have the same displayed form, with an updated predicate on the other names and their combined parity. To see this, move each group that is about to be touched into the other names, adding its individual parity into the old predicate and retaining its mixed-word requirement there. Both input rows in the update now concern only these other names. The untouched groups can affect the new predicate only through their combined parity.

In particular, all pairs among the names of the untouched groups are offered. For two different groups choose mixed remainders after removing one selected letter from each. Their sizes are at least two. Given any attainable value of the combined parity and the fixed other variables, the two selected bits can achieve this parity, and flipping both preserves it. Within one group choose the two selected bits opposite and use one of the remaining places to fit its parity. These give the required two old missing words. Thus the eligible-name count for the untouched groups and their possible partners is valid after arbitrarily many intervening draws elsewhere.

Take $k=\lfloor m/16\rfloor$. Until $k$ distinct groups have appeared, a first name in an untouched group has conditional probability at least $s(m-k)/(8n+4)\ge m/(8n)$. There are $4t+4$ available names at size $t\le2n$. Drawing any such first name reveals a new group. Record a success for a birth hitting an untouched group, and count ones after $k$ groups have appeared. For each indicator $X$ until the end of the $n$ draws,

$$
\mathbb E(e^{-X}\mid\text{past})\le
 1-(1-e^{-1})m/(8n).
$$

Failure to reach $k$ groups implies fewer than $k$ successes. Multiplying the bounds and applying Markov's inequality shows that this failure has probability at most $\exp(k-(1-e^{-1})m/8)$.

A birth using a single previously untouched group for **both** inputs will require separate treatment. With $u$ untouched groups, its probability is at most $1/u$ times the probability of any birth touching an untouched group. It requires the first name to be among their names, where at most $s-1$ of at least $su-1$ partners are in that same group. The first name outside them can still give a touch but cannot give this double use. Until the next touch, summing the two chances over histories without an intervening touch gives the same $1/u$ bound on the probability of a double use at that next touch, including when the observation ends first.

Stop counting these double uses when the first $k$ distinct groups have been revealed, or at the end of the interval. There are at most $k$ births making a first reveal up to this stop, and each successive such opportunity has conditional double-use probability at most $2/m$. The union bound over choices of $\lceil k/4\rceil$ opportunities gives

$$
\Pr(\text{at least }\lceil k/4\rceil\text{ such double uses})
 \le 2^k(2/m)^{\lceil k/4\rceil}.
$$

This estimate allows a birth making two distinct first reveals. The two bounds prove that, except with probability $Ce^{-cm}$, the temporary-name record reaches the required $k$ and has at most $k/4$ same-new-group doubles before then. Fix any such record. The group permutation is still independent and uniform.

## Recording a coloring with few crossing names

There are at most $sm\le6m$ consumed temporary names in the whole interval, since every initially available name can be used only once more. Call each of their physical uses a temporary link. Its later holder is specified in the record and its earlier holder is the marked maker yet to be assigned to its group.

Choose a spanning tree of the connected old history with an old root, using only the past. At each future holder that has a nontemporary input, retain one link to such an input's maker, breaking ties by a fixed rule. That maker is identified by the unchanged old name or the recorded earlier birth of a fresh name. At a birth with two temporary inputs retain neither link for this step. These choices form a forest independent of the group permutation. The component roots are the old root and the births with two temporary inputs. Following retained links from any future nonroot moves strictly earlier until reaching its root.

Retain as distinguished vertices in the forest all $m$ old marked makers, the old root, and every future holder receiving a temporary link. All component roots are included. There are at most $m+1+sm$ distinguished vertices. In each component take their minimal connecting subtree and suppress its undistinguished vertices of degree two. Each remaining undistinguished vertex has degree at least three, so the total number of resulting segments is at most twice the number of distinguished vertices. Their represented paths use disjoint physical links, regardless of the original forest's size.

For an actual balanced coloring of cost at most $w$, record the old root color and the following subset of positions.

- Record each compressed segment whose end colors differ. Each costs at least one crossing on its own path.
- Record every temporary link whose two end colors differ. These are physically distinct names, disjoint from the retained forest links.

The subset has size at most $w$ in a fixed list of at most $22m$ positions for $m\ge1$. All coloring information used below is contained in this subset, the old root color and the revealed makers. In particular we need no choice among the $2n$ possible locations of a crossing along a long segment.

Fix one such record of positions and the old root color. All $m$ old mark colors are now determined by the compressed old tree. Discard the record unless these colors are balanced. Within each other component the color of each distinguished future holder is determined as soon as its root color is known, by the segment disagreements on the path from that root. A coloring may differ on the suppressed vertices. No proposed test reads those colors.

Process the future births chronologically, revealing the assigned maker of a group only the first time it occurs. At a birth with one temporary input, its own color is already known from an earlier root or the old root. The recorded disagreement bit for the temporary link prescribes the required color of its maker.

At a root with two temporary inputs, use an already revealed group as the first input for this disclosure if possible, breaking remaining ties by a fixed rule on the temporary labels and slots. Set the new root color equal to the color of that first maker, toggled by its recorded disagreement. The second link now prescribes its maker's color. These instructions reconstruct the required root color for every actual coloring having this record of disagreements. They allow the first new maker of two distinct new groups to determine a root color without spending a test. If the two inputs are from one previously untouched group there is no new maker to test at that root, which accounts for the double-use estimate.

Among the first $k$ distinct group reveals, at least $k/3$ are tested against a color determined *before* that reveal, for all large $m$. A new group at a nonroot is tested. A root with one new group and a different old group tests the new group because the old one is read first. A root with two distinct new groups gives one untested first reveal and one tested second reveal. At most one such first reveal can be present without its partner among the first $k$. Each of the at most $k/4$ same-new-group doubles accounts for just one untested reveal. If $T$ is the number tested this gives $k\le2T+1+k/4$. This reasoning concerns only the order of the temporary names and is independent of their assigned makers.

For a tested reveal the maker is still uniform among the unrevealed marked holders, conditional on the full temporary-name record and all earlier maker disclosures. At most $2m/3$ makers originally had the prescribed color. There are at least $m-k$ unrevealed choices, giving conditional match probability at most $(2m/3)/(m-k)<3/4$. The prescribed color may depend on earlier disclosures even at that same birth. Successive conditioning gives probability at most $(3/4)^{k/3}$ for this one recorded subset and root color.

Finally take the union over at most $2\sum_{j\le w}\binom{22m}{j}$ possible records. For $1\le w\le m$ the sum without the factor two is at most $(22em/w)^w$, by evaluating $(1+z)^{22m}$ at $z=w/(22m)$. For $w=0$ there is only the empty subset. Choosing a fixed $\epsilon>0$ sufficiently small makes this entropy cost smaller than half of $-(k/3)\log(3/4)$ when $w=\lfloor\epsilon m\rfloor$ and $m$ is large. Adding the exceptional probability for the temporary-name record proves the theorem. Absolute constants absorb the finitely many smaller $m$.

**Check on the disclosure rule.** Take an old six-vertex chain, mark five of its vertices and suppress the remaining internal vertex. On five later vertices prescribe, in order, two new groups, one new group with a link to the preceding root, one new group with the already revealed second group, a double use of a fifth new group, and the first group with a link to that last root. With the old root color fixed, all $5!\,2^{10}=122{,}880$ permutation/color pairs reconstructed the colors of all distinguished vertices, charged segment disagreements to distinct crossing links, and tested exactly three new makers. This checks the chronology of the color record on a fixed forest.

## Later sizes and growing collections

Every shared name already counted at size $2n$ retains its two original holders. A coloring at any later size restricts to one at $2n$, with the same colors on the marked makers and at most its later cost. This proves persistence simultaneously for every later size. The upper bound in the statement follows since each marked holder has only eight names.

If a tracked collection has $g$ names, it contains at least $g/6$ groups. Its most numerous size class contains $m\ge g/24$ distinct makers. The theorem gives a lower bound of order $g$ at the doubled size, with conditional failure probability exponentially small in $g$. In particular for any tracking procedure whose current choice is determined from the history, almost surely all sufficiently large $n$ with $m\ge n^\alpha$ satisfy the lower bound, for each fixed $\alpha>0$. The failure probabilities on these observed size conditions sum over $n$. The same argument applies whenever $m/\log n$ tends to infinity, or simultaneously to polynomially many specified choices at each size under the power condition. Taking the intersection over countably many procedures permits selecting a persistent one retrospectively from those procedures. The estimate itself does not condition its permutation on future survival.

For the proof-width application one balances marks and charges crossing names in the **whole** history. Taking only the induced subgraph on the original marked holders could discard every new link that supplied the estimate above.
