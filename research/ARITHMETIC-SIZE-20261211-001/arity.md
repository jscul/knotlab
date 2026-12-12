# What a replacement by smaller knots can mean

Separate three questions. A local description may keep exactly the same allowed words, it may strengthen a table at a word that is already missing from the whole history, and it may spend some letters many times. These changes have different effects. Here a private letter is used only inside its one replacement. The [size lower bound](lower/proof.md) allows boundedly many private bits there. This note asks how many places an individual constraint needs.

## Two places versus three for unrestricted local descriptions

No collection of unary and binary Boolean constraints, even with repeated use and existential private letters, can realize a table containing all odd words and contained in the eight-place odd-or-constant table. Any binary relation contains the coordinatewise majority of any three of its rows. The two sets of voters for the two majority bits have a common voter. This property persists under conjunction, pins and forgetting letters, by taking the majority of three complete witnesses. But $10000000$, $01000000$ and $11100000$ would require $11000000$.

Three places suffice. For a strengthening to just the odd rows, pass the parity of the first two letters as a fresh bit, then combine with each next letter through the sixth, and impose odd total on that bit and the last two letters. This uses five internal bits twice each, through six ternary parity knots. It keeps every odd row and no even row. Its projection passes K1–K3 and the new three-place tables each pass by unique completion. This works for certifying an already missing word because shrinking local tables cannot create a solution. It would change some possible words.

For exact equivalence when repeated uses are allowed, exclude each forbidden physical row by its eight-literal clause. Split each clause into ternary clauses on consecutive parts with fresh private letters. The identity
$$
 A\lor B=\exists z\ ((A\lor z)\land(\neg z\lor B))
$$
permits splitting off two literals at each step. A three-place clause excludes exactly one triple and passes K1–K3 locally. This construction can repeat physical letters many times. The terminals are the original eight distinct inputs.

## A stronger obstruction when each name can occur at most twice

**Lemma.** Take an arbitrary finite assembly of Boolean tables with one-place completion K2. Each name occurs once or at two different holders. After any fixed pins, retain $m\ge3$ distinct measured letters occurring **once** each, forgetting all other unpinned letters. Require all measured letters to be in one connected component through unfixed shared names, or require the observed relation itself to have K2. Suppose some word $w$ on the retained letters is possible, but flipping **any two** of its letters makes it impossible. Then a holder has at least $m$ places. If no holder has more than $m$, one holder's table is precisely the observed relation up to permuting and independently complementing the letters.

**Proof.** Substitute fixed pins, removing their links. K2 persists on the remaining places. An isolated impossible condition is excluded by the assumed solution. If one assumes K2 of the observed relation instead of connectivity, prescribing any single flip and leaving one further measured bit free gives a completion. That further bit cannot change, since the double flip is forbidden. Thus all single flips are possible and any two from different components could be combined. All measured letters therefore lie in a single connected component under either hypothesis. In any such component with a free once-occurring letter, choose other spare letters and off-tree shared bits freely and solve along a spanning tree toward that free letter. No other once-occurring letter in this component can be free and unmeasured, since that would permit every word. Other components can be discarded.

Take the [tree of blocks, holders and certificate bits](../ODD-EXCEPTIONS-20261211-001/messages/proof.md#the-two-tests) in this component. Attach one leaf to the holder of each measured letter. Label these leaf links by the letters themselves. A missing exterior word has a unique assignment to the other links satisfying the following two tests.

* At a block the sum of incident bits has the fixed parity of its number of holders minus one.
* At a holder the measured values and the specified parities of its groups of hidden names must exclude every local completion.

Changing exactly one incident bit cannot connect two passing patterns at a holder. For a measured letter this would give two forbidden local rows differing at just that place. For a group parity take one forbidden row and flip any one bit of the group. The two rows would again contradict K2. A block likewise cannot have just one difference.

Consequently the link labels of two missing words differing at just two measured letters differ **exactly along the path between their leaves**. The differing links form a forest whose leaves must be among those two, so the forest is just that path.

For each pair $i,j$, take the certificate of the word obtained from $w$ by flipping $i,j$. Toggle the labels along the path joining those leaves. The resulting tentative assignment for $w$ is independent of the chosen pair. Indeed two pairs with a common index yield certificates differing just on the path between the other two leaves, precisely the symmetric difference of their toggled paths. All pairs are connected by such comparisons.

All block tests still hold. If deleting a holder leaves any two measured leaves in the same branch, choose that pair. Their path avoids this holder. Its own test then holds as well. Since $w$ is possible, some holder must fail, by sufficiency of the certificate tests. At that holder the $m$ measured leaves all lie in different branches. Each branch costs at least one distinct physical place. This proves the arity lower bound, also for a single holder with no blocks.

If the maximum arity is $m$, those branches exhaust this holder. Each costs one place, with no pins or spare branches there. Each incident block leads through a single physical name, a bridge. Thus each branch either is its own measured leaf or is a connected part with one measured letter and one link to the holder. For either measured value it can supply some bit at that link, by one-free-place completion. It cannot supply both. There is a forbidden pair-flip word at each value of that letter since $m\ge3$. If both link values could be supplied, one could set all other branches independently at the values of that forbidden word and use K2 at the holder to complete it. Conversely, each link value extends to some measured value by solving toward the latter. The branch therefore implements identity or complementation. Putting these branches together proves the last assertion. $\square$

At the eight-place odd-or-constant table take $w=00000000$. Every two-letter change has forbidden weight two. Thus **no smaller-arity exact replacement exists under the two-occurrence restriction**, and at maximum arity eight some individual holder already contains the whole relation, up to these letter changes. In fact retaining even one exceptional constant alongside all odd rows and forbidding all nonconstant even rows is enough for the lower bound. Keeping just the odd rows loses the hypothesis, exactly as the three-place strengthening illustrates.

**Necessity of the qualification.** Take a chain of $m\ge4$ even parity holders with one measured letter each and one shared bit between successive holders. Pin every shared bit to zero. Before pinning they were connected, with K2 and arity at most three. Afterwards only the all-zero word remains. All two-letter changes are missing, but the observed relation lacks K2 and the measured letters are in different components.

This is an arity obstruction for an exposed relation. Arbitrary measured names that already occur twice do not satisfy the hypothesis. There is no assertion that the growth check on a list of ternary constraints would admit the old sequence of births.

## Direct check

The [replay](arity_check.py) checks the two parity triples, one ternary clause, the projected chain with five private bits and the original table with the canonical forgetting test. The counts of allowed words are respectively 4, 4, 7, 128 and 130. On all 256 inputs it also eliminates the five private bits separately in each of the 126 split clauses. Their conjunction recovers exactly the original 130 words. Each triple excludes either all rows of one parity or a single word. The checks concern its local support. A clause inside the full conjunction need not expose every locally permitted word.

Run under a 256 MiB address-space cap. A pilot with `--pilot` took 0.11 seconds. The full replay took 0.64 seconds with peak RSS 16,100 KiB.

```sh
prlimit --as=268435456 -- env PYTHONPATH=tools .venv/bin/python -B research/ARITHMETIC-SIZE-20261211-001/arity_check.py
```
