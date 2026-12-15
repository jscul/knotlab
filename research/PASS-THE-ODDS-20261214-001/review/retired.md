# Paying the two most recent results after the old guard is spent

I derived the [first follow-up](../rounds/one.md) from the four group sizes in the 24-name part, then checked every relevant second payment on the full physical histories. Given the specified opening, draw two issues \(Y\). The chance that draw three uses \(Y\) with the opening's output \(X\), summed over every possible draw two, is \(637/52785\) on the left and \(11/918\) on the right. The chance of such a third draw separating older survivors is zero on the left and \(2/3519\) on the right. Both named openings cost \(1/1952\). Thus the right separating event has probability \(1/3434544\) from its 64-name starting history, or \(12/253\) conditional on \(X,Y\) service after the opening.

## Counting service and old loss

The old guard has been spent on the opening. Its 24-name part requires only the fixed total parity and mixing in \(X\) and four other groups. Those other sizes are \(3,5,5,5\) on the left and \(4,4,5,5\) on the right. The opposite pair and the 42-name part still compete. A second payment there issues \(Y\) permanently apart from \(X\). Each second payment in the 24 costs \(1/782\), including competition from those two parts.

On the right every second pair leaves \(X\)'s survivors and \(Y\) together in a part of size 28. By number \(0,1,2\) of \(X\) payers there are \(153,108,15\) choices leaving \(6,5,4\) possible \(X\) payers for draw three. Each \(X,Y\) pair costs \(1/972\) there. The resulting service chance is

\[
 (153\cdot36+108\cdot30+15\cdot24)/(782\cdot972)=11/918.
\]

On the left subtract the three doubles on the mixed triple, each of which makes \(Y\) separately even. For the 45 crosses from the triple to an older group and the 18 crosses from the triple to \(X\), change the third pair's price from \(1/972\) to \(1/900\), since the two old triple survivors separate. Thus the correction is \(-3\cdot36/(782\cdot972)+(45\cdot36+18\cdot30)(1/900-1/972)/782\).

After a second payment across groups, \(Y\) mixes at the ordinary total and the shortened \(X\), if used at all, has five survivors. A third \(X,Y\) cross then separates no old survivors. After a second double in another group the remainder \(T\) obeys \(M(T)\) or \(p(Y)=0\). An external \(X,Y\) cross forces \(M(T)\). A three-letter original group has already isolated \(Y\), and a group of size at least five retains a mixed remainder of at least three on the cross. Only an original four separates a previously attached opposite pair.

A second double in \(X\) itself leaves four original \(X\) names conditional on \(Y\). The third \(X,Y\) payment acts inside this condition. Leave the three surviving \(X\) letters mixed and both backward completions pass. Any one of those three letters can flip by leaving its other two opposite. A letter of the five \(Y\) survivors can flip by leaving its other four mixed. Together with the ordinary exterior parity adjustment, all old survivors remain in one part. This checks the same-group case, which cannot be priced as an external cross. There are consequently only two right fours times six internal doubles which yield a loss. All 36 ensuing \(X,Y\) pairs work, giving \(12\cdot36/(782\cdot972)=2/3519\).

## Watching each surviving meeting

After one successful second double write \(T=\{a,b\}\). Paying \(X_1,Y_1\) on draw three separates \(T\) from the other 24 surviving old names. The 48 newly lost pairs have one watched member \(a\) of \(T\), the other chosen from five \(Y\) siblings, five \(X\) siblings and 14 older names. Replacements below must be present before the opening, remain legal at draw three and leave both watched names unspent.

| Other watched member | Number of watches | Replace only \(X_1\) | Replace only \(Y_1\) | Replace both |
| --- | ---: | --- | --- | --- |
| A \(Y\) sibling | 10 | Can save or recreate | Can save or recreate | Can save or recreate |
| Anyone else | 38 | Recreates on every admissible choice | Saves on every admissible choice | Saves on every admissible choice |

Keeping \(Y_1\) and paying an ordinary older name outside \(T\) again forces the opposite pair. Keeping \(Y_1\) and paying the other member \(b\) instead gives \(a\), the five \(Y\) survivors and the third output one separate common total. Indeed the completion \(b=a\) requires old \(p(Y)=0\) and fixes the parity on exactly those survivors and the new six. Within that total \(a\) can flip with a \(Y\) sibling. Replacing \(Y_1\) by \(b\) with \(X_1\) held instead forces \(Y\) separately even, while \(a\) remains with everyone outside \(Y\). The same holds when \(b\) pays another admissible older name outside \(T\). Payments wholly on older names outside \(T\) leave these watched meetings intact. For every watch the example choices avoid its two named members. No substitute in a different part can pay with a retained endpoint here. Replacing both endpoints by a payment in another part preserves the watch.

The third actual result has only ordinary mixing in its 30-name part. Its other groups have sizes \(5,5,4,5,5\). A fresh-with-older cross there cannot cause an old separation on the next draw. The preceding use of both results was real. Who could replace them depends on the particular lost meeting.

The physical check replayed all 276 second payments in the 24 on each side, took one symmetric \(X,Y\) representative per legal branch with exact multiplicity, and enumerated the older substitutions for every watch on all 12 successful second payments. A 15-payment pilot on each side took 0.15 seconds and the full check took 0.56 seconds under a 512 MiB cap using the original physical-incidence reducer. [Physical replay used for the starts](openings.py) · [Issued-name correspondence](odds.py)

## Additional whole-turnover control

In the [collective proof](../collective/proof.md) I verified the first rival \((325,326)\), which leaves the later 321 available. On AA, AB and BA both ensuing payments \((333,315),(339,321)\) are legal and \((316,327)\) is offered before and after the latter. On BB both payments remain legal, but the watch is refused before and after. The last named payment costs \(1/11484,1/7308,1/7308,1/2204\) in AA, AB, BA, BB respectively. The original full-part partner checks cited by that proof are present in the [independent replay](collective.json) and [initial audit](audit.md).
