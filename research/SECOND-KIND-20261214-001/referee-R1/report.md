**Confirmed with fixes.** At every finite stage, a part containing unpaid names both inside and outside a closed set has **exactly two distinct nonempty fibers** of missing words, one for each inside parity. Counting every inside word can give a third fiber, the empty one. Two words of the same parity can therefore differ on whether any outside word is missing. This happens after the first birth. The [frozen instrument](../instrument.md) specifies the nonempty count. The [theorem statement and consequence](../proof/interface.md) and [results summary](../results.md) need that qualification.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · a closed set read by its part | **Status:** Successful with fixes | Exactly two nonempty fibers whenever the part has names on both sides |
| Local direction · sampling for a third nonempty fiber | Retire | The proof covers every finite legal history |
| Broader exploration · readings within an issued six | Known alternative | Four surviving names already give three nonempty fibers |
| G5 Dynamics and G17 meeting patterns under a weighting | Obstruction learned | Reweighting births cannot change the bound |

## What the proof establishes

Write $H$ for the **whole history’s** missing set. For an inside word $s$, its fiber $F(s)$ is the set of outside words missing alongside it. Two fibers are equal when they contain the same words. A part is one factor of $H$. A projection of the whole history’s *allowed* words onto a proper part can lose the missing-word information carried by that factor.

**Lemma 1 holds for an issued six.** Put its issuing knot and all the knots that paid two names of its closure inside. Each name is issued once and paid at most once. A later knot using an inside name must use two and belong inside, or violate closedness. The only names shared with the other knots are therefore the issuer’s two paid names $x,y$. Once these are fixed, the remaining hidden names can be filled independently. This proves the disjointness test for the sets $A(s)$ and $B(o)$ of allowed pairs on the two sides.

**Both systems are connected.** Every inside knot after the issuer can follow paid names to an earlier inside knot and eventually the issuer. Every outside knot after the seed can follow paid names to earlier outside knots and eventually the seed. Otherwise some outside knot would have used an inside name. When $x,y$ have different issuers, both those issuers already belong to the history containing the seed.

First require odd weight at every knot. On a connected system of $k$ knots the sum of the fixed letters must equal $k$ modulo two, since every internal paid name is counted twice. For sufficiency, keep just enough shared names to connect the knots without a cycle, and fix the other shared letters to zero. Repeatedly satisfy a knot with only one kept name still undetermined. The sum condition satisfies the final equation. For a single knot this is just its own equation.

**Lemma 2 bounds the pair sets for inside words with a missing completion.** A mixed six of parity $u$ allows the pair class $Q_{1+u}$, where $Q_0=\{00,11\}$ and $Q_1=\{01,10\}$. A constant six $b^6$ allows $Q_1\cup\{bb\}$. Unions give the four listed nonempty proper possibilities for $A(s)$, as well as the full set of pairs. The full set gives an empty fiber. The odd-only solutions supply the nonemptiness of $A(s)$ and $B(o)$ for every word of a proper issued-six closure.

Let $q=m_S+p(s)$ and $r=m_O+p(o)$ modulo two. The odd-only calculation gives $Q_q\subseteq A(s)$ and $Q_r\subseteq B(o)$. When the exterior parity equals the total knot count $m=m_S+m_O$ modulo two, the two systems have a common pair. Otherwise their two guaranteed classes exhaust all four pairs. Hence

$$
(s,o)\in H \quad\Longleftrightarrow\quad q\ne r,\quad A(s)=Q_q,\quad B(o)=Q_r.
$$

Every missing word has total parity $m+1$. As soon as *one* missing outside completion exists, $A(s)$ must equal the class fixed by $p(s)$, determining *all* its missing outside completions. A constant exception can give $A(s)$ extra pairs and empty the fiber altogether. This is the missing qualification in “read through one bit.”

**From the physical history to a part.** The connectedness proof counts knots in the whole history. To obtain the statement about a part $P$, use the known factorization of $H$ as the product of the nonempty missing sets of its parts. Fix a missing word in every other factor. The resulting restriction is exactly the missing set of $P$, and adds fixed offsets to the inside and outside parities. Thus the bound applies to $S\cap P$ even if $S$ meets several parts. In a part with a name on each side, choose one of each. The complete menu supplies two missing words that differ exactly at those names. They exhibit both inside parities, and their outside parities differ. This proves **exactly two** nonempty fibers for the survey population. A part wholly inside has just one possible outside word, the empty word. [Complete-menu and product proof](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md)

The seed is one eight-name knot with no paid pair. It contributes one to $m_O$ for every genuinely issued six. Giving all eight original names a common ancestry label makes their descendant set the whole history, with no outside names to survey. The six *surviving* seed names after the first payment can also be read by interchanging the sides of that first payment while they stay closed. An arbitrary selection of six seed names has no such issuing knot. The result applies to every finite prefix of an infinite order. No final parity on infinitely many unpaid names was defined.

## A reachable third fiber, and a third nonempty fiber on a different reading

