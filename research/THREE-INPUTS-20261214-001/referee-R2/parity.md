# Why the two probes depend on the saved choices

**Confirmed.** The probe \((13,3)\) needs an A among its two contributions. The probe \((13,19)\) needs an A in each of two specified pairs. Where a pair of contributions grew inside one six, two letters \(x,y\) of that six survive. When both contributions took B, every missing word has \(x\ne y\). Flipping \(x\) alone in that pair then fails, whatever happens elsewhere. [Saved tapes](../results/witnesses2_ref.json)

## The parity available from two contributions

A missing word assigns all unpaid letters and has no filling of the paid names by the primitive. A proposed payment needs two missing words differing exactly on its two names. A primitive copy admits an odd word or either constant word. Write \(p\) for parity and take all sums modulo two.

In a connected collection of \(d\) copies, an all-odd filling exists exactly when the parity of the exposed letters is \(d\). Each shared name cancels in the sum. For sufficiency choose a spanning tree of shared names, assign zero to other internal names, and solve the odd equations from leaves to root. In particular a missing word of \(m\) connected copies has parity \(m-1\). To try one copy constant \(b\), require its unpaid letters to equal \(b\), then remove it. Each remaining component \(D\) admits an all-odd filling exactly when \(p(w_D)=|D|+r_Db\), where \(w_D\) comprises its unpaid letters and \(r_D\) counts its names shared with the removed copy. At total parity \(m-1\), the last component equation follows from the others because the removed copy has eight names. [Earlier referee’s derivation](../referee-R1/parity_proof.md)

The two contributions were born on disjoint pairs from one six. Let \(P\) be the copy that issued that six and \(H\) the collection of 16 copies below it. These are the two contributions, their four private children, the two joins between the contributions, and the eight children of the joins. Four names connect \(P\) to \(H\), two at each contribution. Each join pays one name from each contribution. Every private child and every child of a join retains five or six unpaid names. Its unpaid word must be mixed, meaning that it contains both letters. Removing that child leaves the other copies connected, so a constant exterior there would permit a one-constant filling.

The private payments on each contribution and the four payments inside each join give three further conditions. Only unpaid letters count in a parity.

| Issuing copy | Additional condition for a missing word | Available parity on the copy and its children |
| --- | --- | --- |
| Contribution taking A | At least one of its two private sixes has even parity. | 0 or 1 |
| Contribution taking B | Its surviving letter \(c=u_4\) differs from the combined parity of its two private children. | 1 |
| Finished join | The combined parity of its first and third children differs from that of its second and fourth children. | 1 |

For A, deleting the contribution leaves each child alone, with two shared names. The two child equations would both require odd parity if their parent were constant. For B, the children share a name and together have three names at the parent. Their equation would require their combined parity to equal \(c\). A finished join has two such child groups, so making it constant would require both groups to have the same parity. In each case the rest of the copies form one component. The other contribution and the other join keep it connected. Thus failure of any listed condition gives an actual one-constant filling. Conversely, the mixed children must be odd in every filling, so each listed condition excludes a constant at its issuing copy even if other copies also try constants.

Write \(h=p(w_H)\). The two joins each contribute 1. A contribution taking B contributes 1. For A, mixed private sixes with parities \((0,0)\) or \((0,1)\) give either requested parity. The other rows are attainable because a mixed word of length five or six can have either parity. Consequently **\(h=0\) is always possible, and \(h=1\) is possible exactly when at least one contribution took A.**

At \(P\) let \(x,y\) be the two surviving letters of its issued six, with \(x\) queried. Removing \(P\) leaves the connected \(H\) and one connected remainder. With \(P\) constant \(b\), the equation for \(H\) reads \(h=16+4b=0\). The unpaid letters of \(P\) would have to agree. The exact additional missing-word condition and the parity \(q\) of \(P\) together with \(H\) are therefore

\[
(x\ne y\ \text{or}\ h=1),\qquad q=x+y+h.
\]

When this condition holds, the already forced odd copies in \(H\), or the two letters at \(P\), force \(P\) odd.

## The two saved probes

