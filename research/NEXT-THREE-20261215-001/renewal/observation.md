# Why nearly a linear number of later births is necessary

**Theorem.** Under the unchanged law and uniform eligible first name then uniform legal partner, grow freely from the seed to birth \(n\), with \(N=8+4n\) names. Let \(S_n\) be the available relation up to renaming, \(B_n\) the multiset of current permission-part sizes, and \(F_H\) the next \(H\) payments in order with correspondence **only among names on that later list**. Opening payers have no earlier match and can appear only once. Even with the later fresh slots ordered and the two successive payer roles distinguished,
\[
 I(S_n;F_H\mid B_n)=O_\delta(\log N)
 \quad\text{whenever }0<\delta<1,\quad H\le N^\delta .
\]
In fact the same bound holds without conditioning on sizes and with the entire earlier history in place of its unnamed relation. At \(H\le N/(\log N)^{40}\) the information is \(o(n^\theta)\) for \(\theta=0.30406275\ldots\). The [linear observation](../../PAY-THE-FAMILY-20261215-001/early/linear.md) attains at least \(c n^\theta\) even given \(B_n\), at \(H=18N\). Thus the power of \(N\) required for that many bits is exactly one. The logarithmic gap and any constant at a linear horizon remain open.

The [separate estimate](../short/proof.md) charged large families one by one. Here we hide which earlier families supplied even their long later lists. The key is that a rejected candidate partner can be counted in an exact simulation even though it leaves no trace in the observed list.

## What a local calculation has to know

