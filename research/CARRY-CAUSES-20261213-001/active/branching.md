# A conditional finite test for survival from one loss

**Standard statement.** Use the uniform eligible first name and then uniform legal partner. Fix one actual loss at an observed finite cut. Write $g\to h$ when omitting only $g$, with the same other physical rows, restores a named old meeting lost at $h$ in the registered before-and-after test. Survival means positive probability of an infinite line of such losses from the fixed source. The type of a loss consists of the entire missing factor of its acting part immediately before payment and the unordered pair it pays, up to simultaneous renaming. Choose a finite width bound $M$ and assume the following.

1. Almost surely every infinite line from the specified source visits losses of acting width at most $M$ infinitely often.
2. From each reachable bounded type, start fresh at its payment. Count the distinct losses reached by a chain whose every vertex after that root has acting width above $M$. The expected total over all time is finite. Include all competing chains and allow all intervening services.

A fresh bounded type $X$ uses a family consisting of **all** output parts of its payment and all their subsequent descendants. At the cut after precisely $n$ further services of that whole family, count each distinct strictly later loss of type $X$ reached from the starting $X$ whose own whole postpayment family has received no service since it was paid. Call this count $Z_X[n]$. Survival from the specified source is equivalent, under the two hypotheses, to the existence of a reachable bounded type $X$ and finite $n$ with
$$
                              \mathbb E_X Z_X[n]>1.                 \tag{1}
$$
Reachability requires a positive-probability finite actual causal chain to this type and permits the initial loss itself. Sufficiency holds without either hypothesis. Whether the unrestricted law satisfies the two hypotheses for a common $M$ is a separate obligation.