Pay seed names 1 and 2. Let $S$ be the fresh six, and $O$ the six surviving seed names, each in increasing name order. A joint word is missing exactly when both sixes are mixed and their parities differ.

| Inside word | Inside parity | Missing outside words |
| --- | --- | --- |
| 000000 | Even | None |
| 110000 | Even | All 32 odd words |
| 100000 | Odd | All 30 mixed even words |

This issue has had no inside birth. To meet the frozen eligibility rule, next pay 9 and 10 from $S$. Write $R$ for names 11–14 and $W$ for names 15–20, the newly issued six. The closed set now has ten unpaid names $R,W$. All 16 unpaid names are in one part. A word is missing exactly when $O,W$ are mixed, total parity is even, and $R$ is mixed or $p(W)=0$. Thus the odd inside words $(0000,100000)$ and $(1000,110000)$ have fibers of sizes **0 and 32**. The even word $(0000,110000)$ has a fiber of size **30**. The example also shows why “the outside can see only parity” is too strong for a reader allowed every inside word. [Literal replay](literal_replay.json)

Now read just the four names $R$ from that same history. A constant $R$, a mixed even $R$, and an odd $R$ have **900, 1,924, and 1,920** missing outside completions, respectively. All three fibers are nonempty. The outside word now includes both $O$ and $W$. The three counts come directly from testing the three literal knots. The law already makes an internal reading that distinguishes same-parity words with missing completions. Selecting these four names is a choice of reading. [Exact controls](scope_controls.json)

## How far the choice of closed set matters

A whole issued six is a fair unit for asking what the rest of a part can distinguish about a birth and its descendants. It is a restrictive unit for asking which relations the law can make. Closure selects a system joined to the rest through a single paid pair. Connectedness and the odd-only solutions do the remaining work. A pair of binary names by itself has four possible words, so the two-class answer does require a property of this law.

