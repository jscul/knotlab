# Why the three-gadget hand tape permits the later births

**Confirmed on this tape.** The proposed pair \(R=(328,36)\) is legal in nine of the 64 contribution histories. In 28 histories an earlier payment used at least one of its names. In the remaining 27 refusals both names survive, and an even parity on eight surviving names prevents those two from flipping together. The final pair \((36,37)\) is legal in all 39 histories in which both its names survive. [Saved payments](../results/levels_ref_g3_g3_four_levels_live0.json)

## Before the first payment

Write \(x_n\) for the bit on name \(n\) and \(p\) for parity. All sums are modulo two. A missing word assigns every unpaid name and has no filling on the paid names. A payment needs two missing words differing exactly on its proposed pair. Its fresh six must be mixed in a new missing word. If the six has parity \(z\), the two assignments to the old pair have sum \(1+z\), and **both** must be missing. This follows directly because the eight-name primitive accepts an odd word or a constant word. [Primitive derivation](../../THREE-INPUTS-20261214-001/referee-R1/parity_proof.md)

Each of the three gadgets has two retained letters and a collection of 16 copies grown from its two contributions. Write \(h_i\) for the parity of that collection's unpaid letters. In every history \(h_i=0\) is available. The value 1 is also available exactly when at least one of the two contributions took way A. Fix actual words inside each collection realizing the chosen \(h_i\). The retained pairs are \((13,14),(19,20),(31,32)\). Each pair must differ or have \(h_i=1\). Write \(q_i\) for the sum of the pair and \(h_i\). These conditions force the copies of that gadget to take odd words in any proposed filling. [Local gadget calculation](../../THREE-INPUTS-20261214-001/referee-R2/parity.md)

Let \(s=x_7+x_8\) at the seed, \(t=x_{25}+x_{26}\) at the copy that issued names 21 through 26, and \(w=p(33,\ldots,38)\) on the untouched six. The group issued on \((5,6)\) contains that middle copy, the third gadget and the untouched six. Its parity is \(q_T=t+q_3+w\). The exact additional conditions on the outside names are

\[
\begin{split}
&33,\ldots,38 \text{ have both bit values},\\
& t=1\ \lor\ q_3=0\ \lor\ w=0,\\
& s=1\ \lor\ q_1=0\ \lor\ q_2=0\ \lor\ q_T=0,\\
& s+q_1+q_2+q_T=1 .
\end{split}
\]

For the second condition, a constant at the middle copy would admit odd fillings in the attached third gadget and untouched six precisely when \(q_3=w=1\). For the third, deleting the seed leaves groups of 17, 17 and 19 copies, each sharing two names with it. If the seed's two letters agree, a constant there would admit odd fillings in all three groups when their parities are all odd. The total parity condition comes from the 54 copies. Each of the displayed exclusions rules out the corresponding constant, and the total rules out an all-odd filling. [Base payments](../results/gadgets_base_3.json)

## The eight names of even parity

Denote the receipts of the first four payments by \(Z=327\text{–}332\), \(Y=333\text{–}338\), \(V=339\text{–}344\), and \(D=345\text{–}350\). When the first gate \(G_1\) pays \((7,13)\), both old orientations of 13 must work. This forces \(h_1=1\). The sum \(s+q_1\) becomes

\[
C=x_8+x_{14}+p(Z)=1+q_2+q_T .
\]

If \(q_2=q_T=1\), one old orientation has \(s=0,q_1=1\), which the seed excludes. When \(G_2\) then pays \((19,33)\), its two old orientations flip both \(q_2\) and \(q_T\). To avoid \((1,1)\) in both orientations we need \(q_2+q_T=1\). Consequently \(C=0\) in every missing word. The six \(Z\) contributes to this even set together with names 8 and 14.

When \(G_3\) pays \((25,31)\), these eight names remain. Thus \(Q=(20,327)\) cannot flip together there. Its rival \((334,335)\) also leaves all eight names. \(R=(328,36)\) would then change only 328 in the even set. This accounts for all 27 live-pair refusals of \(R\), the histories in which all three gates paid their named pairs. In the other 28 refusals \(G_2\)'s rival spent 36, \(G_3\)'s rival spent 328, or both occurred.

