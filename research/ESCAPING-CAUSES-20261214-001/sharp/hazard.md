# A late surviving pair remembers which six was marked

Use the two reachable choices of the newest six, \(G\) and \(Q\), in the same whole unmarked relation. Tag one physical member \(i\) of that six. In the auxiliary continuous clock each pair in a permission part of size \(a\) has rate \(2/(a-1)\). Delete its rate if one of the payers is \(i\). All other rates retain their original denominators, including after a division. Write \(\theta_H\) for the probability under this deletion that \(i\) reaches a separate two-name part with another original member of \(H\). Every slot of each \(H\) has the same answer by symmetry. [Common reachable relation and paying groups](../../AFTER-RESET-20261214-001/successor/proof.md#a-common-starting-relation)

At \(K=2048\) the bounds below give

\[
 \theta_Q-\theta_G> 6001/10^6,\qquad
 1/26\leq \theta_{E_6}\leq 77/78 .
\]

Here \(E_6\) is a separate mixed even six with all six originals marked. These are bounds on an eventual event with unrestricted work on every other name.

## What survives a division

While \(i\) is present its deleted clock has total rate exactly two. Thus one may run the deleted process and an independent rate-two killing clock up to the first payment of \(i\). At that time its partner is uniform among the other names of its current part. The total remaining birth rate is at most the current global name count, and each birth adds four names. The clock is nonexplosive, since the dominating process with successive rates \(N+4j\) is nonexplosive.

Fix any other original \(j\). In a part away from \(i\), its payment rate is two. In a common part of size \(a>2\) its remaining payment rate is \(2(a-2)/(a-1)\geq 4/3\), since a physical part has even size. Stop if \(j\) is paid or if \(i,j\) become a separate pair. Until this stop the payment intensity alone is at least \(4/3\), so the probability of neither event by time \(t\) is at most \(e^{-4t/3}\). Once separated together the pair stays fixed under deletion. Physical parts cannot rejoin. Thus almost surely all five other originals are eventually paid except possibly one in this pair. This includes histories in which earlier payments have divided the originals between different parts.

Every reachable separate two-name part requires opposite values. In the reduced physical relation its two-place parity equation has zero restrictive neighbors and hence target \(0-1=1\) modulo two. Redeeming the pair in the original drawing asks for the two opposite assignments, which supports precisely the mixed even issue, independent of the exterior. In particular **every** outcome counted by \(\theta_H\) issues \(E_6\) if the deleted payment is restored after isolation. [Parity and sign of an isolated pair](../../TWO-COUNTS-20261212-001/reduced/proof.md#why-the-descriptions-cover-every-age) · [Redemption of the opposite pair](../../EIGHT-MAKERS-20261211-001/names/proof.md#persistence-and-actual-releases)

## The small separated calculation

In \(E_6\), the first local draw necessarily spends two of the five untagged originals. Its ten-name part now has three untagged originals, \(i\), and a six-name issue \(A\). Of its \(\binom92=36\) undeleted pairs, three pay two more untagged originals. This leaves the last two originals \(i,j\) and whole issues \(A,B\) in a complete part of fourteen. With \(t=p(i,j)\), \(a=p(A)\), \(b=p(B)\), the allowed parity triples in the missing relation are \(000,101,110\) in that order of variables. Mixing is required on each issue. This follows by testing the two old assignments on both doubles. [Two-double calculation](../../CROSSED-RETURN-20261214-001/marked/passive.md#returns-from-a-separate-six-at-both-parities)

At the third local draw there are \(\binom{13}{2}=78\) undeleted pairs. Any one of the \(6\cdot6=36\) crosses between \(A,B\) requires both simultaneous orientations of \(a,b\) at fixed \(t\), so \(t=1\). This separates \(i,j\) as an opposite pair. Any one of the \(12\) payments of \(j\) with a receipt member uses the last available co-original, so it rules out the event forever. Each counted local draw occurs almost surely. Service in other parts leaves both the local relation and all its rates fixed until then. Multiplying gives

\[
 \theta_{E_6}\geq \frac3{36}\frac{36}{78}=\frac1{26},
 \qquad
 1-\theta_{E_6}\geq \frac3{36}\frac{12}{78}=\frac1{78}.
\]

## An early separation for \(G\)

In the common initial part, \(s=24K+8\) names consist of \(G\), a set \(V\) of size \(v=12K+16\), and outside ordinary groups \(B\) of total size \(b=12K-14\) including \(Q\). The extra condition is \(p(G)=0\) or \(p(V)=0\). Deleting payments of \(i\in G\) leaves the first pair uniform among \(\binom{s-1}2\) pairs. A \(V\)-to-\(B\) cross has probability

\[
 c^-_K=\frac{2vb}{(s-1)(s-2)} .
\]

Both orientations of the paid distinction in \(V\) are required with the same \(G\), so one has odd \(V\) and forces \(G\) even. Every mixed even word on \(G\) now works at each supported exterior. The unchanged six becomes a separate \(E_6\), whose subsequent local rates are just those used above. In particular

\[
 \frac{c^-_K}{26}\leq \theta_G\leq 1-\frac{c^-_K}{78}.
\]

## Four single uses of \(Q\), with all waiting allowed

Tag \(i\in Q\). Track the mixed ordinary groups of \(B\) **other than \(Q\)**. Their names enter the relation only by group mixing and the common total parity. Write \(W=\sum_S(|S|-2)\) and let \(g\) be the total number of their names. Group sizes are between three and six, so \(g\geq 3W/2\). The \(K-3\) whole sixes, two fives and \(2(K-2)\) triples give \(W_0=6K-10\). The tag never enters this collection.

A cross of two tracked groups shortens both and adds a tracked six, for an increase of two in \(W\). A cross of a tracked name with an untracked one shortens the first group and adds a tracked six, an increase of three. A mixed group shortened to two splits off and contributes zero. A double within a tracked group removes that group from the collection and costs at most four. A payment using no tracked name leaves the collection intact. Each step follows by requiring both orientations of the paid names at a common surviving word. The remaining tracked names can all meet one another by fitting the common parity with mixed remainders. If work puts other factors aside, all these tracked names still belong to one part. [Complete updates and pair witnesses](../../EIGHT-MAKERS-20261211-001/proof/identities.md#groups-that-can-still-meet-one-another)

At a hit of this collection no rate between two tracked names was deleted. In their current part of size \(a\), each of the \(\binom g2\) such pairs has the same rate \(2/(a-1)\). At most \(5g/2\) pairs pay a double in one tracked group. Any other undeleted pair hitting the collection can only improve the share. Thus the conditional double probability at this cut, given a hit, is at most \(5/(g-1)\). It is below \(1/8\) whenever \(W\geq L\geq32\). A cross multiplies \(2^{-W/2}\) by at most \(1/2\), a double by at most four. Their conditional expected multiplier is at most \(15/16\). Misses leave this quantity fixed. Stop at the first \(W<L\). Its expectation at each finite stopped jump count is at most \(2^{-W_0/2}\). On exit \(W\leq L-1\), so

\[
 \Pr^{(-i)}(\text{ever }W<L)\leq 2^{-(W_0-L+1)/2}.
\]

Until the first original double and while at least three original names remain, their set \(R\) is one more ordinary mixed group sharing the same total as the tracked groups. Initially this holds for \(Q\). At a single use, testing both orientations of the paid original requires the shortened \(R\) mixed and leaves only its parity in the total. A payment missing \(R\) preserves that form. The new issue can be left among the untracked names when neither payer was tracked. Thus \(R\) remains with the tracked groups through any division before the fourth single, as long as the collection is above the threshold. This extra group is used in the argument about \(R\) but earns no credit in \(W\).

With \(r=|R|\geq3\) and current part size \(a\), a hit of the remaining originals under deletion has \(\binom{r-1}2\) old doubles and \((r-1)(a-r)\) single uses. Hence its exact double fraction at this cut is

\[
 \frac{r-2}{2a-r-2}\leq \frac{r-2}{3L-8}\qquad (r=6,5,4,3,\ W\geq L).
\]

Summing over all waits until a hit or exit shows that this bounds the probability of a double at that stage before exit. No stage waits forever without exit or a hit, by the other originals' payment rates above. Four singles leave two mixed originals. Their fixed odd parity separates them, and one is \(i\). The union bound therefore gives

\[
 1-\theta_Q\leq 2^{-(W_0-L+1)/2}
              +\frac{4+3+2+1}{3L-8}.
\]

At \(K=2048,L=8192\), \(W_0=12278\) and this bound is \(2^{-4087/2}+10/24568<408/10^6\). The guard has \(c^-_K=604028704/1208279061\), giving \(c^-_K/78>6409/10^6\). Subtracting proves the stated strict difference. With \(L=4K\) and even \(K\) tending to infinity the same estimates give a limiting inferior of at least \(1/156\). The calculation compares marks at one common finite present for each \(K\). It bounds a coefficient in the auxiliary clock. It supplies neither an exact value for \(\theta_H\) nor a survival probability for a causal succession.
