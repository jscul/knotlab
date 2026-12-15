# A positive allowance at every live phase

Use the whole clean episode, with candidate size \(r=3,4,5\) in a physical part of size \(c\), and the [permanent attachment rule](proof.md). A birth in this part has rate \(2/(c-1)\) per unordered pair. Write \(D_r\) for the rate at which the episode ends and \(d_r=r(r-1)/(c-1)\) for its candidate-double rate. Use \(L\) for the rate-weighted change of a quantity, taking the terminal value zero. This note is independent of the subsequent price placed on a dominant branch.

For \(j=4,5,6\), let \(y_j\) be the fraction with denominator \(c-1\) of members of other physical clean groups of size \(j\). A group is good when at least \(2/5\) of its \(c-j\) outside partners will put the shortened group on the candidate's physical block. Write \(y_{j,+},y_{j,-}\) for the two contributions. Every bad group is off that block. In the physical tree, removing the candidate's block leaves a single branch containing more than \(3c/5\) names whenever there is a bad group. All the bad groups must lie in that branch.

Set \(\epsilon=10^{-6}\), \((v_3,v_4,v_5)=(3/11,1/11,5/143)\). Let \(z\) count attached other clean triple names divided by \(c-1\). For \(j=4,5\), let \(x_j\) count all attached physical clean groups of size \(j\) with weight \(j/(c-1)\), **including the candidate itself** if applicable. Use the nonnegative potential
\[
 H=b_r z+50\epsilon x_4+8\epsilon x_5+\frac{\epsilon}{4}(5-r),
 \qquad (b_3,b_4,b_5)=(1/2,1/6,5/78).
\]
There is a uniform bound
\[
 LH\ \ge\ 3v_r y_4+\epsilon -(k_r+.002)D_r
 -(3v_r+604\epsilon)y_{4,-}-116\epsilon y_{5,-}-4\epsilon y_{6,-},
 \qquad (k_3,k_4,k_5)=(3/2,2/3,29/50).
\]
Consequently if \(g\) counts all attached clean names including the candidate, the three bad terms sum to at most \(m_r(c-g)/(c-1)\) in a cut with a bad group and vanish in its absence. One may take \(m_r=.819,.274,.106\), respectively. With guard price one and \(J=147/20\), the largest terminal price plus \(k_r+.002\) is below \(1.9\). The small positive term \(\epsilon\) is earned in the same inequality with all phase and timing changes retained.

## Triple contribution

Let \(H_0=b_rz\). The [earlier phase calculation](../../REMAINING-PART-20261215-001/scale/drop.md#count-all-the-other-fours) applies to the attached triples without any loss at division. In phase three a single on another good four creates three attached names except when the marked triple itself paid and the new triple becomes the candidate. Delete those three potential partner slots of each good four in the gain. Other fours contribute a nonnegative true gain even in this phase. The loss of previously attached members costs at most \(16b_3z\) in rate, including all terminal and phase changes. Hence
\[
 LH_0\ \ge\ 6b_3\frac{(2/5)(c-4)-3}{c+3} y_{4,+}-16b_3z .
\]
The shortfall of the displayed \(y_{4,+}\) coefficient from \(3v_3+.001\), multiplied by \(y_{4,+}\), costs at most \((3/2)d_3\). To see this, its positive part divided by \(d_3\) is at most the positive part of
\[
 \frac{c-1}{c+3}\frac{217-5c}{80}.
\]
Here \((3v_3+.001)/6<11/80\). The last bound is at most \(3/2\) since \(5c^2-102c+577>0\). Every candidate payment with another attached triple also terminates, so \(D_3\ge d_3+6z\). Since \(16b_3/6=4/3\), the asserted \(k_3\) pays both costs.

In phases four and five only a candidate double terminates. As before, using the provisional denominator \(c+3\) gives
\[
 LH_0\ \ge\ \frac{6b_r(2/5)(c-4)}{c+3}y_{4,+}
 -\left[(10+d_r)b_r
       -2r(b_{r-1}-b_r)\frac{c-r-3}{c+3}\right]z .
\]
The first coefficient aims at \(3v_r+.001<6b_r(2/5)\). Its positive shortfall divided by \(d_r\) is at most \(42(2/5)b_r/[r(r-1)]\). For the \(z\) term the corresponding coefficient at four is
\[
 b_4\left[1+\frac{(c-1)(142-6c)}{12(c+3)}\right].
\]
Since \(y_{4,+}+z\le(c-4)/(c-1)\), the total shortfall costs at most \(4b_4d_4\). For the larger coefficient it suffices to multiply the displayed bracket by \((c-4)/(c-1)\) and bound by four. For \(z>0\), \(c\ge8\). After clearing positive denominators this follows from \(112+14t+(31+3t)t^2>0\), \(t=c-11\ge-3\). At five the \(z\) coefficient is \(b_5[1+(c-1)(158-6c)/(20(c+3))]\le8.9 b_5<29/50\). These bounds give, in all three phases,
\[
 LH_0\ \ge\ (3v_r+.001)y_{4,+}-k_rD_r .
\]

## Fours, fives and phase changes

While live, an attached group singly shortened by a payment remains attached. A good other five or six gives its four or five new attached names whenever a suitable outside partner pays. If this happens on a candidate fourth, its other payer is still an eligible clean group and starts the new candidate. The new group then still counts in \(x_j\). A terminal candidate double cannot shorten any other group singly. Thus no claimed gain is lost on a terminal service. An attached existing group of size \(j\) is hit at rate at most \(2j\). Denominator growth costs at most \(4x_j\). Add \(D_rx_j\) as an upper expense for dropping the stock on terminal draws. This gives
\[
 Lx_j\ \ge\ 2j(2/5)\frac{c-j-1}{c+3}\,y_{j+1,+}
             -(4+2j)x_j-D_rx_j,\qquad j=4,5 .
\]
Replace the fraction in the gain by \(1-(j+4)/(c-1)\). Use \(x_j\le y_j+j/(c-1)\) to include any candidate of that size. Using \(d_r\ge6/(c-1)\) and \(x_4+x_5\le c/(c-1)\le 2\), the combined resulting \(D_r\) expense with coefficients \(50\epsilon,8\epsilon\) is bounded by
\[
 \epsilon\left[100+(112\cdot50+160\cdot8)/6\right]D_r
 < .00125D_r .
\]
The constants allow the full denominator error even if every outside partner were suitable. The remaining gain is at least
\[
 160\epsilon y_{5,+}+32\epsilon y_{6,+}
          -600\epsilon y_4-112\epsilon y_5 .
\]
Together with the surplus \(.001y_{4,+}\) at \(H_0\), this supplies \(4\epsilon(y_4+y_5+y_6)\) beyond the full \(3v_r y_4\) opportunity, on subtracting precisely the three bad terms at the beginning of the note.

At four or five the phase term gains \(\epsilon/4\) at each candidate single, of total rate \(2r-2d_r\). Dropping the old term on a terminal event costs at most \((\epsilon/2)D_r\). This gives at least \(2\epsilon-\epsilon D_r\). At three the same term loses at most \(3\epsilon\) in rate, since only a candidate touch changes the phase and its rate is at most six. Every outside payer other than a clean four, five or six terminates at three, including a nonclean group which is still large. Hence \(y_4+y_5+y_6+D_3/3\ge1\), by adding the rate of the candidate double. The four epsilon units just proved therefore buy the three lost units and one further unit, with expense at most \((4\epsilon/3)D_3\). This proves the stated uniform bound. At three a termination costs at most \(qJ\) with \(q=24/455\), at four at most one, at five zero.
