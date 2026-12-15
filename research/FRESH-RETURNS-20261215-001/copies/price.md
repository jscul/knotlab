# How many unused returns can coexist?

[The two links and exclusion of shortcuts](proof.md) · [Earlier release price](../../OLDER-CAUSES-20261215-001/sizes/guard_price.md)

Keep the paid start and all competitors, including work on the separated pair of X. Observe at exactly \(h=\lfloor\epsilon s\rfloor\) later services of the **whole** family of e, for a sufficiently small fixed positive \(\epsilon\). Give one credit for each distinct U with the following events in that order.

1. Its first use of R or U is the release f described in the proof, paid with a member of an unused ordinary spare six already available before e. The matched e and f tests must both work. The source must have spent at least k of its W originals **strictly before** f, or for the idle test must have spent none before f.
2. All six outputs of f have paid before J. In a separate test omit this requirement.
3. J is the third local payment in U. The complete prepayment relation and pair match the fixed J, its postpayment family receives no further service by h, and no path from e can avoid f.

Let Z count credits. For \(k=1,\ldots,6\), set \(m=\lceil k/2\rceil\), and set \(m=0\) for the idle test. Then with constants independent of s (along the chosen preparations),
\[
 \mathbb E Z=\Theta(s^{1-m}),\qquad
 \Pr(Z\ge c s)=\Theta(s^{-m})
\]
for some \(c>0\). These statements include the full-use requirement on f. For the idle test, one may even require W untouched to the common rank. For the test with no spending requirement at all use the idle lower bound and the trivial upper bound.

## Upper bounds, including the shared cost

Before any successful f, every earlier payment involving a W descendant must be internal to W's descendants, by the [backward filling argument](../../OLDER-CAUSES-20261215-001/sizes/guard.md#which-changes-can-work-after-the-six-has-been-spent). All alternatives to e and all targets in the displayed class obey this same restriction. The first m services involving W must therefore have stayed private. Until m services have occurred, at most fourteen such slots are present. Prior to each required private service they must be in the continuing large part on every still viable prefix, by the cited calculation. There are always at least a constant times s untouched ordinary spare names in that part if \(\epsilon\) is small enough. Thus a required private payment has chance at most \(C/s^2\) per global family rank. Summing over at most \(h^m\) possible rank lists gives a **common event** Q of probability \(O(s^{-m})\) necessary for even one success. For m zero Q is certain. Since \(Z\le L{\bf1}_Q\), the upper bounds follow. Even allowing all later f and subsequent delays leaves the same upper order on the expected count, by the cited all-time estimate and one eligible J per U.

## Lower bounds with every competitor

Fix one prospective index i, with no preference in the drawing. Divide h into a fixed number of successive intervals of lengths proportional to s. Reserve the bounded number of slots used in the comparison, including two additional ordinary spare groups, the display of X and O, the R and U of this index and W. Add the new slots in these local steps to the protected list as needed. In the other draws require no payment touching this bounded list. This has conditional probability at least \(1-C_1/s\) at each intervening rank, and hence costs at most a constant factor over all h ranks. No restriction is placed on how the remaining work is ordered. Every condition here selects histories for the estimate only.

* In each of the first m intervals require one assigned disjoint double of the six W names and no other service of their descendants. Its probability at a particular rank is at least \(c_1/s^2\) since the total size stays at most \(s+4+4h\). For \(m=1,2\) take two unpaid W letters opposite to ensure mixing. Use the first double's issue to restore the meeting with \(U_3\), exactly as in the [partial-use comparison](../../OLDER-CAUSES-20261215-001/sizes/guard_price.md). For m zero use W itself.
* In the next interval spend \(R_1\) with any member of an intact ordinary spare other than the reserved ones. In four further intervals take a single of F with a new intact spare, then redeem the last pair in the next interval. Each of the first five designated payments has at least \(c_2s\) legal pairs to choose from, by ordinary mixing at the common total. Each draw therefore has at least \(c_3/s\) chance at its prescribed rank. The independent pair pays at probability \(2/N\) with N the current family size, also at least \(c_4/s\). The whole new issue of f is now spent. In the variant with no such requirement it may simply remain idle.
* In three last intervals make the two specified old doubles and one specified cross in U. The actual local sizes are 6, 10 and 14. Each specific pair costs at least \(c_5/s\) at a prescribed rank. Keep the whole eighteen idle thereafter. Actual payments elsewhere do not touch them. The reservations for the comparison keep all other physical inputs available on the f rival throughout the test.

The sum over possible ranks in each interval is disjoint because all other touches of the designated set are excluded. Thus each W double costs order \(1/s\) and the remaining fixed number of stages together cost a positive constant. The same argument guards the earlier watch, its matched input and the spare for an alternative f. A particular i succeeds with chance at least \(c_6s^{-m}\). Distinct i require distinct actual payments f and distinct actual J in separate U families. Sum expectations over all L without any independence assumption. Finally,
\[
  c_7 s^{1-m}\le \mathbb E Z\le c s\,\Pr(Q)+L\Pr(Z\ge c s).
\]
Take c sufficiently small. This proves the lower probability as well as the mean. In particular the order \(1/s^2\) result for full turnover of W arises from a shared difficulty. An event of order \(1/s^3\) can give linearly many fresh returns together.

The whole process with unrelated parts present gives exactly this internal family drawing at its service ranks. The result is for the common rank h of that family, not an adaptively selected time for each copy. Their subsequent family histories are independent at h since their actual parts are separate. Their earlier causal paths are not independent. All returned J's have been counted before asking whether growth can restore the original preparation.