The same reasoning gives every refusal of \(Q\), whose names are available in all 64 histories. If \(G_1=G_2=1\) and \(G_3\) pays its rival \((328,329)\), replace those two names in \(C\) by \(V\). The sum on the new set is 1 since the old pair had sum \(1+p(V)\). It still contains only 327 of the two names of \(Q\). If \(G_2=0\), the second gadget has \(h_2=0\) and \(x_{19}+x_{20}=1\). Its rival and the third payment both preserve that pair, so 20 cannot flip alone there.

## Missing words in the accepting histories

Take \(G_1=0,G_2=1\). The first payment uses its rival \((34,35)\), the second pays \((19,33)\). Choose \(h_1=0,h_2=1\). Then \(q_1=1\), so the base conditions require \(s=q_2+q_T\) and exclude \(q_2=q_T=1\). The second payment flips both \(q_2,q_T\) and hence forces \(s=q_2+q_T=1\). It also flips \(w\), so \(t=1\) or \(q_3=0\). In the two backward payments substitute \(x_{34}+x_{35}=1+p(Z)\) and \(x_{19}+x_{33}=1+p(Y)\). Writing \(m=x_{36}+x_{37}+x_{38}\) gives

\[
p(Y)+x_{20}+t+q_3+p(Z)+m=0 .
\]

If \(G_3=1\), choose \(h_3=1\). Paying \((25,31)\) flips both \(t,q_3\). Both old orientations must avoid \((t,q_3)=(0,1)\), so \(t=q_3\) and \(p(V)=x_{26}+x_{32}\). If \(G_3=0\), the third gadget has \(h_3=0,q_3=1\), and we take \(t=1\). Thus \(t+q_3=0\) in both cases. Pay \(Q=(20,327)\), with \(x_{20}+x_{327}=1+p(D)\). The remaining condition on the receipts and \(m\) is

| Third payment | Remaining parity |
| --- | --- |
| \((25,31)\) | \(p(Y)+p(328,\ldots,332)+m+p(D)=1\) |
| Rival \((328,329)\) | \(p(Y)+p(330,331,332)+m+p(D)+p(V)=0\) |

The following exterior words satisfy these parities and the mixing requirements. Each string lists bits in increasing name order. In both rows set \((7,8)=(13,14)=01\), \((36,37,38)=001\), and \(Y=V=110000\).

| Third payment | Other retained letters | Surviving letters of \(Z\) | \(D\) |
| --- | --- | --- | --- |
| \((25,31)\) | \(26=32=0\) | \(328\text{–}332=00100\) | \(100000\) |
| Rival \((328,329)\) | \((25,26)=(31,32)=01\) | \(330\text{–}332=100\) | \(110000\) |

Each row supplies a missing word after paying \(Q\), certifying its permission in all 12 histories with \(G_1=0,G_2=1\). In the first row, flip 328 and 36. The sum is preserved, the surviving letters of \(Z\) remain mixed, and the opposite letters on 37 and 38 keep the original six mixed in every old orientation. The two words use the same fixed interior letters. They certify \(R\) for all nine histories with \(G_1=0,G_2=G_3=1\).

For each of the two \(R\) words, all 16 backward orientations satisfy the compressed base conditions. A second check supplies the actual interior letters and excludes a filling of all 58 physical copies for both words in each of the nine histories. It tests the all-odd equations and then every possible single constant. At opposite total parity any filling with several constants would imply a filling with one constant by the connected-copy parity criterion. As a control, flipping 328 and 8 from the displayed first word preserves total parity but satisfies only eight of the 16 orientations and admits a physical filling in every one of the nine histories. The second row also passed all 16 orientations and the physical check in each of its three histories. [Certificate checker](parity_three.py) · [Check results](parity_three.json) · [One-constant criterion](../../SELF-ORGANIZE-20261214-001/referee-R1/sample_engine.py)

## Why the final pair only needs its names to survive

When \(G_2=0\), its rival spent both 36 and 37. When \(R=1\), that payment spent 36. In the other 39 histories, names 36, 37 and 38 survive on the same original copy. Start with any missing word and reset those three letters to \(01b\) or \(10b\), choosing \(b\) to preserve their combined parity. In either replacement the copy accepts only odd words, and the original three letters would accept the same odd fillings. Thus the same missing word on all other names gives two missing words differing on just 36 and 37. This argument also shows why each rival on the hand tape can be paid at its designated stage. Each uses two of at least three live names from one copy.
