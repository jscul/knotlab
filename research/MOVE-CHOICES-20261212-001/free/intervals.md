# Spending old groups a few at a time

**Claim.** At a finite observed stage register $b\ge1$ consecutive four-name residual groups in a sender with the specified suffix guards. Arbitrary later legal births can be interposed, including births on already modified groups. Under either draw rule,

$$
 \Pr(\text{every registered four has an internal pair as its first use}
       \mid\text{the registered state})
 \ \le\ \binom b{\lfloor b/2\rfloor}^{-1}
 \ \le\ (b+1)\,2^{-b}.
$$

To qualify, a group must actually be touched. Full within-group replacement, in any order and with any choice of pairs, requires this event. A fixed collection of intact names need not remain untouched throughout the pass. The bound uses the original groups' joint sections and the manner in which their names can be spent. [Sender at the start of replacement](../replacement/proof.md)

## A consecutive run of still unspent groups

The original guards on residuals $R_i$ with terminal six $U$ are $M(U)$ and $M(R_i)\lor q_{i+1}=0$, where $q_i=1+p(R_i)+q_{i+1}$ and $q_d=p(U)$. The expression $q_0$ enters a fixed parity condition or couples to the exterior. Take any consecutive run of the registered four-place groups and hold the rest fixed. Changing a constant four to a mixed four of the same parity can only help. Once all groups in the run are mixed, each guard inside it is satisfied. A guard earlier than the run depends on the run only through its total parity. Later guards have no dependence on it.

Both properties survive **every sequence of births avoiding the names of this run**. Indeed at a fixed exterior the updated predicate conjoins over the two old orientations, with the run held unchanged in both. This preserves the relaxation at a given individual parity and the invariance on the fully mixed sector at a given combined parity. Starting with any supported assignment, change each group in the run to a mixed word of its previous parity. Thus at least one total on that sector is supported. In a run of $h$ groups any two of the $4h$ names can flip together at that total. For marks in different groups keep their three-letter tails mixed and fit either parity. For marks in the same four take opposite marked bits and fit the total with the other two positions. The two words agree everywhere outside those two names. This proves that each whole run lies in a single current complete component. Other parts can have split or been modified without respecting the former full sender.

## The next first use

Suppose $i$ original fours have been touched. The $n=b-i$ pristine fours form $a\le i+1$ nonempty consecutive runs of lengths $h_1,\ldots,h_a$. A good next touch of the pristine names is an internal pair of the *same* pristine four. A touch involving two different original fours spoils both as candidates for this event.

Under uniform first eligible name followed by uniform partner, let $N$ be the number of eligible names. At each potential draw, a first name outside these $4n$ cannot give a good touch. A first name in a run of length $h$ has at least $4h-1$ legal partners, of which at most three give a good touch. Every one of the $4n$ names is eligible and choosing it first guarantees a touch. Therefore

$$
 \frac{\Pr(\text{good at this draw})}{\Pr(\text{touch at this draw})}
 \ \le\ \frac{1}{4n}\sum_{\nu=1}^a
                     \frac{4h_\nu\,3}{4h_\nu-1}
 \ \le\ \frac a n .
$$

This lower bound on the denominator counts only the possible first names *inside* the runs. Nothing requires an outside first name to have a partner inside. Under uniform legal pairs there are at most $6n$ good pairs. There are at least $\sum_\nu\binom{4h_\nu}{2}\ge6\sum_\nu h_\nu^2\ge 6n^2/a$ touching pairs. These pairs lie in disjoint run supports even if several runs share one physical component. Thus $a/n$ works for this weighting as well.

The conditional bound at each global draw extends to the first subsequent touch by summing over waiting histories. If there is no such touch the pass cannot complete. After a good draw exactly one pristine four has been touched. For $k=\lfloor b/2\rfloor$, multiplying these conditional upper bounds gives

$$
           \prod_{i=0}^{k-1}\frac{i+1}{b-i}
              =\binom b k^{-1}.
$$

This already bounds success through the first $k$ distinct groups. Completion of the second pair in any touched four was left entirely free in the estimate. The proof equally applies to another family satisfying the two consecutive-sector properties proved above. Merely dividing names into blocks and allowing unrelated changes does not supply them.

## Indexed attempts and retrospective choices

More generally suppose at index $j$ a specified nonanticipating procedure can register at most $a_j$ candidate launches, each with at least $b_j$ such consecutive fours. If $\sum_j a_j(b_j+1)2^{-b_j}<\infty$, then almost surely only finitely many indices have even one successful launch. Enumerate the registrations at index $j$ as they occur. Their histories need not be independent. A registration which never occurs has no success. The preceding conditional bound at each one, followed by a union bound and summation, proves the claim.

In the [prescribed delayed calculation](../../COMBINE-CHOICES-20261212-001/direct/question.md), side zero at report $j$ has depth $2j+2$ and contains $b_j=2j+1$ interior fours $R_1,\ldots,R_{d-1}$. These fours are present on both the active and disabled sides. Keep a fixed finite physical starting match and a fixed numbering of each fresh output. Even allowing a choice of the input word after seeing the run, there are at most $2^{j+1}$ named prefix prescriptions through the next comparison's immediate uses. Each such prefix can specify at most one physical launch. Once a pair's two physical names are given, it can be paid at most once. Its actual birth identifies its fresh positions. Iterating identifies the common births and prescribed decisions for that word; the public values, interim values and choices at forced sends are determined by it. Interposed births cannot produce a second occurrence of the same physical pair.

One can register as soon as the side-zero growth for report $j$ has finished, before paying that report. The four-place receiver adds just an earlier guard. Checking the full starting section and availability of the $b_j$ interior fours is a present test. An absent required input, or failure of that section, gives no qualifying launch. The nominal delayed time need not be known to test success. After registration, any ordering, gaps, and choice of pairs within those original fours are admitted by the bound. In particular the sum over $j$ is bounded by a constant times $\sum_j (j+1)2^{-j}$. For each fixed physical starting match, almost surely there are only finitely many successful indexed turnovers of this kind on *any* of its matching binary prefixes. The countable finite starts can all be covered on one event of probability one.

The prefix count uses the specified producer and slot correspondence until the launch, including any earlier stipulated turnovers. One may use any fixed finite collection of such conventions, or the more general registration-count condition above. A different number of trials at arbitrarily late physical times, or a fresh choice of old roles made after seeing their survival, needs its own count. Every fixed finite length can in fact recur among arbitrarily many separate attempts under first-name weighting. A relay that starts spending the interior fours before any qualifying joint section of them exists can also evade this particular test. [Finite occurrence theorem](occurrences.md)