Take \(L=\lceil C\log N\rceil\), with \(C\) large enough for opening error \(O(N^{-6})\). The [private predicates lemma](../short/branches.md#splitting-the-opening-description-at-one-physical-block) gives the following description simultaneously for the parts of size \(s>L^2\). Each is a product of private tests on disjoint lists of at most \(L\) names, subject to just one further condition fixing the total modulo two in the missing words. For large \(N\), \(L^2>20L\). Take each such opening list as a separate initial group for the simulation. If a part has at most \(L^2\) names, take the entire part as one group and use its exact law.

In a large part retain those local predicates. A payment within one list changes just that predicate, adding the issue. A payment across two lists requires both values of each spent name within its own list, so updates the two predicates separately and makes a new list with the ordinary mixed-six condition. In both cases the combined total changes by one. This is the exact missing-word update since in the two old fillings the two spent letters sum to one plus the sum on the issue. Names in a new list are kept with the first payer's initial group. No predicate therefore needs joint storage in two initial groups.

As long as there are many untouched lists, **the combined total need never be consulted to decide a payment.** A name is changeable when both values work at one fixed setting of all its other letters in that private predicate. Every untouched opening name is changeable since it was able to meet outside its list. All changeable names form the main part. Two in different lists can meet by taking both local changes, and completeness of actual menus then puts all of them together. No other name can meet outside its list. For payers in one list, the local two-letter change suffices to decide permission because a separate untouched list can fit the total either way. Thus for a payer outside the main part compute all its partners in its own list. These facts include old and new names in parts already separated off.


## An equivalent drawing except for bounded errors

By monotonicity take \(H=\lfloor N^\delta\rfloor\) or \(H=\lfloor N/(\log N)^{40}\rfloor\). Fix an integer \(K\) as below. Give every opening name \(b=6K+1\) potential places, including its own, with the remaining places initially blank. They belong permanently to that opening name's initial group. Each time a first payer in those places acts, write the new issue on six never-used places of the same opening name. A paid place goes blank. This is bookkeeping only.

Draw \(Q=2bH\) independent rows **before** using any of them. Each chooses a uniform first place among the \(bN\) places. In a large opening part it also proposes \(q=\lceil100b\log N\rceil\) independent uniform places of that opening part, with replacement, whether or not needed. Give each row independent random numbers for any private draw. Process rows in order.

* At a blank place nothing happens.
* A live first payer in a small opening part uses an exact uniform partner in its current part. Outside the main part of a large family use the private partner rule above.
* On the main part take the first proposal that is another live changeable name. Given a successful proposal this is exactly uniform over the legal partners. If no proposal works, count an error.

Until an error this can be coupled to the intended law by extending the proposal list if needed. A live row chooses a uniform currently eligible name. Before the \(H\)th payment its chance to be live is at least \(1/b\), since the population never falls below \(N\). Thus the probability of too few payments without any error is at most \(\exp(-H/4)\) by comparison with a binomial of mean \(2H\). For this comparison extend the live indicators after any failure with independent indicators of probability \(1/b\).

In each large opening family the number of first-place rows there is binomial of mean \(2bHs/N\). The probability it exceeds \(s/(8L)\) is at most \((16 e b L H/N)^{s/(8L)}\). In either regime summing this over all large opening parts costs \(O(N^{-6})\) for large \(N\). At most two lists lose their untouched status per service. Hence at least \(3s/4\) untouched names remain there, with many separate lists. The probability a main search fails while these conditions hold is at most \((1-1/(2b))^q\) per row, totaling \(O(N^{-6})\). This estimate is conditional on the past, without conditioning on future row counts.

## Why the order can be put back without the opening

Connect two rows for the simulation if they consult any one common initial group. Include every proposed place, even at a blank first place and even after an accepted proposal. This definition uses only the rows and the opening, before their order is read. Given the opening, each of the at most \(q+1\) places of an independent row has uniform marginal on all places, or a subprobability bounded by it if omitted for small parts. Indeed the first place selects a family proportionally to its size. Therefore a row hits a specified initial group with chance at most \((q+1)L^2/N\).

If any connected set contains at least \(K\) rows, some \(K\) distinct rows can be listed with each after the first touching the preceding union. A union bound over ordered choices gives
\[
 \Pr(\text{such a set})\le
 Q\left[\frac{QK(q+1)^2 L^2}{N}\right]^{K-1}.                    \tag{1}
\]
There is no independence assumption on the consulted places within a row. On the complementary event no opening name can run short of places, since all its issuing rows belong to one such set.


For a completely defined approximation on **all** draws, write a blank tape of the indicated length for an oversized component, use blanks on invalid local steps, and use a fixed trivial simulation on a bad opening. For other rows use the local rules even if a global untouched-count check would fail. Compute within each connected component in its internal row order alone. The local rules do not need the interleaving. No test based on the success of the global simulation affects this construction.

Condition on the opening, the unordered rows (with independent tie breakers), and the internal order in each component. All interleavings of the component row lists are equally probable since the original rows were independent and identically distributed. In each component keep just its tape of blanks and payments, marking a payer as an old name or by its own local earlier issue and slot. No new name can pass between components. A histogram of these tapes suffices to draw the entire approximate observation: uniformly interleave the lists of the given lengths, translate local slots into the interleaved ordering, erase blanks and take the first \(H\) payments. If too few remain return a fixed failure symbol. Identical tapes may be given arbitrary separate indices for this shuffle. Its law depends only on the histogram. In particular no family identifier, size order or interleaving of hidden families is supplied. Uniformly shuffling **after** retaining only successful payments would lack this justification.

## Error and information costs

For fixed \(\delta<1\), take \(K>1+5/(1-\delta)\) fixed. Equation (1) is at most \(N^{-3}\) for large \(N\). For the longer horizon take \(K=\lfloor0.14\log N/\log\log N\rfloor\). The bracket is then at most \((\log N)^{-32+o(1)}\), so the same error bound holds. These estimates include unproductive rows. On the joint good event the first \(H\) real payments agree exactly with the unrestricted law. All failures together have probability \(\epsilon=O(N^{-3})\).

There are at most \(K[1+(6K+1)^2]^K\) tape categories of lengths below \(K\). Arbitrarily long all-blank components can instead be pooled as individual blank rows by the same shuffle, or one can use a single separate count of their total length. The cost of the histogram is at most the number of categories plus one, times \(\lceil\log_2(Q+1)\rceil\). This is \(O_\delta(\log N)\) for fixed \(K\) and \(N^{0.28+o(1)}\) for the longer horizon. The approximating tape is conditionally independent of the opening given this histogram. Passing back to the actual observation costs at most \(h_2(\epsilon)+O(\epsilon H\log(N+H))\) bits by recording disagreement and, only there, the exact tape. These bounds also hold conditional on any reported function of the opening, averaged over that function. In particular the earlier size list costs no extra information. This proves the theorem.

The conclusion concerns one specified anonymous list. A measurement with correspondence to earlier names can be much stronger. A single prepared distinction between alternatives [can already be visible on a shorter interval](../short/control.md).
