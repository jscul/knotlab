# Size of the part acting at a dependent fourth single

An issued six has four *single* uses if its first four payments each take just one of its original names. The later loss tested here puts aside its two remaining names as an opposite pair. The restored meeting must be between one of that pair and an old surviving outsider in the same actual part before the fourth use. Let \(c_f\) denote the size of the whole part just before that use. Ignore the number of changed watches or possible rivals when counting \(f\). Put \(\lambda=3.495289\ldots\), the positive root of
\[
             \lambda^4+30\lambda^3+272\lambda^2+288\lambda-5760=0 .
\]
Equivalently \(\lambda=4(0.87382233467\ldots)\). The weighting is uniform eligible name then uniform legal partner, and a replacement changes just the earlier payment, keeping all other physical inputs, issue slots and order. [Question](../plan/through.md) · [Location of the actual earlier cause](../../AFTER-RESET-20261214-001/fourth/proof.md#locate-every-possible-earlier-cause)

**Uniform estimate.** For every \(0<p<6/\lambda\) there is a finite constant \(C_p\) such that from any one earlier loss \(e\) acting on \(s\) names,
\[
          {\mathbb E}\!\left[\sum_{f} c_f^p\mid
                    \text{actual history through }e\right]\le C_p(s+4)^p .
\]
The sum includes every such fourth that some rival at \(e\) can reach, even if the rival is chosen after seeing the actual continuation. The result still holds on imposing full spending of the source issue or requiring that same rival to save a source watch. For \(p\ge 6/\lambda\) the [large ordinary starts](lower.md) violate any constant of this form, including both stronger requirements. The [fixed-source estimate](fixed.md) explains why the failure at \(p=2\) cannot be interpreted as an infinite second moment from any finite start in this class of children.

## Price at an unpredictable draw

Embed each actual unordered pair in a part of size \(c\) at rate \(2/(c-1)\); the part acts at rate \(c\). All other parts continue to pay. Follow one actual part as long as it contains a prescribed set of surviving names. After a division continue in the child that contains them all or end the test. Some local events will stop the test, potentially with a charge \(c^p\). We give an estimate that also allows stopping events carrying no charge. Suppose that, whenever the test is still live, the combined rate of designated events in the acting part is at least \(a-O(1/c)\) and is at least an absolute \(\varepsilon>0\). Stop when one of these occurs. It is enough that the rate of those that can collect the charge is bounded by an absolute constant. At any further disqualification the unpaid test can end.

If \(p\lambda<a\), the expected terminal charge is at most \(K_p(c_0+1)^p\) from initial size \(c_0\), uniformly in all earlier work. To prove this, initialize the [whole-part weights](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together) with any valid tracking, for example every initial name untracked. At a part of size \(c\) its weight \(V\) satisfies \(c/10\le V\le c/4\). On its service the sum of the weights of all children *apart from newly released opposite pairs* is \(V+D\), with \(|D|\le K\) and \(c\,{\mathbb E}(D\mid\text{service})\le\lambda V+K\) for an absolute \(K\). For clarity, the weight of a tracked mixed group of size \(j\) is \(a_j\), where \(a_2=0,\ a_6=1,\ (\lambda+2j)a_j=j(1+2a_{j-1})\). Untracked names cost \(1/4\). The provisional increment awards one for the issue and subtracts \(a_j-a_{j-1}\) per tracked payer or \(1/4\) per untracked payer. Its rate sum is at most \(\lambda V\) by the displayed recursion. The bounded correction for two payers of one tracked group has rate at most six. Retained children containing our three or more unresolved names cannot be one of the separately accounted opposite pairs.

Use \((V+B)^p\) before stopping. Choose \(B>2K+1\). Bounding each continuing child's value by \((V+D+B)^p\) gives at most
\[
       (V+B)^{p-1}(p\lambda V+C_p')
\]
for the drift before subtracting stopping events. Taylor's remainder per service is bounded by a constant times \((V+B)^{p-2}\), and \(c/(V+B)\le10\). A designated event subtracts the full provisional \((V+D+B)^p\). One may use just rate \(\ell(c)=\max\{\varepsilon,a-C/c\}\) of this subtraction, enlarging \(C\) if necessary and taking \(\varepsilon\le a\). Its subtraction is at least \(\ell(c)(V+B)^p-C_p''(V+B)^{p-1}\), since \(\ell\) is bounded. Thus for all sufficiently large \(c\) the drift is at most \(-\delta(V+B)^p\) for some \(\delta>0\): choose the large-size threshold with \(\ell(c)>p\lambda+2\delta\). Increasing \(B\) then gives a strictly negative relative drift also at every smaller live size, by \(\ell\ge\varepsilon\). Multiplying this reserve by a constant pays the bounded rate of actual terminal rewards \(c^p\). Stop first at a finite number of services and take increasing limits. The initial reserve is \(O_p((c_0+1)^p)\). This price is even valid when a disqualification in a different family ends the test earlier.

## Apply the estimate before knowing which slots last

The [four-single predecessor theorem](../../AFTER-RESET-20261214-001/fourth/proof.md) requires \(e\) to be one of the first three actual singles in the very six producing the watched pair. Thus there are at most two candidate sixes, one per payer at \(e\). There is at most one if \(e\) itself completes such a fourth. In each candidate, at most five originals remain immediately after \(e\). Name any three of these. A true later fourth has a particular triple consisting of its payer and its two survivors. These three make no payment between \(e\) and this fourth.

Follow their common part until one of them pays. End the test earlier if they cease to share a part or their group no longer follows the clean single-use history. When at least three interchangeably unused names remain, the missing table reads them only by their common mixing requirement and sum. At every viable sum opposite orientations can be exchanged on any two of them. They are in one actual part. While all three live the rate of a first touch is exactly
\[
                        6-\frac6{c-1}.
\]
Their marginal expenditures each have rate two, and each of the three possible internal pairs was counted twice. The rate is at least four for \(c\ge4\). The preceding bound applies with \(a=6\). On an actual first touch we may charge the entire acting size even if this does not complete the target fourth or if its comparison fails. Summing over at most \(2\binom53\) candidate triples proves the claimed estimate. No survival of the watched pair or choice of its rival is used to bias the draws.
