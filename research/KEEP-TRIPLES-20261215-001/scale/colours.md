# What a large imbalance costs

[The small side](weight.md) · [Paying once](pool.md) · [Earlier separation estimate](../../RENEW-CAUSES-20261213-001/renewal/bounded.md)

A single branch can contain most of the names which could leave a waiting triple. If even its smaller side has many names, a cross between the two sides has a large rate. We pay for this **once in a part**, even if many earlier losses can still be used there. We do not multiply an unbounded price by a number of possible explanations.

### Tests on physical knots

Work on the actual history. Follow parts containing at least one live C or G as described in the [account](pool.md). Within a part run the following tests at each physical double, meaning a payment whose two available names are at one physical knot v, whether or not this double is a causal link. Start them **before** allocating the resulting parts.

* Give all other available names one colour, except for names at v itself, which are neutral. Give the newly issued six the second colour. Try both assignments to each future double at v in chronological order on the ancestry of the part followed. This takes at most four tests because there are at most four unspent neutral names after the first such payment, or six for the original eight, in which case allow eight tests. Indices are upper allowances, so they need not all be used.
* A draw using both colours ends that test. In all other cases the new six gets the colour of a nonneutral payer if present, or its assigned colour on a neutral double. At a division pass the test to each followed daughter with both colours present. Drop it elsewhere. If later a neutral double starts a new second colour in a part that has lost one, that double starts fresh tests there.

This is the [two-colour argument](../../RENEW-CAUSES-20261213-001/escape/proof.md#two-sides-of-one-physical-supplier) localized to actually followed parts. For clarity, a payment using one neutral and one other payer cannot start a new component after v is removed. Every creation of a second side requires a double at v. Different components already present can merge but cannot be pulled apart in the physical graph with v deleted. To see coverage at a later cut, colour the physical components there on deleting v according to the desired division. Trace the part's ancestry back to the last appearance of both colours from a part with at most one. All nonneutral predecessors can be coloured by their final physical components, including the ones subsequently spent. No payment on this ancestry can have joined opposite colours, and no step of division can have created a previously absent colour. Orient the two colours at the introducing double so the new six gets the second. Its list includes the later neutral choices actually required. Starting at a J, the sixteen have all names on the two crossed issues and their common new issue. They lie on one physical block, so after deleting any one physical knot all remaining nonneutral names there have just one colour in any such division. The separated pair also lies at just one knot. Thus the initialization is empty. The same argument applies on restarting at another such J. No observation in this construction directs a payment.

### A small running charge

In a test let x and y be the two positive colour counts in the part, \(\nu\) the neutral count, \(m=\min(x,y)\), \(c=x+y+\nu\). Take
\[
 B=m+6\nu,\qquad f(B)=(5/4)^{-144}((5/4)^B-1),\qquad
 Z=\sum f(B)
\]
over all live tests. The potential is nonnegative and superadditive in B. The sum of the B values in the daughters is no larger than the B value after the payment before division. Thus following all required daughters, including a newly activated guard away from the candidate, cannot increase a test's charge beyond this provisional figure.

During any one continuing test, a payment involving a neutral cannot increase B. A gain requires two inputs from the strictly smaller colour and adds at most four. A cross kills the test at rate \(2xy/(c-1)\). The ratio of the possible gain rate to the killing rate is at most \(1/2\). When a gain is possible \(B\ge2\), but for a small B the subtraction of 1 in f must still be respected. In fact,
\[
 {m-1\over 2\max(x,y)}{f(B+4)-f(B)\over f(B)}
 \le {1\over2}\,{m-1\over m+1}\,
       {(5/4)^4-1\over 1-(4/5)^m}.
\]
The ratio of \((m-1)/(m+1)\) to \(1-(4/5)^m\) is at most \(103/100\). Check \(m=1,2,3,4\) directly (the largest ratio is \(125/122\) at three). From five on \((5/4)^m\ge(m+1)/2\) by induction. Thus the right side is at most \((103/200)(369/256)<3/4\). With ties there is no gain. Hence existing tests collectively lose in conditional drift at least
\[
                   \frac14\sum {2xy\over c-1} f(B).
\]
Terms in the sum refer to the part of their test. A new test costs at most \(f(42)\) since the new colour has six and at most six neutrals remain. The total physical-double rate in one part is at most \(7c/(c-1)\le14\) since no physical knot holds more than eight available names. Including up to eight tests each, the positive drift from all introductions per followed part is at most
\[
                 112(4/5)^{102}< 2\cdot10^{-8}=\eta .
\]
This is a per-part rate. Starting one test at every new knot instead would not establish that bound.

### Paying all simultaneous deficits

Consider a C with deficit and \(q=c-t\ge146\). At the physical knot v through which the large branch attaches to P, remove v. Group all components away from P in one colour and the P component in the other. Then \(x=t-\nu,\ y=q,\ \nu\le6\). Since \(t>3c/5\), we have \(x\ge q\) and \(x>(c-1)/2\). There is a live test for this division. Its contribution to the last negative drift estimate is at least \(q f(146)/4>.38q\).

Associate the deficit with this particular test and orientation. Every other C assigned to the **same** test is on its smaller side. Their candidates are distinct physical groups, with at least three names each. Their aggregate charge is at most \(.819q/3\). This is smaller than the amount just paid. Summing, if M is the number of parts followed and the last sum ranges over the actual live C registrations,
\[
                     LZ\ \le\ \eta M-\sum b_{\rm large}.
\]
This uses all physical doubles for the expense and the actual competitions with the two colours for the saving. The chosen paying pairs in the earlier [long wait](../../REMAINING-PART-20261215-001/scale/wait.md) were legal. The many competitors that could have interrupted such a wait are essential here.
