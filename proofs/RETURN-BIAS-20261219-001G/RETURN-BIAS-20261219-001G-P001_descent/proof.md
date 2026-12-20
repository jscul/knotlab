# Following one succession without choosing its future

**Theorem.** Start from one eight, or from an observed part at a finite cut. Draw every payment by the full original law. Follow one child of the current part after every local payment, making the choice by a rule fixed in advance that can use all observations so far. For **each** such rule, almost surely one of these holds.

1. Eventually it follows the largest child forever. It has the ordinary growing supply and the [late law for the two kinds of release](../../RETURN-BIAS-20261219-001B/RETURN-BIAS-20261219-001B-P001_limits/proof.md).
2. It visits the same independent mixed even six E infinitely often. These visits account for a positive lower fraction of all visits below a fixed size K. At those E entries, every fixed finite observation of the following family's own draws has the fresh E frequency, even on an infinite subsequence selected at entry from the observed past.

The first alternative concerns one old part. It allows continuing changes in size, organization and future prices. The second alternative removes extra information from the local starting **table**. Neither says that the time of arrival, the other families or the observer's record has been erased. Growth itself has no instruction to follow a particular child.

The structural dichotomy and positive fraction still hold if the choice at each division may use up to r further services of the entire family just divided, for any fixed finite r. The frequency claim can fail even at r=3. The almost-sure set may depend on the rule. This is not a simultaneous assertion over arbitrary selections made in hindsight. [Registered comparison](../../../research/RETURN-BIAS-20261219-001/descent.md)

## Why the two alternatives exhaust the possibilities

Use the [bounded-visit theorem](../../../research/RENEW-CAUSES-20261213-001/renewal/bounded.md) on **actual divisions**. Choose its fixed K large enough to exceed six. From every finite cut, pruning a child under K and all its descendants leaves only finitely many services with two retained children. Increasing K preserves this conclusion. If selected sizes are eventually at least K, after another finite cut the rule must take a unique largest child at every service. The [largest-child result](../../../research/RENEW-CAUSES-20261213-001/escape/proof.md) gives an eventual persistent ordinary collection, with size tending to infinity. Apply it simultaneously from the countable finite cuts using one tie convention. No conditioned draw is required at the last exceptional service.

For the other case, count visits with size less than K, once per part on the chosen descent, including parts resulting from payments that did not divide. Here is the key uniform estimate. Given a visit there is a fixed δ>0 and a fixed integer L such that with conditional probability at least δ either an E occurs in the next block of L visits **including this one**, or the block has fewer than L visits in all. Count visits, without an upper bound on elapsed global draws. We prove this including the delayed case.

Number the small visits j. For a visit let Qⱼ be the cut r family services **after** its beginning, or infinity for an absent visit. For r=0 this is the visit itself. Each Qⱼ is an observation time. For a candidate part, by that cut all ancestral choices leading to it are known, since its r family services also count within each ancestral family. Check the count of qualifying ancestors there. The Qⱼ increase, since at least one service was needed to reach each subsequent descendant. At Qⱼ the entire family of the small visit has at most B=K+4r names. It can consist of several parts and no matter which selections are still pending, the following estimate covers them all.

### A positive chance from every such family

Use the finite preparation and clean growth estimates of [restarting from a bounded family](../../../research/RESTARTING-SIXES-20261214-001/purge/proof.md) and [clearing a small part](../../../research/CHOOSE-A-PART-20261215-001/clear/small.md). Only their statements about the actual process are needed. There is no hypothesis about how a changed earlier payment would replay.

Mark all current names in this family. In parts made of marks pay two marks. Where the newest intact six still meets marks, pay one of its names with one mark. A fresh six must mix and its only further occurrence in the local predicate is through its parity, which is determined by the other names and the total. Thus this cross requires both values of the paid mark at the same other marks. The surviving five and the new six are ordinary mixed groups sharing only the total with that remaining predicate. With a choice of mixed fillers each stays together with the other ordinary groups. Detached parts with marks only are processed in turn. Each payment consumes at least one mark. Within B family services the outputs are isolated whole issues, necessarily E by the [fixed-sign result](../../../research/ESCAPING-CAUSES-20261214-001/sample/check.md), and ordinary parts with at least two groups of sizes five or six.

Now serve each waiting E once. It leaves an ordinary four and six at odd total. In every ordinary part cross two groups of size at least four, taking the latest six and the five from the preceding six once available. This increases W=Σ(s−2) by two each time. Starting with two fives would leave two fours and a six, in which case use one four with the six once to supply a five. No pair is shed. Reach W above 2K and the fixed clean-growth threshold. A finite deterministic m(B) bounds the number of prescribed payments including the clearing, since there were at most 5B names after clearing. For example use B+5B(H+3) with H an integer larger than both thresholds.

At each family service, at total family size v a specified ordered pair in a part of size c costs 1/[v(c−1)]. Thus a lower bound for completing the prescription is (B+4m)^(−2m), independent of the competition outside this family. This is the chance **allowing all outside draws**, since the next family service occurs almost surely and the family is unchanged until then. The event supplies a bound, never an instruction to the actual drawing.

The clean-growth estimate gives each resulting large ordinary part conditional probability at least 1/2, on increasing H if needed, to keep Wᵢ≥(W₀+i)/2 after i local services and never spend two names outside the tracked groups. This is the stopped estimate of the cited proof starting with zero exceptional stock. Hence the continuing part stays above K. From the outset every child put aside there is either E or an opposed pair P, by the two-restoration calculation on ordinary groups and on one guard with an ordinary payer. The separate futures are independent in their service ranks. Thus δ=(B+4m)^(−2m) 2^(−5B) suffices.