**Two contributions.** The first tape has 18 copies. Here \(x,y\) are names 13 and 14 in the six issued on \((1,2)\). The other probe name, 3, belongs to the seed. Its six remaining letters \(S=(3,\ldots,8)\) must be mixed, since removing the seed leaves a connected collection. Together with the preceding conditions, the one remaining equation is \(p(S)+q=1\). This description is exact. Every copy is now forced odd, while the total parity excludes an all-odd filling.

At BB, \(h=0\) forces \(x\ne y\) and \(p(S)=0\). A simultaneous flip of 13 and 3 violates both restrictions. If either contribution took A, fix \(h=1\), set \(x=y=0\), and take \(S=011000\) in name order. Flipping 13 and 3 gives \(x=1,y=0\) and \(S=111000\). Both words meet every condition on the same fixed \(H\). This accounts for three of the four histories. The obstruction at BB comes entirely from the 16 copies below \(P\). Several untouched child sixes can each take either parity within a group of fixed combined parity. The residual seed six itself is even at BB.

**Four contributions.** The second tape has 36 copies. The two copies issued on \((1,2)\) and \((3,4)\) retain \((x_1,y_1)=(13,14)\) and \((x_2,y_2)=(19,20)\), where the numbers name the letters. The seed keeps \(g_1,g_2\) at 7 and 8. Write \(W\) for the untouched six 21–26 issued on \((5,6)\). Removing the copy that issued \(W\) leaves the other copies connected, so \(W\) must be mixed. Removing the seed leaves three components of sizes \(17,17,1\), each with two names shared with the seed. A constant seed would permit all three components to be odd precisely when \(q_1=q_2=p(W)=1\), with \(g_1=g_2\). Thus the remaining conditions are

\[
g_1+g_2+p(W)+q_1+q_2=1,\qquad
(g_1\ne g_2\ \text{or}\ p(W)=0\ \text{or}\ q_1=0\ \text{or}\ q_2=0).
\]

The conditions force every copy odd, giving the exact missing relation. The first letter in each retained pair must flip, requiring \(h_1=h_2=1\). Whenever both are attainable, fix them there, set both retained pairs to \(00\), set \((g_1,g_2)=01\), and use \(W=110000\). Flipping 13 and 19 changes both \(q_i\) from 1 to 0. Both words still satisfy the displayed conditions. Hence the permission is

\[
(A_1\lor A_2)\land(A_3\lor A_4).
\]

It accepts \(3\cdot3=9\) histories out of 16. Each contribution decides exactly the three settings in which its partner took B and the other pair contains an A, out of eight settings of the other three. The untouched six can retain both parities even in a refused history. For example, take BBAA with \(h_1=0,h_2=1\). Use retained pairs \(01,01\), giving \(q_1=1,q_2=0\). Either parity of mixed \(W\) works by setting \(g_1+g_2=p(W)\). The local obstruction to flipping 13 holds in every such word.

## Certifying the earlier payments

Every one of the 20 histories has a missing word before its probe. Choose \(h=0\) and \(x\ne y\) at each \(P\), making each \(q=1\). On the first tape choose \(S=011000\). On the second choose \((g_1,g_2)=01\) and \(W=110000\). A missing word after a birth certifies its permission. A constant new six admits old pair assignments of both parities, so a fixed-parity old missing set cannot exclude all its fillings. A mixed new six admits just the two old pair assignments of parity \(1+p(\text{six})\), which differ at both paid names. Both must have been missing. Applying this backwards certifies all 17 and 35 preceding payments on their respective tapes.

As an arithmetic check, the counts of local words of even and odd parity are \((900,1920)\) for A, \((0,1860)\) for B, and \((0,1729800)\) for a finished join. These follow from 30 even and 32 odd mixed six-letter words and 15 of each parity for five letters. If \(H_0,H_1\) count words of each parity in \(H\), the first tape gives \(60H_0+124H_1\) missing words. On the second, each \(P,H\) group has \(2H_1\) choices of parity 0 and \(2(H_0+H_1)\) of parity 1. The seed and \(W\) give 60 choices for \((q_1,q_2)=(1,1)\) and 124 choices for each other pair. These formulas agree in all 20 histories with an independent count from the saved physical copies. [Earlier referee’s word counter](../../SELF-ORGANIZE-20261214-001/referee-R1/sample_engine.py)
