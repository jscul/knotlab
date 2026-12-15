# A smaller charge through every clean handover

[Combined conclusion](pool.md) · [Exact finite inequalities](prices.py)

Use the physical group rule, variables and rates of the earlier [phase estimate](../../KEEP-TRIPLES-20261215-001/price/uniform.md) and [stock estimate](../../KEEP-TRIPLES-20261215-001/scale/weight.md). Changes here concern the price, with all exposures kept. In a part of size c the rate per pair is \(2/(c-1)\). Divide rates by the whole roster to get conditional one-draw contributions. Write L for the drift in rates.

### Which other guards to charge

All immediate opening bills at a fourth hitting another intact guard are already covered by \(4\theta\) on the two R partners in [the combined price](pool.md). Therefore another guard formed while we wait requires a **new G** only if it stays entirely untouched at its first activating cut. In phase three, with s names including the triple and the other guard's eight, only \(3(s-11)\) of the \(11(s-11)+55\) pairs touching their union can do this at a fourth. The upper chance from that waiting state is
\[
 v_3-\frac{a}{s-1},\qquad v_3=3/11,\quad a=30/26 .
\]
Indeed at constant price \(v_3\) the excess conditional charge at touch over what is paid is \(30/(s-1)\) in rates. Subtracting the extra term can cost at most \(22a/(s-1)\) at touches and \(4a/(s-1)\) at every other local service combined, by growth of s by at most four and rate at most s. Shrinking helps. Earlier loss of co-residence ends the wait. The bound is nonnegative for \(s\ge11\). Thus charge at formation using \(s\le c+4\).

At four allow even \(1/2\) for the other guard to survive across an own four-double until an activating exit on **either** side. With h names outside the four and eight, the first touch price is at most \((4hv_3+6/2)/(12h+66)\le v_4=1/11\). A five single reaches the four wait before the competing eight with probability at most \(5/13\), giving \(v_5=5/143\). No price requires knowing at formation that the candidate eventually causes another loss.

### The phase allowance

Let \(z\) denote other attached triple names divided by \(c-1\), \(y_j\) other clean names at size j on the same denominator, and \(x_j\) attached clean names at size j including the candidate. Here a clean group is from six with only single uses. Split other groups into good and bad, with good meaning at least \(2/5\) of possible single partners attach to the current physical block. In phase \(r=3,4,5\) put
\[
 \epsilon=10^{-6},\quad (b_3,b_4,b_5)=(.42,.14,7/130),
 \quad H=b_rz+50\epsilon x_4+8\epsilon x_5 +(\epsilon/4)(5-r).
\]
Put H zero on termination. The coefficients of z are .84 times the earlier ones. At three the phase-three gain for good fours is at least
\[
 6b_3\frac{.4(c-4)-3}{c+3}\,y_{4,+}-16 b_3z .
\]
Other-guard fees cost at most \((3v_3-3a/(c+3))y_4\). Including a margin .001 on the good fours, their positive shortfall costs at most \(.87 d_3\) where \(d_r=r(r-1)/(c-1)\) is the candidate-double rate. In fact \(y_{4,+}\le(c-3)/(c-1)\), and
\[
 \frac{c-3}{6(c+3)}
 \left[.820(c+3)-3a-6b_3(.4(c-4)-3)\right]\le .87 .
\]
The bracket decreases to zero before 57, so a finite rational check suffices. The \(16b_3z\) bill costs \(1.12\) per terminal use with another attached triple. Those are distinct from candidate doubles and from R terminations.

For four and five the [same coefficient calculation](../../KEEP-TRIPLES-20261215-001/price/uniform.md#triple-contribution) costs at most \(4b_4d_4\) and \(8.9b_5d_5\). Indeed the three b's are scaled equally, so the z estimates scale, and \(3v_r+.001<6b_r(.4)\) in both phases. The [remaining terms of H](../../KEEP-TRIPLES-20261215-001/price/uniform.md#fours-fives-and-phase-changes) are unchanged. They give the same positive \(\epsilon\) in each phase, at cost .002 per termination plus at most \(m_r(c-g)/(c-1)\) in the presence of a bad group. Here \(m_r=.819,.274,.106\) respectively and g is the attached clean count of names. In particular the bad coefficient on \(y_{4,-}\) at three can ignore the entire rebate. These estimates use no lower attachment assumption.

Write p for every expected child charge in rate units, including the formation fees and terminal bills. By the preceding bounds \(p+\epsilon-LH\) is covered, apart from the bad-group charge, by the following amounts at terminations:
* at a candidate double, \(K_r=1.103,1.562,.482\) respectively. At three this includes \(\theta<.231\), at four it includes a new G, at five there is no terminal child.
* at a triple meeting another attached triple, 1.122. At a triple meeting R, \(4\theta+.002\). At all remaining terminal singles, .002.

### Keeping the second single gain

Let W be the sum of \(s-2\) over attached clean groups of sizes \(s\ge3\), including the candidate. Use
\[
 h(W)=.13\max(0,\log(100/W))+.000125\max(0,140-W),
 \quad V=1.64+h(W)-H .
\]
V stays positive while live, and is less than 2.047 at every new launch with \(W\ge5\). Use zero at termination. As in the [stock argument](../../KEEP-TRIPLES-20261215-001/scale/weight.md), compute gains on a single before dropping the provisional collection on termination. A single with exactly one attached group gains at least three units of W. The logarithmic term alone pays the earlier bad-group deficit when the side containing the candidate has fewer than 146 names. Other such deficits keep the earlier shared colour charge. The added linear term has the same helpful sign.

We previously threw away singles between **two** attached groups. They add at least two units, including the fresh issue. Their rate times \(c-1\) is at least
\[
 B=\max(0,(3W/2)(3W/2-6),3r(W-r+2)).
\]
Indeed the different-group ordered pairs among g names number at least \(g(g-6)\), and those meeting the candidate number \(2r(g-r)\). Use at least \(3/2\) names per unit of W in each group. On a terminal single, after crediting gains there is still the constant 1.64 available. An attached double elsewhere can cost at most the loss of its own contribution \(u=s-2\) to W. Write \(m=\min(4,W-r+2)\). Since \(s(s-1)\le7.5u\), the net expense of those doubles less the new single gain, multiplied by \(c-1\), is at most
\[
 7.5(W-r+2)[h(W-m)-h(W)]-B[h(W)-h(W+2)] .
\]
This is at most \([1.64+h(W)-K_r]r(r-1)\) for all \(W\ge r-2\). For \(W\ge144\) the left side vanishes. The [rational check](prices.py) gives the remaining inequalities with explicit logarithm enclosures. Use the whole prepayment h as a rebate at candidate doubles only, which received no provisional single gain. The small linear term pays for other doubles just at the end of the logarithmic range.

Thus \(LV+p+\epsilon\le b_{\rm large}\), the same large-side bill as in the earlier account. The estimate has no birth-rank discount. Drop duplicate prospective registrations only after their actual triggering scans, which discards nonnegative value. Summing at finite rank and using the [shared charge](../../KEEP-TRIPLES-20261215-001/scale/colours.md) once per followed part gives the [total bound](pool.md#summing-over-all-future-births).
