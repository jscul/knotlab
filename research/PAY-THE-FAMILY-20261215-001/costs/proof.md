# Two services per link cannot sustain a line

**Theorem.** Under uniform eligible first name followed by uniform legal partner, from any fixed loss in any reachable finite history, almost surely no infinite succession of the specified single-change causal links eventually has every gap at most two services of the previous loss's entire family. In fact, write $n_j$ for the number of services on the continuing descent from a fixed starting cut through its $j$-th later marked loss. This smaller count excludes all work in discarded children. On every infinite causal line, almost surely

$$ n_j-2j\ \longrightarrow\ +\infty . $$

The same deterministic conclusion holds for any infinite succession of actual dividing payments, reached or otherwise, on a descent making infinitely many visits to parts below a fixed finite size. Under a cap $B$ on **all** acting sizes along the descent, the stronger necessary bound is $\liminf n_j/j\ge 2+3/(B-2)$ for $B>2$. These are service costs, without restrictions on the cost or scheduling of the actual legal rival. [Test](../plan/family.md) · [Supplier count](../../REBUILD-SPLITS-20261213-001/mix/proof.md#a-stronger-charge-when-more-than-a-pair-separates)

## Count every part that has been put aside

Keep the fixed finite physical prefix. For counting the geometry only, freeze all other parts and retain only the subsequent services of the proposed descent, putting every passed-over child aside unserved. This is a legal physical tape with exactly the same successive menus on the descent, by independence of actual parts. A causal test on the real history still retains every real service. Label the original number of suppliers by $H_0$, including the eight-name seed. After $t$ retained services let $C_t$ count the parts in the whole frozen history and $U_t$ the parts larger than two. Let $C_0,U_0$ be the counts at the initial cut.

At the final cut the pin count gives $C_t-1\le\#\{r\le2\}$ and $U_t-1\le\#\{r\le1\}$, where $r$ is the number of a supplier's *own* original loose names. For the second inequality a supplier charged at $r=2$ already puts its own two remaining exterior names in a separate parity pair. Distinct such suppliers give distinct pairs. Subtract these from the part count and bound the other charged suppliers by those with $r\le1$. The proof works from the actual eight-name seed: every supplier has one parity equation and at most two excluded local words. Nothing requires the cut to start at an independent six. [Independent equations and the original seed](../../FIRST-DEPARTURE-20261213-001/restart/proof.md#one-additional-equation-per-supplier)

Each of the $t$ later suppliers issued six original names. To be counted in the first inequality it has spent at least four; to be counted in both it has spent at least five. Each physical service spent just two names over all suppliers. Even assigning five units free to every inherited supplier gives

$$
 4(C_t-1)+(U_t-1)\ \le\ 2t+5H_0.                         \tag{1}
$$

This holds whether a spent name was used with a different holder or with a second name of its own holder. Any supplier whose unused names depart from the descent still has those names in the frozen history. Thus an evicted supplier cannot be wrongly declared depleted. Simultaneous departures appear separately in $C_t$. Physical payments alone are counted in the $2t$ on the right.

Let $j_t$ be the number of marked old-survivor losses on this descent after the cut. Each separates at least two of the old survivors into different actual children, so $Z_t=C_t-C_0-j_t$ is nondecreasing and nonnegative. $U_t$ is also nondecreasing. A payment at a pair creates one nonpair, and a payment in a nonpair always has at least one nonpair child containing the fresh six. Substitution in (1) gives

$$
       t-2j_t\ \ge\ 2Z_t+\tfrac12 U_t-O(H_0+C_0+1).       \tag{2}
$$

If the left side stays bounded above at an infinite subsequence of marked cuts, then both integer counts on the right are eventually constant along the entire descent. From then on no pair can be paid and every payment has exactly one nonpair child. Choosing a pair would force its compulsory redemption next, increasing $U$. Thus after at most the first such choice it is always the nonpair child which continues. Constancy of $Z$ gives exactly one departing pair at each marked loss and zero departures elsewhere. The continuing size increases by two or four **at every service**. This precludes infinitely many bounded visits. The [all-lines bounded-visit theorem](../../ESCAPING-CAUSES-20261214-001/gap/proof.md) gives those visits for every infinite actual A608 line simultaneously, even one identified retrospectively. This proves the first limit. A cap of two on each whole-family gap bounds $n_j$ above by $2j$ plus a fixed initial cost, contradicting it. The gap-one assertion is deterministic already by (1): a run of consecutive losses adds a part per service but can supply only two of the four required spent slots.

## A quantitative cost if acting size is bounded

Write $s_0,s_t$ for the starting and current size. The sum of sizes put aside equals $4t+s_0-s_t$. There are $C_t-C_0$ such parts. At most $U_t-U_0+1$ exceed two, since all discarded parts still exist unserved and the active descent replaced one starting part. Any single side child has size at most $B+2$, since a continuing child of at least two must also fit in the output of a service at size at most $B$. At a cut just after a draw $s_t\le B+4$. Consequently

$$
 4t\le 2(C_t-C_0)+B(U_t-U_0+1)+O(B+s_0).
$$

Combining with (1) gives $(B-\tfrac12)U_t\ge 3t-O_{B,\mathrm{start}}(1)$ and hence

$$
 j_t\le C_t-C_0
  \le \frac{2B-4}{4B-2}\,t+O_{B,\mathrm{start}}(1).
$$

## Where a line with three services per link must spend its work

At a marked cut after $j$ links with gap at most three, let $w_t$ count the services counted in the **whole family** intervals of those links but not on the continuing descent. The intervals between successive marked payments are disjoint in actual chronological order. Thus $t+w_t\le3j+O_{\rm start}(1)$, even when an earlier cause could still act elsewhere. To allow an observation between two marked payments add a terminal partial interval of at most three services.

For the frozen descent let $E_t=\sum_i(b_i-6)_+$, where $b_i$ is the size of each put-aside child, including every child in a simultaneous division. A side pair contributes two to the shed size. A larger side part contributes at most six plus its displayed excess. Hence

$$
 4t+s_0-s_t
  \le 2(C_t-C_0)+4(U_t-U_0+1)+E_t
  \le 8t-14j+E_t+O_{\rm start}(1)
$$

by (1). In particular

$$ E_t\ \ge\ \tfrac23t+\tfrac{14}3w_t-s_t-O_{\rm start}(1). $$

At bounded visits this requires a linearly increasing excess above six names per put-aside child. It rules out every gap-three causal line eventually putting aside only parts of size at most six, irrespective of how ready those parts were to lose another meeting. If acting sizes are bounded by $B$, each positive term is at most $B-4$, so the necessary number of departures of size eight or larger is also linear in the number of services. The actually counted sibling work raises the required expense. In particular it cannot be removed from the three-service allowance when a large sibling pays early. Other sibling work after a link ends is still physically present, but does not enter that link's rank.

These estimates give necessary costs at larger gaps. A prescribed bounded repeat at three and a true mean direct-successor count already exceeding one at two are checked in the [cycle](cycle.md) and the [competing-daughter construction](forks.md). At three the same loss type can even [produce two or three disjoint fresh copies repeatedly](repeat.md) while paying all of the interposed preparation on a bounded descent.
