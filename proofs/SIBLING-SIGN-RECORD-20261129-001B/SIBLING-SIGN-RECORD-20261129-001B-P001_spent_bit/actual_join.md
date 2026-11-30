# The first birth that receives one bit from each zero-paid sibling

Fix the founder at 001. Its first two siblings both receive a zero. For either sibling, write its two fresh bits in the order used by the allocation. Let \(A\) and \(B\) each range over \(11,01,10\). The original joint weighting gives \(1/3\) to \((11,11)\) and \(1/12\) to each other pair. The third sibling factors out in this weighting. Coherent preparation with the two source signs gives amplitude matrices

\[
T_+=\frac1{\sqrt{12}}
\begin{pmatrix}2&1&1\\1&1&1\\1&1&1\end{pmatrix},
\qquad T_-=\operatorname{diag}(1,-1,-1)T_+ .
\]

The actual next birth takes the first bit \(a\) of \(A\) and the first bit \(b\) of \(B\) and writes one new bit. Trace out the other bit of each sibling. The probabilities for paid inputs \(00,01,10,11\) are \(1/12,1/6,1/6,7/12\) in both preparations. The reduced state's \((01,10)\) entry is \(+1/12\) or \(-1/12\). Just one pair of terms contributes to that entry. They are \((A,B)=(01,11)\) and \((11,01)\). Both unused bits take the value 1, and the two amplitudes have product \(\pm1/12\). The complete paid-bit state can have other cross entries. The calibration below rules out using any of them for this write.

## A sharp bound for the same write

With paid inputs \(00,01,10,11\), the ordinary chances of writing 1 are \(1,1/2,1/2,0\). A rival allowed to consume both inputs coherently and write a classical answer uses an effect \(F_1\) with these four diagonal entries and \(0\le F_1\le I\). This is a mathematical comparison with an added measurement rule. The two outcome effects and their probability convention follow the usual finite measurement definition. [John Watrous, lecture 3, §3.1.3](https://cs.uwaterloo.ca/~watrous/TQI-notes/TQI-notes.03.pdf)

A zero diagonal entry of a positive semidefinite matrix forces its entire row and column to vanish, by the two-by-two principal minors. Apply this to \(F_1\) on \(11\) and to \(I-F_1\) on \(00\). The middle two rows may have an entry \(z=(F_1)_{01,10}\) and its conjugate. Their eigenvalues are \(1/2\pm |z|\). Thus every choice \(|z|\le 1/2\) gives a valid binary write, and these are all the possibilities. The ordinary write is \(z=0\).

\[
\Pr_\pm(1)=\frac14\ \pm\ \frac{\operatorname{Re}z}{6}.
\]

The ordinary chances are \(1/4,1/4\). At \(z=1/2\) they are \(1/3,1/6\), the largest attainable difference for the stated calibrations. Changing \(z\) to \(-1/2\) reverses the answer. A purely imaginary \(z\) gives no difference for this pair of real preparations. An untouched independent record that identifies either of the two *consumed* inputs makes the two contributing alternatives distinguishable, so their cross entry vanishes. Both write chances then equal \(1/4\) for every \(z\). Keeping the complete old word has this effect. These claims concern a reader with no access to the identifying record. Ignoring a bit in a calculation and physically making its alternatives available to the same operation are different procedures.

The calibration on the sibling's *two fresh bits* asks another question. For \(A=01\) and \(A=10\), the same ordinary writer gives \(2/3\) and \(1/6\). Here \(B\) is averaged using its conditional distribution given \(A\). Conditioning on the join's *two actual paid inputs* \(ab=01\) and \(10\) gives \(1/2\) in both cases. These four figures and the sign comparison above can hold at once.

## Transport of the supplied comparison

Let \(S\) exchange paid inputs and \(C\) reverse all bit values. Exchanging the two raw inputs sends \(F_1(z)\) to \(F_1(\bar z)\). Covariance under \(S\) forces a real \(z\). Value reversal also exchanges the recorded answers, and \(I-C^\ast F_1(z)C=F_1(-\bar z)\). This symmetry forces a purely imaginary \(z\). Imposing both with no additional input forces \(z=0\). Even value reversal alone already makes these two real source phases give equal chances.

An added reference bit \(h\) that reverses with the founder permits the covariant family \(z_h=(-1)^h/2\). The value-reversed branch scores \(2/3,5/6\) for its write of 1, the complements of \(1/3,1/6\). The two donors originally received the same value on two different distinctions. Neither of those original distinctions is a paid input to this join. Reading that value as \(h\), transporting it to the join, and coherently consuming both paid bits would be specifications of a rival law. The ordinary allocation supplies the two recipients and the ordinary answer. It supplies no operator with \(z\ne 0\).

The [exact calculation](actual_join.py) reconstructs both reduced states from the nine amplitudes and exercises both copied-input controls, raw exchange, value reversal, the transported reference, and two invalid effects. The [outputs](actual_join.json) give the rates as fractions. The pilot and full check each took 0.22 seconds under a one-GiB limit. The [independent replay](../../../research/SIBLING-SIGN-RECORD-20261129-001/review/report.md) builds its own histories and reduced states.