On this event any chosen descent either enters E, chooses P and therefore E at its next service, or continues above K. This includes visits in any family already present at Qⱼ. In particular every descent goes through the prepared ordinary parts before a further reset is needed. All the names present at Qⱼ, including those in siblings, have paid by then. At most r services preceded Qⱼ from the start of the visit, at most m more are prescribed, and an exit from continuing growth to P uses at most one further small visit before E. Take L=r+m+4.

### Counting the visits

Partition the selected small visits into consecutive blocks of length L. Record one if the block contains E or is incomplete, including entirely absent blocks. Starting at visit j this indicator is known by Q_{j+L}, using the whole history at infinity. Its conditional mean at Qⱼ is at least δ. For b consecutive full blocks the conditional chance that none contains E is at most (1−δ)^b by successive conditioning, allowing any initial visit index. Subtract the conditional means on the disjoint blocks. The centered sums divided by the number of blocks tend to zero almost surely. Indeed the differences are bounded, so weighting by reciprocal block index gives a martingale with summable variances, and summation by parts gives the assertion. On infinitely many visits every block is full. The lower limiting fraction of E among the small visits is at least δ/L. The bound is deliberately small. Even among services of the selected parts alone no such positive lower fraction is guaranteed. At stage k follow largest until the cumulative E fraction is below 1/k after at least k services, then take the next available E or P. Both waits are almost surely finite. This gives infinitely many E visits with zero lower fraction among all services. [Independent structural proof and controls](../../../research/RETURN-BIAS-20261219-001/reviewG/report.md)

## What is inherited at the repeated entries

For immediate choices, take any predeclared class of observed E entries, including direct old releases, new sixes, or arrivals by paying P. The class can use the entire earlier history. The future **whole family** in its own service order, with slots matched at entry, has the fresh E law by [factorization and the service allocation](../../RETURN-BIAS-20261219-001A/RETURN-BIAS-20261219-001A-P001_joint/proof.md). For a fixed test of its first k services, subtract its expectation under that law. Number entries in this class in order. At every kth such entry the previous statistic of that residue class is known. At least k services within the previous family have occurred. These centered bounded statistics have conditional mean zero at their own starts. Assign zero at absent starts and use the preceding martingale average by residue class. Thus on infinite recurrence the empirical test frequency tends to its fresh value. Finite histories have a countable description after matching slots, so all fixed finite lists are covered. No independence of overlapping families is assumed.

In particular after the first double an E family has a four and a six in one part. The second service crosses them with probability p=24/45=8/15. Its chance of the first old-six return on service three is 16/455. Neither answer detects how the E was reached. This comparison does not condition the next draw on a future visit, nor does it include actions of a history-dependent observer in the measured family.

Both regimes are realized. Always choosing a largest child gives the first. To keep seeing E, take a designated type of release as soon as available and otherwise follow largest. If the requested type never came, this would agree with a largest succession forever, contradicting the positive late rates. The same argument restarts at every observed cut, including a wait decided by the past. A rule can even encode earlier responses in which route it next requests. That record belongs to the rule. The actual local input at E does not depend on which route was requested.

## Three services of advance observation change the measured answer

First take the [simultaneous opposed pairs](../../RETURN-BIAS-20261219-001F/RETURN-BIAS-20261219-001F-P001_delay/proof.md) at whole size 28. Call them A,B before inspecting anything later. If the next three services of this family all go to A and its last is a cross, select A. Otherwise select B. Each pair first issues E and then has two further services in this test. The allocation event has probability (2/28)(6/32)(10/36). It is independent of both internal sequences. On that event a selected cross occurs if either independent test succeeds. Otherwise the unselected A outcome has no bearing on B. The measured probability is

    p + (2/28)(6/32)(10/36) p(1−p) = p + 1/1080.

This bias can even persist in the average of **all** E entries on one descent with this observation allowance. Start an attempt at an E observed without looking ahead. Accept any first pair. Watch for the following four roles on successive family services.

| Payment | Required pair of groups | Groups left before any separation |
|---|---|---|
| 2 | four with six | 3,5,6 |
| 3 | five with the latest six | 3,4,5,6 |
| 4 | four with the latest six | 3,3,5,5,6 |
| 5 | the two triples | two P together and the remaining ordinary part |

Each step uses every pair price. The chance of the complete prefix is q=(24/45)(30/91)(24/153)(9/231)=128/119119. At the first failure choose a new E or P if available, otherwise take largest until one appears. If P, pass to E at its next service. Start the next attempt there. In this convention any available E counts, with a fixed priority on ties. No smaller part has been selected on a successful prefix before the final fork.

At success apply the same three-service choice at family size 26. Here the allocation probability is (2/26)(6/30)(10/34)=1/221. In the chosen pair's family wait through its E's second payment before seeking the next attempt. No intermediate choice is needed there, since no split occurs before or at that second payment. Even if all three inspected services went to the chosen family, the next attempt still starts beyond the inspected past. All waiting rules end almost surely by the largest-child argument.

Every attempt supplies its initial E, with mean cross answer p. Only successful attempts supply one extra E, with conditional mean p+p(1−p)/221. By the next ordinary attempt all these observations are resolved, including the initial cross if the attempt failed. Center the bounded counts and totals by their conditional expectations at each attempt and take their averages. Dividing gives a limiting cross fraction over **all** entries of

    p + [q/(1+q)] p(1−p)/221 > p.

The three-service observation changes the selection of a daughter. No payment was changed. A structural need to revisit a given table therefore does not guarantee unbiased sampling of its future when the choice can inspect that future.

[Independent proof for observed entries and the long-run bias](../../../research/RETURN-BIAS-20261219-001/reviewStats/report.md)
