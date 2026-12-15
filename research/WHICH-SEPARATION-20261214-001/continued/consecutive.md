# How far can one loss at a time carry the change?

[Plan](../plan/runs.md) · [Law and test](../context.md) · [Earlier simultaneous test](../../AFTER-USE-20261214-001/free/proof.md)

For a fixed \(B\ge14\), let \(L_n\) be the longest sequence of losses through birth n with the following properties.

* Every marked payment acts on at most B names. There is no bound on work between them or beside them.
* For each successive pair \(e,f\), all six names issued at e have paid before f. One legal same-part replacement of e keeps the watched meeting of e and the watched meeting of f, each through its actual test. All subsequent payments through f use their actual inputs in order. No other replacement of e can save the watch at f.
* No single change of **any payment before e** saves the watch at f, and no actual loss strictly between e and f has such a change. A change to a preparation after e that caused no loss is tested separately.

Under the uniform eligible name then uniform legal partner drawing from one knot,
\[
                         L_n=\Theta_B(\log n)\qquad\text{almost surely}.
\]
The same holds if we drop all these extra requirements except the size bound and the genuine legal-rival links. The lower bound uses a new beginning for each trial. It gives no survival from a fixed one.

## One return

Use a whole independent mixed even six S. Pay two old pairs from it to issue A and B, in that order, leaving T. Pay \(A_1,B_1\) for W at e and watch \(T_1,A_3\). This is the [common loss J](../../ONE-COMMON-LOSS-20261214-001/reverse/proof.md#two-entrances-from-the-same-loss). The two preparation payments cause no loss. The table on the two mixed issues and T admits just
\[
                     (p(T),p(A),p(B))=000,101,110.
\]
Actually T becomes an independent opposite pair. The other sixteen form an ordinary part, mixed on the remaining fives of A and B and W at total parity zero.

Retire W in three disjoint doubles. Double \(A_3,A_4\) and \(A_5,A_6\), then \(B_3,B_4\) and \(B_5,B_6\) for I and K respectively on the B side. Pay \(B_2,I_1\). Redeem T for the next independent six. The next two old doubles and cross give f. Hold the family of the sixteen aside after its eight payments through f. Only \(A_2\) survives there from before e. After f, spend it with any legal partner in its own part before the following cross. That family is then free to grow in any order. The different comparisons each change just one payment. In particular the change of e need last only through f.

Change e to \(A_1,A_2\). Immediately the source watch survives. Keep A's unspent four mixed, B even, and fix its other letters to let \(A_3\) flip with \(T_1\) at the required total, with W mixed. Here is an explicit missing-word section through **all eight** retirement payments admitting both constant T assignments.

* Set W even and mixed in every backward filling by making two old W pairs opposite and the third equal. Each such specification uses a mixed fresh issue of the requisite parity. Make one remaining A pair opposite and the other equal, so A's remaining sum is one and \(p(A)=0\) since its paid pair has sum \(1+p(W)\).
* Keep \(K\) even so \(B_5,B_6\) are opposite. Keep the five surviving members of I mixed. Then \(p(B)=B_1+B_2+p(I)+p(K)\). At the cross of \(B_2,I_1\) the sum \(B_2+p(I)\) is invariant across orientations. Fit the restored \(B_1\) to make B even.
* Both equal T assignments now satisfy the displayed table. For viability on the actual sixteen the very same private specifications work by fitting the unused \(A_2\) to its one total. A complete viable backward filling certifies every preceding payment by the two-completion rule.

Thus T redemption has a full mixed **odd** section on the change, and only the mixed even section on the actual history. At odd input the next J watch survives. Indeed with \(t=p(T_{\rm next})\) and z the sum of the two remaining fives and the new issue after the cross, the input sum is \(1+t+z\), with \(t=1\) or \(z=0\). At odd input \(t=z\) can flip together, leaving every group mixed. At even input \(t=1\) is forced. This also verifies the earlier meeting by reversing the final payment. An omission of e instead leaves W absent at the first retirement.

## Which earlier changes can save the meeting?

Every alternative to e paying any name other than \(A_1,A_2,B_1\) steals a needed input. Apart from the actual payment and the successful double there is only \(A_2,B_1\), a permutation of the actual cross leaving T opposite.

No change to the first old double creating A can leave all later original S inputs present. A change in the second old double can only trade one of its two S names for \(A_2\). Before the second double the other four original S names R must mix. Indeed at even A parity they sum to one, and at odd A parity the old double requires mixing. A cross between R and A therefore forces the remaining three R members to mix by requiring both orientations. These are one restored name and T. Odd redemption would require both equal orientations of T, one making the triple constant. Hence a legal replay reaching redemption still has an independent mixed even six there. It has exactly the actual subsequent permissions inside that family.

To initialize the argument on an unrestricted history begin at [redemption after four singles](../../CROSSED-RETURN-20261214-001/free/barrier.md). No earlier single change can alter its six's future when all actual payers are kept. That redemption has no same-part alternative. To obtain such an entrance from any independent mixed even six, double once for a new G. Pay one G member with a third original, then three more G members each with one member of the latest six. The first cross is in a mixed four and six at odd total. Each subsequent one has the full menu across the remaining group and its last helper, as in the [supply proof](../free/supply.md). Redeem the last pair. This costs six services.

For induction, a change strictly before the current e that could legally run into the next generation left the independent even entrance unchanged, as just proved. The change at e itself either leaves that same independent entrance, fails earlier, or needs \(A_2\). In this last case the payment spending \(A_2\) after f cuts it off before a second later test. Work in outside parts after the separation cannot enter T's family when it is the sole change, since every alternative must pay in its actual part. This proves the exclusion for every preceding generation. Between e and f the only remaining payments in the continuing family are T's forced redemption and two loss-free preparations. It does not follow that later preparations are dispensable. For example change the second preparation of f to a double within its first issue avoiding the paying and watched letters. Its two restored old names can be held opposite, the surviving tails mixed, and the watch can flip at the new total.

There is also a prescribed infinite history from one start. After each f and before the next test, besides clearing the old spare, service each remaining name in already discarded families present at the start of this interval that still needs a payment, using any legal partner there. This list is finite and cannot meet the active inputs. Every physical name is eventually spent. The old comparisons are required through their respective next tests only. This extra service order is supplied. The following estimate instead allows arbitrary outside work.

## All draws and changing beginnings

Use [independent family clocks](../free/supply.md) to calculate with unrestricted draws. From a ready six allow one unit of auxiliary time for the six initial services. Then in each further unit do two doubles and J, clear the preceding spare if any, do the eight retirements on the newest sixteen and redeem its T. A whole previous cohort held idle since its eight retirements has \(16+8\cdot4=48\) names. Discard its clock constraints as soon as its spare pays. Thus there are at most 13 specified services in a unit and at most 110 names in the currently constrained families even before discarding the old cohort. Other families are unrestricted throughout. Divide the unit into 13 equal windows. In a service window the required pair has rate at least \(2/109\) and the full constrained service rate before and after is at most 110. Thus the probability of just this service is at least \(2e^{-110/13}/(13\cdot109)\). In unused windows require no service there. The initial unit obeys the same bound. Write p for the thirteenth power of that lower bound. This deliberately small \(p>0\) is a cost per unit for a sufficient event.

For rank n take \(m=\lfloor n^{1/2}\rfloor\). With failure probability \(O(m^{2\alpha-2})\), there are at least \(\epsilon m\) ready starts there, by the supply theorem. Conditional on the past, subsequent processes on these whole families are independent in auxiliary time. In \(1+k\) units each can produce k marked losses with chance at least \(p^{1+k}\). The chance none do is at most \(\exp(-\epsilon m p^{1+k})\). Take \(k=\lfloor c\log n\rfloor\) with \(c<1/8\) and \(c|\log p|<1/2\). The time from m to n has mean \(\tfrac14\log(n/m)+O(1/m)\) and variance \(O(1/m)\). The chance it is too short is \(O(1/m)\). This is a separate error bound, requiring no conditioning on the trial outcomes. All three errors sum over powers of two. Almost surely the lower bound holds eventually there, and monotonicity gives it at all ranks. For any fixed length the [supply argument](../free/supply.md#a-proportion-of-all-births) gives a positive lower proportion of all births starting such successions.

For the upper, a loss reached by a single legal change lies in the acting part's family. Otherwise that change cannot affect its meeting. The [ancestry estimate](../../AFTER-USE-20261214-001/free/proof.md) therefore applies. Give each current part of size s the count r of services in sizes at most B on its ancestry. Every daughter inherits its part's updated count. The sum of \(s2^r\) has conditional expected growth factor at most \(1+(B+8)/N\) when N names are live. Indeed the summand increases by \((s+8)2^r\) if marked and \(4\cdot2^r\) otherwise. Its total mean is \(O_B(n^{(B+8)/4})\); a length j chain makes the sum at least \(2^j\). A sufficiently large multiple of log n gives a summable upper tail at powers of two, hence the assertion. Both bounds include retrospective selection.

The particular repeated descent through T has zero probability forever from any fixed start. At each independent six the chance its next two local draws after one double are a second disjoint old double and a cross is \((6/45)(36/91)=24/455\), even ignoring retirement and competing work outside that part. Any infinite sequence of this prescribed form has probability at most the limit of these powers. This bound allows arbitrary choices of names in the described roles. It does not price other possible paths from the fixed loss.

The contrast with [simultaneously surviving changes](../../AFTER-USE-20261214-001/free/proof.md) is intentional. There the several counted causes still had to be individually effective at the **same last watch**. Here all except the immediate earlier loss have ceased to be usable there.
