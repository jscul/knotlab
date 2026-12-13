# Independent check of reconstruction from representatives

The representative tests in the [transfer proof](../transfer/proof.md#recognizing-the-counted-knots) recover the exact number \(m\) for a pair with nonzero correlation and a third correlated name. They allow ties in strengths, correlations equal to zero on other pairs, and coincidences between marked names and representative names. The remaining case requiring a separate argument is the isolated pair at \(r=-1/3\).

## The two matrix products

Write \(r_{ij}=1-2u_{ij}\), \(h_{ij}=2(E+O)/Z\) and \(g_{ij}=1-2d_{ij}\), with \(E,O\) the common equal and unequal counts and \(Z=|H|\). On a path where every place changes under complementation, the normalized endpoint correlation is the product of the ratios of difference to sum in the rows of the ordinary local matrices. A counted knot has ordinary diagonal and off-diagonal \(b-e,b\) and common-fill diagonal and off-diagonal \(b-2e,b\). Consequently it doubles the unnormalized difference and multiplies the row sum by \(1-t\), where \(t=e/(2b-e)\). All its changing branches have equally many fillings at 0 and 1. With at least two changing branches off the path, the specified forbidden side configuration has at most half the weight of the prescribed parity, giving \(0<t\le1/3\). The ratios are independent of the chosen pair of changing ports because each bypassed changing branch contributes a common factor to both counts. At every other table the two matrices agree. This gives

\[
\frac{2(E-O)}{Z}=2^m r_{ij},\qquad h_{ij}=\prod_v(1-t_v),
\qquad g_{ij}=h_{ij}-(2^m-1)r_{ij}.
\]

A path through a nonchanging incidence has \(r=0\) and \(E=O\) by complementing just one half of both witness rows. If an entirely changing path has \(r=0\), the first identity again gives \(E=O\). Across distinct components both common counts vanish. Thus a zero correlation never requires the value of \(m\). [Physical transfer identities](../../READ-THE-NEXT-SIX-20261212-001/exchange/threshold.md#counting-the-two-kinds-of-completions)

## What a representative proves

If \(d_{xy}=0,\ r_{xy}\ne0\), a path with \(m\ge2\) would require \(1-\prod(1-t_v)\le(2^m-1)\prod t_v\). The left side exceeds the largest \(t_v\). The right side is at most that largest value since \(2^m-1\le3^{m-1}\). If \(m=0\), the simultaneous flip of \(x,y\) preserves the whole missing set and forces both correlations to any third name to vanish. A third correlated name therefore forces \(m=1\). Then \(r_{xy}=-t_v\), and all other local transmission magnitudes from these two names to \(v\) are one. The argument concerns the physical missing set with all other names retained.

Each counted physical knot has at least two directly available letters. It needs at least four changing places, each changing internal incidence uses at least three of its eight physical names, and there can be at most two such incidences. Two direct letters have \(d=0\) and \(r=-t_v\). On a nonzero path from \(i\) to \(j\) through \(v\), any marked endpoint distinct from these two correlates with each of them: take the same subpath and use a direct changing port for its last step. If both direct letters are the marked endpoints, the third correlate in the hypothesis supplies their witness. Thus every counted knot that needs to be read in this case has a representative.

For the counting tests, a nonzero path uses only changing places. If three nonzero-correlation routes branch at one table, that table has at least three, hence at least four, changing places. At an uncounted such table the unused changing port balances the parity for either input sum and yields zero correlation, a contradiction. A route from a representative leaf to its counted knot consequently cannot branch into another nonzero direction earlier. This also deals with correlations that vanish on parts of the full tree.

In particular, two representatives sharing a name reach the same first counted knot. For two disjoint representatives of one knot the correlation magnitude across any two of their members is \(t=\sqrt{tt'}\), since both strengths equal \(t\). For different knots of strengths \(t,t'\), such a route either has correlation zero or passes through both knots, giving magnitude at most \(tt'<\sqrt{tt'}\). Equal strengths on different knots cause no ambiguity.

Fix \(i,j\) with \(r_{ij}\ne0\). Orient a representative \(x,y\) so \(i\ne x,\ j\ne y\), which is possible even for the pair \(i,j\) itself. If its knot \(v\) lies on the marked path, multiplying the two correlations in the numerator of

\[
    \frac{|r_{ix}r_{yj}|}{|r_{ij}|}
\]

includes every marked-path multiplier once and \(t_v\) once more. All extensions to the two representative leaves have unit magnitude. No positive transmission can branch partway along those extensions. Thus the ratio is exactly \(t_v\), including when \(i=y\) or \(j=x\). If \(v\) lies off the path and both numerator terms are nonzero, let \(b\) be where its route meets the marked path. The branching argument makes \(b\) counted and different from \(v\). If \(L\) is the product of the intermediate magnitudes strictly between \(b\) and \(v\), the ratio is exactly \(t_b L^2 t_v^2<t_v\). A zero numerator fails equally decisively. This proves the membership test one distinct represented knot at a time.

When the marked endpoints have no other nonzero correlations, any counted knot on their path would make its direct names correlate with them. Thus those two direct names must be \(i,j\), and there is precisely one such knot. The budget forces two other changing incidences of size three each and no remaining place. Its four bits have exactly weight two, giving \(d=0,\ r=-1/3\). This leaves exactly the isolated case treated by the [separate parity test](../transfer/proof.md#the-isolated-pair-at-r-13). The physical 18-birth comparison illustrates why that case cannot be determined from the marked entries alone. [Named comparison](main.md#one-physical-state-where-the-marked-two-entries-miss-the-change)

## Numerical consequences and scope

Once \(m\) is known at \(r\ne0\), the first identity gives \(E/Z\) from \(O/Z=(u-d)/2\). Entries between two-letter rows of different parity vanish at any common exterior. This supplies the whole normalized two-letter overlap matrix. A legal write gives fresh-pair unequal share \(16(O+E)/(30O+32E)\), zero exchange count on two fresh names and unequal share \(1/2\) on a fresh and an old name. For the latter pair, each old common exterior accepting both survivor values supplies 15 mixed settings of the other five fresh letters of the needed parity. This yields the stated \(d'_{kf}=1/2-30J_k/(30O+32E)\). The proof identifies the further joint count \(J_k\) required here. Predicting all old-to-old and old-to-fresh exchange changes from the two matrices on unrestricted histories remains a distinct question. [Consequences of the transfer](../transfer/proof.md#what-this-determines-after-one-birth)
