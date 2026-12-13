# Pricing the rebuilt tens with the source chosen afterwards

**Result.** Under uniform first names there is almost surely no endless succession of the following rebuilt divisions, even with retrospective selection of the source of each tree, its size and shape, the dividing cross, the eventual target and all the intermediate losses meeting the stated conditions. The expected number of further eligible starts per specified ten-cross \(g\) is less than \(0.582\). The proof charges all eligible tens separated by the common payment together and includes actual histories with arbitrarily many other preparations. The expectation bound applies to the [explicit construction](rebuild.md) that can renew for any number of prescribed generations.

Use the following finite observations to specify the class.

1. Start at a ten-cross \(g\) as in the [all-successor price](../../FIRST-DEPARTURE-20261213-001/restart/after.md). Any direct child \(h\) is eligible if it leaves the indicated **bounded** active part of 26 names. The active part contains an ordinary five \(V\) from a single use at \(h\) of its intact supplier six, the untouched receipt \(W\) of \(h\), and the other ordinary groups of sizes four, five and six of the [constructed state](rebuild.md#the-common-history-and-its-two-old-controls), with one total. The other supplier at \(h\) was a mixed triple. The actual spent slots uniquely distinguish the five in question. Other parts and the time of this child are unrestricted. In particular the child need not be the first direct successor of \(g\).
2. In this 26 and its descendants, \(V\) must experience two safe single uses to become an ordinary triple and then a cross \(f\) spending one of its remaining names to expose the opposite pair. Its two single uses may take arbitrary legal outside partners. Keep the omission of \(h\) literal through \(f\) and require its effect there. There is at most one such \(f\) for this original \(V\): a double before its two single uses spoils the specified history, and once the third single use has actually been paid the remaining two names are separate and can only be spent together. All other service can be interleaved freely, including internal or unrelated work.
3. At \(f\) count **all distinct** observed separate tens from eligible completed preparations, excluding the touched terminal. An eligible full all-high tree has any \(m\ge3\) terminal sixes and a double on every terminal before \(f\). Different actual histories can use any physical slots or permitted ordering of those payments. Its source is any whole ordinary supplier six in the 26 at \(h\) other than \(W\), or any six issued afterwards in that family's safe draws. Thus the possible source and its subgroups need not be designated ahead of time. Require the displayed tree payments to use two names descended internally from their source: begin with its six, add a new six only at a payment using two current members, and remove any spent member. This includes all prescribed preparations and allows other such payments. A new receipt from a one-sided cross is itself eligible as a different source at its own issue.
4. Each released ten may undergo any work. Count every later loss there directly caused by \(f\) before \(f\)'s own receipt is used. It need not be the first possible test nor at one specified time. Any such later loss having the ten-cross description can start the next round. No activity or preparation is added to the actual draw.

## A cost for every eligible source

Immediately after \(h\) there are 20 non-\(W\) names in the 26. Until the indicated \(f\), or the first spoiled obligation, \(V\) remains an ordinary mixed list with at least three names. Its members can meet the ordinary \(W\) by a one-letter flip in each list, choosing their tails mixed. Other draws elsewhere do not interfere with that fact, since at every separate-list cross the surviving predicates on those other lists update separately. The complete menu of \(W\) therefore has at least nine places and its size \(c\) is even, hence at least ten. The exact hazard of touching \(W\) is

\[
             [12-30/(c-1)]/N\ \ge\ R/N,\qquad R=26/3 .
\]

There is at most one old eligible source, the other ordinary six. Safely issued sources are bounded by the number of births anywhere in the whole 26 family before stopping. For this race the safe family hazard is at most \((20+4k)/N\) after \(k\) such births. The [stopped tail sum](../../FIRST-DEPARTURE-20261213-001/restart/after.md#the-cost-after-three-such-payments) bounds their mean by \(20/(R-4)=30/7\). Thus at most \(37/7\) candidate sources are registered in expectation. Earlier failure or the payment \(f\) stops registrations without conditioning on success.

For each source whose registration is observed, let \(K\) count its safe internal-descendant births up to this stopping stage. Any intervening one-sided draw decreases its number of marked names. At internal-birth count \(k\) its safe internal rate is at most \((6+4k)/N\), disjoint from the \(R/N\) expiry hazard. Uniformly over all waiting histories its conditional tails at registration satisfy

\[
 \Pr(K\ge k)\le u_k=\prod_{a=0}^{k-1}\frac{6+4a}{6+4a+R}.
\]

The displayed tree requires at least \(9(m-1)+m=10m-9\) such paid births; in particular \(K\ge21\). Moreover **across all matches from this source** each distinct ten at the actual common split requires two distinct supplier births inside the source: one producing its terminal \(Q\), the other producing the intact six of that terminal's first double. These pairs of births are disjoint for different tens. Each first-double six is still intact in its own ten at the division, while each terminal supplier has four surviving names there. Two different such tens are disjoint actual parts and share neither supplier. The root itself cannot be a terminal of a tree with \(m\ge3\). Thus the number credited to this source, even if the observer considers alternative high trees using some of the same rows, is at most \(\frac12 K\,\mathbf1_{K\ge21}\). A ten credited to two different sources would only enlarge the sum. All possible dividing payments for this \(V\) were already reduced to at most one.

For any \(k\), telescoping the tails gives

\[
  \mathbb E[K\,\mathbf1_{K\ge k}]\le
      \left(k+\frac{6+4k}{R-4}\right)u_k .
\]

At \(k=21\) the bracket is \(282/7\) and the exact product \(u_{21}=982718373487759677/195044108178091409408\). Summing the conditional prices over actual source registrations bounds the expected number of all qualifying ten-name parts from this \(h\) by

\[
                  H=\frac{37}{7}\frac{141}{7}u_{21}
                    <0.537 .
\]

These inequalities use the simultaneous physical rates at observed prefixes. No independence between a supplier, the hits on \(V\), or its terminal tens is used.

## A new receipt at the actual common loss

At the observed \(f\) all qualifying tens are separate and disjoint from its receipt. An unrestricted later test inside any one of them must precede the first use of that new receipt. Price **all** subsequent old-meeting loss births, even before checking their omissions. Represent one ten by a virtual even six already doubled into a mixed four and a mixed six of odd combined parity. In the [supplier-rank proof](../../FIRST-DEPARTURE-20261213-001/restart/proof.md#one-additional-equation-per-supplier) its two existing suppliers now cost at most \(2/5,1/5\) probabilities of reaching two surviving original names. The ten can fund an expected \(10/2=5\) new suppliers before the new receipt's use, each costing at most \(1/5\). Starting with one part, the expected number of any future losses before this expiry is therefore at most \(8/5\). This has no restriction on subsequent internal preparations, including within a joint condition. The receipt may have other partners or be alone. The calculation applies at the split without inspecting whether this ten later succeeds.

By the tower rule, even pricing all these individual later losses the mean from \(h\) is at most \((8/5)H<0.859\). Use the [all-child bound from \(g\)](../../FIRST-DEPARTURE-20261213-001/restart/after.md) for all eligible \(h\) times in its initial family. One original start thus has conditional expected number of further eligible starts at most

\[
          \rho=\frac{59249}{87400}\ \frac85 H
             <0.582 .
\]

The eligibility of a nominated \(h\), finished \(f\), actual ten or further candidate \(g'\) is observable at its corresponding finite cut, even with the allowed retrospective matches. Summing over these cuts and conditioning anew at a qualifying \(g'\) gives at most \(\rho^j\) expected complete paths through \(j\) new generations. Repeated paths to a shared child may be counted repeatedly. A finite specified start has probability zero of an infinite such line, and a countable union permits retrospective choice of the initial start. This is a first-moment exclusion for the stated physical family of repeated rebuilding under uniform first names. An infinite line can escape this proof by a different preparation, by a different transfer from the changed predicate before its original triple is used, or by a changed cut with more existing stock than the observed 26. In particular an arbitrarily prepared other input of a true direct successor may have large conditional influence, as the [fixed-earlier-start and changed-later-cut examples](rebuild.md#what-it-costs-to-use-this-reset-under-uniform-first-names) demonstrate.

## Arbitrary preparations and common losses from the observed 26

There is a second exclusion which drops every restriction on the preparation inside the 26 and on how its next common loss \(f\) happens. It requires that \(h\) arise by three single uses shortening **an original five of the starting sixteen** to a separate pair, with the stated 26 on the other side. This includes the constructed relay. Any number of draws elsewhere can occur before \(h\). After \(h\), a directly dependent loss \(f\) can be anywhere in the 26's descendants before its receipt \(W\) is used; include all choices of \(f\). Count every newly independent prepared ten at each such \(f\) outside the receipt, with any provenance giving that ten's exact table. Count all later loss births in those tens before \(f\)'s receipt is used, as above.

Fix one of the two original fives after \(g\). While its first three touches are single uses, its survivors at sizes \(r=5,4,3\) remain ordinary mixed and share the complete menu with the untouched receipt of \(g\). At any waiting cut, write \(z\) for the other names there. A good next touch has weight \(rz\), a spoiling own double has weight \(\binom r2\), and touching that receipt has weight \(15+6(r+z)\). Thus the chance of a good next touch before a double or expiry is at most \(r/(r+6)\), for arbitrary intervening work. A given original five has at most one such third payment. Summing over the two fives bounds the expected number of eligible \(h\)'s by

\[
                    2(5/11)(4/10)(3/9)=4/33.
\]

The observed active 26 at \(h\) is exactly the ordinary mixed product of sizes \(4,5,5,6,6\) with fixed total and \(W\) one of its sixes. Its future can be counted by the virtual history of the starting even six, two doubles and a cross giving the sixteen, then the three specified relay crosses. These give an outside opposite pair in each of two divisions, leaving the 26. Freeze both pairs in this representation. For the other possible total the [virtual two-exception root](../../FIRST-DEPARTURE-20261213-001/restart/after.md) gives the other sixteen parity and hence the other 26 parity. All subsequent physical draws in the observed 26 are covered, independent of the actual history that produced this table.

Use the [nonpair rank inequality](divisions.md) for this physical virtual history, with no artificial boundary bit. It bounds the increase in the number of nonpairs by the number of suppliers reaching at most one loose name: the two frozen pairs are never nonpairs, and their two responsible suppliers stay at two and are not charged. The protected \(W\) stays at six. Among the other four old suppliers the turnover prices from sizes four, five, five, six are \(7/32,5/33,5/33,7/64\). The 20 unprotected names fund at most ten further safe births in expectation even when \(W\) has no partners outside its own six. Each new supplier costs at most \(7/64\). Therefore the expected number of all newly separated nonpair parts **outside the receipt of their separating birth**, summed over all later births before \(W\) is touched, is at most

\[
                   B=7/32+10/33+11(7/64)=3643/2112.
\]

Each eligible ten is counted by this charge. The separating birth can produce many nonpairs simultaneously, be preceded by arbitrarily many untracked operations and have any individual omission witnesses; we did not select its preparation or divide by the number of successful trials. Only the directly dependent \(h\to f\) links count for the line. The original pair separated at \(h\) cannot itself carry such a link through its redemption, as shown in the [ordinary triple argument](proof.md#keep-one-changed-predicate).

At each observed output ten apply the \(8/5\) all-loss price before the new receipt is used. Starting at \(g\), the expected number of eligible renewed starts is now at most

\[
                         (4/33)B(8/5)=3643/10890<0.335 .
\]

This excludes an endless succession of this kind by the same conditional path count. It allows all restored children in each ten and all common losses in the changed state, with **no gate topology, source list or minimum cost** prescribed for the preparations. The restriction at the earlier change is substantive: it uses one of the two original fives and the actual table of its surviving 26. A changed part containing an unbounded supply already at \(h\), further intervening causal links before a common loss, or a different kind of post-division part needs its own price.