**Nearest known result.** Earlier independent-family trials price particular repeated physical blocks. Here all distinct reached payments of the specified type with their entire postpayment families still unused are eligible children. [Independent trial argument](../../PAY-RETURNS-20261213-001/accounting/occurrence.md#why-the-links-are-real-in-either-order) · [two-completion rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md) · [whole permission parts](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

## Restarting at a reached loss

Immediately before a loss its acting factor is independent of the exterior. Removing that loss changes only this factor. It restores exactly its two physical inputs and removes its six newly issued names. The two-completion rule gives both the actual and omitted tables under later retained rows. Every actual future row lies either within this original family or wholly outside it because parts never reunite. The exterior factors are independent on both tapes. Thus the type suffices for the law of all descendants reached from this loss, including failures due to a missing input. A previous link reaching this loss is established at payment. Testing its own descendants keeps all earlier payments in place.

Use independent rate-one first-name clocks in auxiliary time. An untouched root family has rate $m_X+4$ of service, where $m_X$ is the original acting width. After $i$ services its population is $m_X+4+4i$, regardless of divisions. Its successive waiting times are independent of the sequence of pair choices, by competition of exponential clocks with this deterministic total rate. Distinct already separate families have independent future tapes and clocks.

Distinct paid losses still wholly unserved at the same cut have disjoint postpayment families. Otherwise the later was paid inside the earlier one's family, serving that family. Thus all children in (1) are physically distinct, ready for the same fresh experiment, and have independent futures conditional on this cut. A payment with several explanations remains one child. Their disjoint populations give the deterministic check $Z_X[n]\le\lfloor(m_X+4+4n)/(m_X+4)\rfloor$. Thus $n\ge\lceil(m_X+4)/4\rceil$ is necessary even to have two candidates.

Iterate the $n$-service experiment separately inside each such child. Offspring counts have the same distribution, are independent and are bounded by $n$. If its mean exceeds one, the probability generating function $F$ has $F(1)=1$ and $F'(1)>1$, so $F(q)<q$ for some $q<1$. The probabilities of extinction by successive generations are the iterates of $F$ at zero and stay at most $q$. An infinite finitely branching descent contains an infinite line. Each successive pair along it is joined by a finite chain of strict physical links. Later work elsewhere preserves those established links. One may begin at the first observed reachable $X$ from the fixed source, which occurs with positive probability. This proves sufficiency.

## A finite set of returning types

Make a finite directed graph on the reachable types of width at most $M$. An arrow $c\to c'$ here means a positive-probability finite chain from a fresh $c$ whose first strictly later bounded vertex is of type $c'$. The restriction applies to the chosen chain. Incidental bounded and unbounded payments still occur on its physical history. Every witnessed finite chain gives positive probability to its finite family tape.

By hypothesis 1, survival gives an infinite sequence of bounded types on some line. Such a sequence eventually stays in a single strongly connected component $C$ of this finite graph. There are finitely many choices of $C$ and countably many birth indices at which this tail can begin. Thus for some reachable $X\in C$ a fresh $X$ has positive probability $p$ of an infinite line whose subsequent bounded types all lie in $C$. The restart argument applies at the birth, without conditioning its future on survival. Write $S_C$ for this event. Keep exactly the labels reached from this $X$ by paths with no bounded type outside $C$.

At a finite cut all retained links through it depend only on the observed history. Each loss has only finitely many direct children almost surely, since its first receipt touch occurs at finite auxiliary time and the entire process has finitely many births in bounded time. After that touch the single omission lacks a physical input. Hence $S_C$ is measurable by the existence of arbitrarily long finite lines in this locally finite graph. Conditional probabilities of $S_C$ given the observations through deterministic time $t$ tend in mean to its indicator. Equivalently approximate the indicator in mean by functions of finitely much observed history.

## A bounded mean reservoir would force extinction

From this fresh $X$, let $D_C(t)$ count the reached bounded $C$ losses whose whole postpayment families remain unserved at $t$, including the root if it qualifies. Suppose $L=\sup_t\mathbb E D_C(t)<\infty$. The expected number of reached $C$ births in any unit interval is at most $e^{M+4}L$, allowing an optional extra one at time zero. At each such birth the conditional probability its full family waits to the end of the interval is at least $e^{-(M+4)}$. Sum this conditional bound over births, regardless of their dependencies. The expected number of these bounded births through $T$ is at most $A(T+1)$, for a finite $A$.

To every reached $C$ birth $c$ at $\sigma_c$, assign itself and all distinct losses reached from it by a chain whose subsequent vertices all have width above $M$. This cluster lies in $c$'s whole postpayment family. Every reached label of our restricted process belongs to some such cluster. Take the last bounded vertex of one witnessing chain. We may overcount labels in multiple clusters.

Call a label live until first physical touch of its receipt. This includes all possible future links, even for receipts that have already become sterile. For a fresh cluster of type $c$, let $a_c(v)$ count its live labels at elapsed time $v$ and let $m_c(v)$ be the full present population of the original family of $c$, including all its daughters and all their unrelated service. By hypothesis 2 there is a common finite upper bound $B$ for the mean cluster cardinality including its root, since there are only finitely many bounded types. Then
$$
    \mathbb E_c\int_0^\infty a_c(v)\,dv\le B/6.
$$
At each actual birth, membership in this cluster is already decided. The six eligible first-name clocks give expected time to first receipt touch at most $1/6$. Sum over birth indices. For every finite $v$, $m_c(v)$ is finite almost surely. Dominated convergence with the preceding integrable time occupation gives
$$
 \eta(b)=\max_{c\in C}\mathbb E_c
          \int_0^\infty a_c(v){\bf1}_{m_c(v)>b}\,dv\ \longrightarrow\ 0.
                                                                    \tag{2}
$$
This estimate allows unbounded future populations in these same families.

Let $A_t$ be the set of live labels in the restricted process. A member is uncovered at $t$ if no reached bounded ancestor cluster containing it has a present whole family of size at most $b$. Conditional at each bounded birth and then summing all corresponding cluster occupations through time $T$ gives
$$
 \begin{split}
 \mathbb E\int_0^T |A_t|\,dt&\le A(T+1)B/6,\\
 \mathbb E\int_0^T\#\{\text{uncovered members of }A_t\}\,dt
                            &\le A(T+1)\eta(b).                      \tag{3}
 \end{split}
$$
The entire cluster integrals may be used even near the end of the interval. Their conditional expectations are those of the fresh type at the bounded birth. Overlapping clusters can be counted repeatedly for an upper bound. No expectation in (2) or (3) conditions on survival.

Choose a finite $a$ large and then $b$ large. From (3) the time average of the probability that $|A_t|>a$ or some live member is uncovered can be made less than $p/4$ for all sufficiently large averaging lengths. Hence there are arbitrarily large deterministic times $t$ at which survival and a good cover occur together with probability at least $p/2$. A good cover means that there are at most $a$ live labels and each belongs to at least one bounded ancestor cluster of whole current size at most $b$. The good cover alone is observable at $t$. Select one witnessing family for each label from its finite history. This covers the **possible future children** of each label as well as its receipt, since that label itself was born inside its selected family.

There is a uniform extinction chance on this cover. Every intact receipt $W$ still enters its part through $M(W)J(p(W),V)$ with arbitrary $J$. Subsequent actual payments have used no $W$ letter and their two backward orientations see only its parity. Doubling two slots of $W$ is legal and loses no old surviving meeting. Take the fresh receipt even at one fixed mixed word so the two assignments of the original paid bits are opposite. For legality fit any prior supported parity on the four survivors. For an old two-flip witness disjoint from the paid pair, at least two of the four survivors of $W$ are unwatched. Fit one of them so the old parity of $W$ agrees at the first orientation, holding the other exterior letters at their witness. Flipping the watched names then changes $p(W)$ by just its change in the old witness. The assigned paid bits make $W$ mixed in both old completions. Thus both words still work, including for watches wholly outside $W$.

In the union of the selected whole families, ask for one such neutral double on each of the at most $a$ live receipts in turn. Distinct receipts have disjoint names. Every payment ends that label's literal comparison and creates no new loss. The union has initial size at most $ab$ and gains four at each service. Conditional on a service of this union, each designated legal pair has probability at least $1/\binom{ab+4a}{2}$. Every nonempty union is served almost surely. Thus the desired sequence has conditional probability at least $\delta=\binom{ab+4a}{2}^{-a}>0$, allowing arbitrary other parts to proceed. Its success kills the whole restricted process. A first subsequent link from a previously live label would have had to be paid in its covered family.

Consequently the conditional probability of $S_C$ is at most $1-\delta$ on the good cover. Its mean absolute difference from $\mathbf1_{S_C}$ is then at least $\delta p/2$ at the arbitrarily late deterministic times just found, contradicting convergence to the indicator. We conclude $\sup_t\mathbb E_X D_C(t)=\infty$.

## Returning to one type at a fixed service count

For every $c\in C$ there is a finite actual family script reaching $X$ from a fresh $c$. Concatenate witnesses along a path of types in $C$, restarting at the reached birth each time. With positive probability this whole script finishes within the next half unit of auxiliary time and the entire family then stays idle until the end of the unit. For $c=X$ it suffices to wait without any service for one unit and retain $X$ itself. Finiteness of $C$ gives a common positive lower bound $\alpha$ for these probabilities.

At time $t$ the $D_C(t)$ qualifying families are disjoint and untouched. Apply the conversion conditional on the observation. At $t+1$ every successful conversion contributes a different reachable dormant $X$. It is strict relative to the original root except possibly for the initial root itself. The expected number of strict dormant $X$ is at least $\alpha\,\mathbb E_X D_C(t)-1$, unbounded as $t$ varies.

At any fixed auxiliary time the number of elapsed services of the original $X$ family is independent of its complete tape of pair choices, since after $i$ services the rate is $m_X+4+4i$. Dormancy, the restored meetings and the type of each payment through this cut depend only on the finite tape. The expectation at time $t+1$ is a mixture of the numbers $\mathbb E_X Z_X[n]$ with the probabilities of the corresponding service counts. A mixture exceeding one requires a finite $n$ with (1). This proves necessity.

Leaving just the child's receipt untouched would allow work elsewhere in its family and invalidate the fresh-type restart. Summing children of different types would also omit the return to a repeatable type. At any specified $n$ the count in (1) is a finite calculation with the exact drawing probabilities and literal single-omission tests. The equivalence supplies no upper bound on the required $n$ or evidence that the two width hypotheses hold.

## A weaker recurrence and moment condition

When the fixed source already has width at most $M$, hypothesis 2 itself gives recurrence on every surviving line. Almost surely the cluster of each subsequently reached bounded birth is finite, by its finite expectation and by conditioning at each of the countably many births. A last bounded vertex on an infinite line would own an infinite cluster. For an unbounded starting source, it suffices that every surviving line visits a bounded vertex at least once. The same argument then excludes a last such vertex. For the necessity implication it is enough that, whenever survival has positive probability, survival on lines which visit bounded vertices infinitely often also has positive probability.

One may replace hypothesis 2 by finiteness of the expected auxiliary time during which the fresh cluster has **any** live label, counting until actual first receipt touches as above. Precisely, require
$$
          \max_{c}\mathbb E_c\int_0^\infty
                 {\bf1}_{a_c(v)>0}\,dv <\infty .
$$
A cluster with no live label cannot produce another large-only descendant, so this is its mean time to extinction. After extinction its cardinality is finite by finite-time nonexplosion. Thus the preceding recurrence observation still applies.

For the proof replace $a_c(v)$ by $\mathbf1_{a_c(v)>0}$ in the two occupation bounds. The time-averaged expected number of nonempty clusters is bounded. The time-averaged probability of any nonempty cluster whose full family has size above $b$ tends to zero as $b\to\infty$, by the same dominated convergence and conditional summation. At the resulting good times all live labels lie in at most $a$ whole families of at most $b$ names each. The union contains at most $ab/6$ live labels, because their six-name receipts are intact and disjoint. The same neutral doubles give a uniform positive extinction chance, now allowing up to $\lceil ab/6\rceil$ services. This proves necessity under the weaker moment condition as well. It also gives the stronger conclusion that survival under these hypotheses forces $\sup_n\mathbb E_X Z_X[n]=\infty$ for some reachable type $X$.

The [local control](check.py) also enumerated every nonempty predicate $J$ on the receipt parity and up to two outside names. Across 273 predicates, all 3,241 old offered pairs disjoint from the paid slots kept a witness using an even new receipt. The complete check took 0.03 seconds and less than 12 MiB. This tests the neutral-double step independently of the occupation argument.

## A necessary alternative without assuming a width cutoff

The proof uses bounded width only to obtain a finite collection of types and a uniform finite upper bound on the initial population of their fresh families. One may instead take any specified finite set of reachable types containing the starting type. Count chains avoiding further visits to that set in the definition of each fresh cluster. If all those clusters have finite mean active duration, every infinite line returns to the set infinitely often, and the same finite-test equivalence follows. Throughout this statement one can use first receipt touch, or an earlier observable expiry already proved to end all subsequent direct links. Include a newly reached loss on the final eligible payment before dropping its parent. [Effective receipt expiry](../../PAY-RETURNS-20261213-001/review/isolation.md#the-rate)

In particular fix the starting type $X$ itself and take the singleton set $\{X\}$. If $X$ survives and every finite $n$ has $\mathbb E_X Z_X[n]\le1$, then the mean active duration of its cluster reached while avoiding any later $X$ is infinite. More generally, survival without any reachable finite certificate requires, for every $M$ at least the starting width, some reachable bounded type whose strictly larger-width cluster has infinite mean active duration. Infinite mean is a necessary remaining possibility in this case and gives no lower bound on the probability of an infinite line.