**Referee extension to crossings.** Continue tracking the least descendant set of one issued six after a mixed payment. A birth that pays two members adds all six fresh names to the set. A birth that pays just one member adds none. The submitted two-name proof ceases to apply after a crossing, but this *particular* reading still has at most two nonempty fibers. The reason is the law’s requirement that both old completions be missing. [Two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

At issue, denote the fresh six by $U$ and the surviving old names by $o$. A missing word requires $U$ mixed and both old pairs of parity $1+p(U)$ missing. The fixed old missing parity $h$ forces that pair parity to equal $h+p(o)$. Thus the test on the two old completions depends only on $o$, and the new missing relation has the form

$$
I(s)\ \land\ O(o)\ \land\ [p(s)+p(o)=h'],
$$

with $I$ initially “the six is mixed” and $h'=h+1$. A later payment within either side updates that side’s predicate by the two-completion requirement and by mixing its fresh six. It flips the total parity. For a mixed payment let $a$ be the consumed inside letter, $b$ the outside letter and $z=1+p(U)$ for the next fresh six. The two old assignments are $(a,b)=(0,z),(1,1+z)$. Their joint requirement on the side predicates is exactly

$$
I(s',0) I(s',1)\ O(o',0) O(o',1),
$$

where juxtaposition means “and.” Put the fresh mixed-six requirement outside and flip the total parity. The displayed form is preserved. The same restriction to a single part then applies. On census representatives through five births, 6,315 exposed readings of already-crossed descendant sets passed the parity test and an explicit expansion over compressed words. [Census and controls](scope_controls.json) · [Replay](scope_controls.py)

This extension uses every issued six as a whole and the stated rule of descent. For arbitrary selections within an issuance the four-name example answers the existence question affirmatively. What remains open here is a classification of such internal readings or a criterion, supplied by the law itself, for choosing which constitute a new kind of relation.

## Computation and prediction scores

The archive replay used the earlier referees’ independent birth law with the recorded name ordering, draw rules and size cutoff. For each inside parity it compared the size of the missing set with the product of the sizes of its two projections. Equality is necessary and sufficient for that parity’s nonempty fibers to coincide. It separately enumerated every compressed word whenever the part had at most 16 compressed variables. It checked that each compressed group lay on one side of the reading. The controls above reject parity sufficiency for internal readings. [Archive replay code](archive_replay.py) · [Ordinary draws](replay_plain.jsonl) · [Same-six draws](replay_same.jsonl) · [Targeted draws at 0.5](replay_531.json) and [0.8](replay_532.json)

| Recorded weighting | Recorded observations replayed | With a prior inside birth | Authors’ expansions | Referee expansions on recorded observations |
| --- | ---: | ---: | ---: | ---: |
| Uniform name then uniform partner | 1,197 | 1,197 | 1,109 | 1,109 |
| Same-six choice with chance 0.5 | 9,626 | 9,626 | 4,198 | 4,198 |
| Targeted root, inside chance 0.5 | 7,830 | 7,511 | 0 | 3,598 |
| Targeted root, inside chance 0.8 | 6,374 | 6,287 | 0 | 3,316 |
| **Total** | **25,027** | **24,621** | **5,307** | **12,221** |

**P1 — confirmed for the recorded observations and the frozen subset.** All 25,027 replayed observations had both nonempty parity classes. Of these, 406 targeted observations preceded the first inside birth. All 24,621 observations meeting that frozen eligibility condition also passed. Counts are repeated observations of a closure and part at survey times, so they need not count distinct sets or histories.

**P2 — confirmed for comparisons performed. The original execution missed part of the frozen check.** The authors report 5,307 agreements on ordinary and same-six draws. Their targeted routine expands only after a count of at least three, so it never expanded a targeted case. The referee independently expanded all 12,221 small observations, including 6,914 targeted ones. All gave exactly two nonempty fibers. Removing the 406 early observations leaves **11,815 eligible expansions**, including **6,508** targeted. Replacing “none needed” with these denominators matters because expansion can catch a count that is too low. [Frozen checker](../instrument.md) · [Targeted implementation](../code/second.py)

The archive retains summaries, so matching the survey totals and stopping counts for every seed verifies the available comparisons. It cannot certify equality of every paid pair against an archived tape. The four capped histories stopped on attempts 580, 1,222, 1,855 and 1,614, and 6 and 14 targeted histories reached the cap at the two inside probabilities. Counts use completed prefixes. Their unobserved continuations have no empirical score.

**Literal small histories.** An independent decision diagram built the odd-or-constant constraint on each physical knot and quantified away paid letters. It determined legal pairs by literal two-letter changes of missing words, reconstructed every part as an exact factor and evaluated every issued closure. Through four births, 203 representative prefixes cover all orders up to interchange of surviving names issued together. The 180 representatives at birth four account for 42,134,400 named histories. All 485 closed-set observations and all 296 crossed descendant observations in that census had two nonempty fibers and three including empty. Three four-knot controls each tested all 67,108,864 assignments to named physical letters. [Literal census and controls](literal_report.md) · [Implementation](literal_fibers.py) · [Results](literal_replay.json)

The separate named histories included a closure meeting multiple parts. After payments $(1,2),(9,10),(11,15),(16,21),(17,22),(18,23)$, the closure issued at the first birth contains the separate part on 19 and 20 as well as 24 names in a part containing six outside names. The latter part gives two nonempty fibers. The former has only the empty word as an outside completion and hence just one nonempty fiber. Each live name belongs to one part throughout. [Named-history replay](literal_replay.json)

**Fresh random histories.** A separate referee implementation found the same two nonempty fibers and an empty fiber on all **59,661 eligible observations**, including **28,651** whose root used names from two different issued sixes. It also counted 207,544 exposed observations before any inside birth and obtained the same pattern. It used uniform name then partner, a half-chance of choosing a same-issue group and paying two of its names, and targeted draws with inside probabilities 0.5 and 0.8. Targeted starts included both the recorded seed/issued-six payment and a payment using two genuinely issued sixes. Two 6,000-birth histories completed. All 580 direct expansions of small part tables agreed. [Counts by weighting, seeds and reproduction](weighted_report.md)

**Limits and independence.** The proof supplies the all-orders conclusion. Larger histories were evaluated by exact compressed representations. Literal joint assignments were exhausted only on the small controls. The referee reused earlier referee code for some birth and part operations as authorized. No author module was imported. The replay used one core per Python run, an 8 GiB address-space limit and a 1,200-second timeout. The source documents checked were the [context](../context.md), [instrument](../instrument.md), [proof](../proof/interface.md) and [results](../results.md). No decision file was present at review.

The archive replay accepts seeds 501–505, 511–515, 531 and 532. For example, this replays all 300 recorded histories at inside probability 0.5 and prints the original and referee counts. The same invocation with the filename changed to scope_controls.py and argument 5 reproduces the independent five-birth controls.

```sh
timeout 1200 taskset -c 0 prlimit --as=8589934592 -- .venv/bin/python -B \
  research/SECOND-KIND-20261214-001/referee-R1/archive_replay.py 531
```

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Classify readings within an issued six | 2/3 | 2/3 | Compare same-parity internal words → identify which birth choices preserve the distinction | Alternative · deferred |
| 2 | More draws seeking a third nonempty fiber of a closed set | 0/3 | 3/3 | Replay another seed → score its exposed closures | Alternative · deferred |

**STOP** for this referee brief. The first direction has a literal witness and still needs a criterion for a kind of relation. A further weighted sample cannot change the proved bound. Parity conservation explains the stopping decision. Every internal paid name contributes twice to the sum of the odd-only equations, leaving just the fixed letters in that sum.

**Corrections:** Narrowing — parity determines each nonempty fiber. The empty fiber can distinguish same-parity words. The targeted survey also included 406 early observations and omitted the promised small-part expansions.

**Goals:** G5 and G17 gain a finite-history bound independent of weighting. No goal change.

**Assumptions:** The eight-name birth law, fixed missing parity and established product over complete menus. The definition of a kind by a nonempty fiber is the frozen study’s choice.

**Scaffolds:** The closed descendant set as the reading, the survey times, name ordering, weightings and targeted starts affect the counts. The four-name control changes the reading while keeping the history fixed.
