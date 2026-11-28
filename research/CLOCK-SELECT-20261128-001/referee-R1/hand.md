# The closing knot's pairs, checked by hand

The round-one split, the counts at every pair of knots and the full sign formula in the study hold. The [decision's short sign formula](../decision.md#L18) loses a term that reverses both possible signs on six-knot starts. The [claim about the whole choice of an arbitrary knot subset](../README.md#L38) holds throughout the census and both samples. It needs a hypothesis for a closing birth with one parent under unrestricted ordinary growth.

## 1. Decisions and completions

Write \(b(x)\) for the birth round of a distinction and \(c(x)\) for its completion round. At a grown closure every distinction has two holders. For a pair with four distinct holders, the birth rule permits failure exactly when one member already has both holders at the decision round \(t=\max(b(x),b(y))\). A completed distinction can acquire no further holder. Every funded round takes every old loose distinction and a fresh distinction has one holder. At closure \(R\) every distinction has both. Thus the closing round creates no fresh distinction.

At \(R\ge2\), round \(R-1\) produced fresh distinctions because it continued. Those are exactly the distinctions completed in round \(R\). For each eligible pair, having such a member is equivalent to \(t=R-1\). A pair decided that late exists in these connected starts. Any fresh distinction from round \(R-1\) and any shared start distinction have four different holders. The latter was already complete at round zero. Thus taking the last decision among eligible pairs gives the same answer here as taking the last round with a fresh distinction.

At \(R=1\) all decisions occur in round zero. The unique closing knot takes all initially loose distinctions. Any pair of them shares that knot, so every unheld pair has a member already complete at the start. The eligible pairs decided last are precisely the whole closure's unheld pairs. They can outnumber \(K\). The grown ring of five with the closing knot on the ring (census index 5088) gives 20 versus 13. As independent later checks, the four-knot start with one knot meeting three others that each have two loose distinctions (index 61) gives 21 last-decision pairs out of 33 eligible in round two. A five-knot ring with one meeting doubled (index 2422) gives 28 out of 97 in round three. [Birth rule, hypotheses for a single closing birth and decision-round argument](../../LOCAL-COMMUTE-20261127-001/README.md#L54) · [Hand checks](hand.json)

## 2. The round-one split and the choice of knots

Write \(H\) for all knots at a round-one closure, \(h\) for its closing knot, and \(W(S)\) for *all* pairs of distinctions with four different holders in \(S\). A pair in \(W(H)\) contains either two start meetings or one distinction held by \(h\) and one start meeting. Two distinctions of \(h\) share that holder. Thus \(W(H)\) is the disjoint union of \(W(H\setminus\{h\})\) and \(K\).

Each selected pair contributes one count at each of its four cross pairs. These integer counts add over a disjoint union. In a fixed order of the knots, a selected pair contributes one to the reordering cost modulo two exactly when the two occurrences of its distinctions alternate. This follows by moving the second occurrence to the first and cancelling both. Thus the costs also add modulo two. Exchanging consecutive knots changes the cost by the parity of their cross count. Commuting means every such count is even, so the cost then gives the same sign in every order.

If the natural choice and the start knots' whole choice commute, \(K\) commutes with their summed sign. Conversely, if \(K\) commutes, the two other choices have the same count parities. At the **912 round-one members** of the 986 odd-attaining census closures with no odd whole-choice set, any commuting whole choice has even sign, including cost zero for an empty choice. Therefore an odd commuting \(K\) there would require both other choices to fail commutation. The split uses round one.

**When can \(K=W(S)\) for some subset \(S\)?** Let \(T\) contain precisely the holders that occur in a pair of \(K\). Every realizing \(S\) must contain \(T\), and whole rosters increase by inclusion. Hence a realizing subset exists exactly when \(W(T)=K\), with \(T\) itself a witness. An empty roster also satisfies this equality. The glossary's *whole-choice set* requires a nonempty roster that commutes. A three-knot start in which the knots meet pairwise, with one meeting doubled and two loose distinctions (census index 22), has \(K=W(H)\) with three pairs. Four cross counts are odd, and it has zero whole-choice sets. [Glossary](../../../publication/knotlab/INTUITIONS.md#glossary) · [Fixture](hand.json)

Let \(P\) denote the set of parents. If there are no disjoint start meetings, \(K=W(H)\). Conversely, suppose start meetings \(e,f\) are disjoint and \(|P|\ge2\). Every parent \(p\) avoids at least one of \(e,f\), so the selected pair using its distinction with \(h\) puts \(p\) and \(h\) in \(T\). If a parent avoids \(e\), that selected pair puts both holders of \(e\) in \(T\). If every parent belongs to \(e\), then its two holders are exactly the two parents and already lie in \(T\). The same argument covers \(f\). Thus \(W(T)\) includes the pair \(e,f\), which is absent from \(K\). This proves the study's equivalence for every birth with at least two parents, with arbitrary meeting multiplicities.

For a birth with one parent \(p\), let \(B\) be the knots that hold a start meeting avoiding \(p\). If \(B\) is nonempty, \(T=\{h,p\}\cup B\). Thus \(K\) has a whole-choice roster exactly when **no two start meetings internal to \(\{p\}\cup B\) are disjoint**. If \(B\) is empty, every start meeting contains \(p\), and the same test gives the empty roster. If every nonparent meets some knot other than \(p\), \(B\) contains every nonparent and the study's equivalence follows. In the census and both samples each nonparent has at least three distinctions, all already shared, and at most two shared with \(p\). The condition therefore holds. Among all 743 census starts with a single loose distinction, 739 have disjoint start meetings and four have \(K=W(H)\). Three of those four commute. The engine supplies one-parent births for loose distinctions left after the multiple-parent groups are funded. [Census and sampling definitions](../../FORBID-EDITS-20261126-001/forbid.py#L64) · [Single-parent births in the ordinary engine](../../../experiments/FRESH-COUNT-20261118-001B/FRESH-COUNT-20261118-001B-E001_free_count/freelib.py#L119) · [Counts](hand.json)

**Ordinary growth outside the multiplicity bound.** Start with three distinctions shared by \(p,w\), one by \(p,u\), four by \(u,v\), and one loose at \(p\). All four knots have at least three distinctions. The engine closes in one birth \(h\) with parent \(p\). The four pairs in \(K\) pair the closing distinction with each \(u,v\) distinction. All four cross counts are four. The subset \(\{h,p,u,v\}\) has precisely this whole choice. Yet the start has \(3\times4=12\) pairs of disjoint start meetings, using \(p,w\) and \(u,v\). The closing sign is even in all 120 orders. More generally, placing \(h,p\) consecutively gives zero reordering cost for every one-parent \(K\), so any commuting such \(K\) is even. [Counterexample](hand.json)

The difference between a loose distinction and an open distinction matters here. In a round-one, one-parent closure the start has exactly one loose distinction. Summing the start parity laws cancels every twice-held distinction and fixes this last one. In the example all 32 allowed start states set it to zero. Thus starting from parity relations whose loose distinctions are open in the joint allowed states rules out this one-parent exception entirely. The census accepts holdings by their arities and multiplicities. It includes one-parent cases. [Allowed states](hand.json)

As a separate empty control, take three meetings from \(p\) to each of two other knots and one loose distinction at \(p\). The ordinary one-parent closure has zero eligible pairs. Its empty choice commutes with sign even in all 24 orders. No subset has a nonempty whole-choice set. In the study's populations \(K\) is nonempty. At round one with a single parent the arity and multiplicity bounds put a start meeting away from that parent. With two parents, connectedness and at least three start knots give a start meeting missing at least one parent. With three or more parents, every start meeting misses a parent. The argument in §1 handles later closures.

## 3. Counts at pairs of knots

Write \(m_{uv}\) for the number of distinctions shared by start knots \(u,v\), and \(m_u=\sum_{v\ne u}m_{uv}\). Selecting one of \(K\)'s pairs means selecting a parent \(p\) and a start meeting that avoids \(p\). At \(\{h,u\}\) a parent \(p\ne u\) contributes one count for each meeting held by \(u\) and avoiding \(p\). At a pair \(\{u,v\}\) of start knots, a count requires one member to be the parent and the other to hold the chosen meeting. The exact counts are therefore

\[
C_{hu}=\sum_{p\in P,\ p\ne u}(m_u-m_{up}),\qquad
C_{uv}=\mathbf1_{u\in P}(m_v-m_{uv})+\mathbf1_{v\in P}(m_u-m_{uv}).
\]

This counts each copy of a repeated meeting. Commutation is equivalent to every displayed integer being even.

## 4. A closing knot meeting every start knot

When all \(n\) start knots are parents, summing \(m_{up}\) over \(p\ne u\) gives \(m_u\). Thus \(C_{hu}=(n-2)m_u\) and \(C_{uv}=m_u+m_v-2m_{uv}\). The second family forces all \(m_u\) to have the same parity. With all counts even, the first family is even as well. With all counts odd, \(n\) is even because \(\sum_u m_u=2E\), where \(E\) is the number of start meetings counting repeated copies. All the cross counts are again even.

Place \(h\) first and number the start knots \(0,\ldots,n-1\) in the chosen order. For a start meeting at \(i<j\), the distinction of \(h\) and parent \(p\) alternates with that meeting exactly when \(i<p<j\). Each meeting therefore contributes \(j-i-1\) alternations. Modulo two their sum is

\[
E+\sum_{i=0}^{n-1}i\,m_i.
\]

If all \(m_i\) are even this is \(E\bmod 2\). If all are odd it is \((E+n(n-1)/2)\bmod 2\). The decision's phrase “it then closes with the parity of the start's meeting count” gives the opposite sign when all \(m_i\) are odd and \(n\) is two modulo four. Two starts with one loose distinction per knot show both reversals. The engine made the single closing birth in each case. [Full formula in the study design](../README.md#L48) · [Counts and orders](hand.json)

| Six start knots | Start meeting counts | \(E\) | Pairs in \(K\) | Sign in all 5,040 orders |
| --- | --- | ---: | ---: | --- |
| Every two knots meet once | 5 at all six | 15 | 60 | Even |
| A ring of five and a sixth knot meeting all five | 3 at each ring knot, 5 at the sixth | 10 | 40 | Odd |

## 5. The named fixtures

- **Three pairwise-meeting start knots with one loose distinction each (census index 17).** The closing knot gives four mutually meeting knots. The three unheld pairs partition the six distinctions, and every knot holds one distinction from each pair. These are the three readers. Every cross count is two. Direct cancellation gives odd cost in all 24 orders.
- **A knot meeting all four knots of a chain with loose distinctions at the first knot and at the chain's ends (census index 5088).** In the census labels the first knot is \(0\), the chain is \(3,1,2,4\), and the newborn \(5\) meets \(0,3,4\). There are seven start meetings, so \(3\cdot7-(4+2+2)=13\) closing pairs. The odd cross counts are seven at \(\{5,1\}\) and \(\{5,2\}\), and three at \(\{5,3\},\{5,4\},\{1,4\},\{2,3\}\). Exactly 360 of the 720 orders have even cost. The other 360 have odd cost.
- **Hand-built rings of \(n\) start knots closed by a knot meeting all \(n\).** Each start meeting avoids \(n-2\) parents, so \(K\) has \(n(n-2)\) pairs. Every \(m_u=2\) and \(E=n\). Thus \(K\) commutes and has sign \(n\bmod2\). The pair counts for three through eight start knots were 3, 8, 15, 24, 35 and 48. The last case is one beyond the study's five ring fixtures. [Fixture results](hand.json)

For the ring of five with the extra knot there is no whole-choice set. On four simple knots, commutation equates the three possible pairings of four holders modulo two. Nonemptiness requires all three and hence four mutually meeting knots. The pattern has no such four. Among the five ring knots alone a neighbouring pair has cross count one. With the extra knot and any four ring knots, the two interior knots of the remaining four-knot chain have cross count three. For all six knots a neighbouring ring pair also has count three. In the last two cases each of the two knots has two other meetings, and exactly one of the four possible combinations uses the same third knot. Subsets of fewer than four have no candidate pair. Direct enumeration of all 64 subsets agreed. The hand-built odd choice with the newborn meeting all five is a possible prescribed closing order. Membership among the 986 requires a closure actually reached from a census start under ordinary growth.

## Reproducing the checks

The checker uses the archived ordinary engine for the explicit grown fixtures and the archived input roster for the single-loose census check. It derives eligible decisions, cell rosters, all subset equalities, integer cross counts and word costs separately. The abstract checks took every nonempty parent subset on three and four labelled start knots with multiplicities from zero through two, and five with multiplicities zero or one. This gives 42,868 choices, including starts outside the census arity and connectedness restrictions. The general single-parent subset criterion and the two-or-more-parent equivalence held throughout. Relaxing the start restrictions produced 932 single-parent cases in which \(K\) is a whole roster despite disjoint start meetings. These are counts of labelled abstract choices. [Checker](hand.py) · [Counts](hand.json)

Run from the repository root.

~~~sh
ulimit -v 1400000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python -B research/CLOCK-SELECT-20261128-001/referee-R1/hand.py
~~~
