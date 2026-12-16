# Two separate answers and one actual meeting

**Standard statement.** At the specified 36-name cuts, the issue on \(q=(7,8)\) admits an odd missing word exactly when X takes the other-six partner. The corresponding property on \(p=(13,14)\) depends on Y alone and holds exactly when Y takes the other-six partner. Each answer is also given by its own four-payment test. Without making either test, the same pair \((39,45)\) is offered exactly on OO. The matched control gives a different offer after two ways of spending the *identical* four companion names. All assertions hold in both orders of the earlier payments.

**Nearest known result.** The previous two-choice example had a common final refusal while both individual issues always passed their tests. The earlier joint criterion required two test sequences to succeed together. Here the individual responses vary separately and the deciding payment takes one name from each original issue immediately. [Earlier two choices](../TWO-CHOICES-20261215-001/variation.md) · [Joint projection](../JOINT-PAYMENT-20261215-001/criterion.md) · [Frozen test](design.md)

## The two roles before their payments

Write \(M(G)\) when a group's letters contain both values and \(\pi(G)\) for parity. The seed on 1–8 has as its missing words the nonconstant even words. A resulting word is missing precisely when its new six is mixed and both old payer fillings of parity \(1+\pi(\text{six})\) are missing at the same surviving setting. Those are exactly the allowed old inputs of a mixed new six. A constant six allows at least three old fillings, which cannot all be missing at fixed total parity. Thus each payment flips the missing total, and a pair is offered if two missing words differ on precisely that pair. [Physical update and separation](../EIGHT-MAKERS-20261211-001/proof/identities.md)

The seed payment (1,2) leaves two mixed sixes of odd joint parity. A constant old six remainder would force an odd new six and hence both equal old inputs, one of which would make the old seed constant. Each of (3,9), (4,10) then takes one name from each old group. The two required orientations vary both removed letters, hence both shortened groups must remain mixed. This condition, a mixed new six and the flipped total are sufficient. At the 20-name opening we consequently have four mixed groups at odd total,

\[
 A=(5,6,7,8),\quad B=(11,12,13,14),\quad
 D=(15,\ldots,20),\quad W=(21,\ldots,26).
\]

X takes 15 with 5 (C) or 22 (O). Y takes 21 with 11 (C) or 16 (O). All are crosses between mixed groups whose remainders stay large enough to mix. They can occur in either order. If X takes 5, exchanging its partner with 7 is a symmetry since both are in \(A\). If it takes 22, put the only one of \(A\) at 7 and give 22 zero in a mixed \(W\). The exchange makes \(A\) constant. At least one other group can mix with either parity to fit the old total. This counterexample works also when X is second, after either Y choice. For Y, exchanging 11 and 13 is within \(B\). Exchanging 16 and 13 fails by giving \(B\) its only one at 13 and \(D\) a mixed word with 16 zero. The same proof covers both preceding X choices. These are literal transpositions fixing every other name. Exchanging the two actual payers instead fails on **all** four main arms since they belong to different mixed groups.

After both crosses the old groups are shortened by exactly the indicated names. The issues from X and Y are each a mixed six and total parity is odd again. Identify their slots by their actual producer when the order changes, keep old surviving names fixed and retain this matching at every subsequent payment. The full relation at the cut agrees in the two orders. The chronological records can still distinguish them. Permutations within the original groups transport all the named roles together to their other representatives.

## What can pass through \(q,p\)

Let \(R\) be what remains of the two A companions 5,6 and \(S\) what remains of the two B companions 11,12. Thus \(|R|=1\) on X=C and 2 on X=O, and \(|S|=1\) on Y=C and 2 on Y=O. The other four groups are the survivors of D and W and the issues from X and Y. Write \(Z\) for these names and \(M_*(Z)\) for mixing in all four groups.

Pay \(q\) for \(U=39\text{–}44\), then \(p\) for \(V=45\text{–}50\). Put \(u=\pi(U)\), \(v=\pi(V)\). The full missing predicate is

\[
\begin{gathered}
  M(U)M(V)M_*(Z),\qquad
  M(R)\ \lor\ u=0,\qquad M(S)\ \lor\ v=0,\\
  \pi(R)+\pi(S)+\pi(Z)+u+v=1.                                   \tag{1}
\end{gathered}
\]

Indeed the two possible old \(q\) fillings are opposite when \(u=0\). When \(u=1\), both 00 and 11 must make \(A\) mixed at the **same** \(R\), requiring \(R\) itself mixed. The identical argument applies to \(p\) in \(B\). The pairs are disjoint, so every combination of the two fillings on each is required at the same setting on \(R,S,Z\). Adding their input parities \(1+u,1+v\) gives the last equation.

Even support on each issue occurs on every arm, including \(u=v=0\). An odd \(U\) occurs precisely when \(R\) can mix, and an odd \(V\) precisely when \(S\) can mix. For any permitted \(u,v\), choose the required remainders mixed and use a mixed group of \(Z\) to fit total parity. The resulting missing word pulls back through both old payments and verifies their legality. In particular, both receiving pairs and their actual issued names are present in all comparisons.

The separate four-payment test on an intact issue of parity \(t\) works at **each fixed supporting exterior** as follows. Double it twice for \(E,F\), and cross its fifth name with one E for \(G\). With its last original name \(r\), the five E survivors \(L\), and \(f=\pi(F),g=\pi(G)\), the exact table requires \(M(L)M(F)M(G)\), \(t=1\) or \(f=0\), and \(r+\pi(L)+f+g=t+1\). It is nonempty at either entrance. At even entrance reversing \(r\) and an F letter would violate \(f=0\). At odd entrance hold the unmarked F letters mixed and take \(r\) to fit the total, which that reversal preserves. Thus on its own copy of the 36-name cut the U test ends by trying the still-living (44,57) and the V test ends by trying (50,57). In each copy the first three payments are legal, and the fourth works exactly with odd support on its tested issue. [Single-issue calculation](../FREE-PERMISSION-20261215-001/minimum.md)

## A common setting for the scored pair

For any two disjoint receiving pairs let \(z\) include every old survivor apart from their inputs. Write \(K_{uv}(z)\) for the requirement that, at this \(z\), all four orientations of old payer parities \(1+u,1+v\) are missing. The new missing table is \(M(U)M(V)K_{uv}(z)\). A reversal of \(U_i,V_j\) changes **both** \(u,v\). Hence for any slots the exact condition for an offer is

\[
             \exists z,u,v\quad K_{uv}(z)\,K_{1-u,1-v}(z).       \tag{2}
\]

Necessity uses the old exterior common to the two actual missing words. For sufficiency take the other five letters in each issue mixed. Choose each marked letter to fit its starting parity. Reversing both preserves mixing, and the second term admits the reversed word at the same \(z\). Both old joins therefore pull back with all their required orientations. This argument also shows why two marginal parities witnessed on different exteriors alone would be insufficient.

On OO set \((5,6)=(11,12)=01\), choose a mixed odd word on the four survivors of D, a mixed even word on the four survivors of W, and mixed even words on both earlier issued sixes. At this one exterior, both \(K_{00}\) and \(K_{11}\) hold. For (39,45), put two ones among the five unmarked letters of each issue and take both marked letters zero. Reversing them produces two mixed odd words at the same exterior. In the old relation the four pairs of opposite fillings work for the first word and the four pairs of equal fillings for the second, since each receiver's own companions are opposite throughout. One can also start with the marked letters unequal, using one marked 1 and one unmarked 1 in its issue. On any C arm at least one whole issue is forced even and the reversal fails at **every** exterior. The same proof works for all \(6\cdot6=36\) choices, with a consistent permutation of slots within each observed issue. The actual trial at 36 precedes any solo-test payment.

| X,Y choices | X swap with 7 | Y swap with 13 | \((|R|,|S|)\) | U odd / solo test passes | V odd / solo test passes | Offers among the 36 |
|---|---|---|---|---|---|---:|
| CC | Yes | Yes | (1,1) | No | No | 0 |
| CO | Yes | No | (1,2) | No | Yes | 0 |
| OC | No | Yes | (2,1) | Yes | No | 0 |
| OO | No | No | (2,2) | Yes | Yes | 36 |

Holding Y at O, changing X alone changes the offer on (39,45), and holding X at O, changing Y alone does likewise. Every feasible named history has positive weight, since each offered pair has positive probability in the full finite menu. On these four preparations the individual counts predict the separate responses. Their sum predicts the cross because it must be four. A sum of three does not identify which solo test passes.

## Identical spent names and different answers

Return to the same four groups at 20 and spend exactly \(5,6,11,12\). In both prescribed pairings there are zero companions at both receivers and the same old names survive. Denote the issues of the two early payments by \(I,J\), of parities \(i,j\). Keep D and W intact. All four groups \(I,J,D,W\) must be mixed. For brevity put \(h=i+j+\pi(D)+\pi(W)\).

- **Paired, (5,6) and (11,12).** When 5,6 pay, both old orientations preserve mixing in \(A\) exactly when \(q\) is itself mixed or \(i=0\). For even \(I\) the two old inputs were obligatorily opposite. The other payment gives \(M(p)\) or \(j=0\) in \(B\). After \(q,p\) pay, the entire additional condition on the two mixed outputs is
  \[
                 (u=0\ \lor\ i=0),\qquad
                 (v=0\ \lor\ j=0),\qquad h+u+v=1.
  \]
  Fix \(i=j=0\) with mixed issues and choose mixed D odd, W even. Both \(00\) and \(11\) for \(u,v\) work there. Both issues admit even and odd separately and pass their solo tests, and all 36 cross payments work at this same exterior. In particular all equal fillings on \(q,p\) work because the spent companions in each older group were necessarily opposite.
- **Crossed, (5,11) and (6,12).** Each cross demands mixed remainders on both old groups. After the two crosses \(q\) and \(p\) must each already be opposite. They are legal payers, but their outputs require \(u=v=0\) and \(h=1\). These conditions and the six mixing requirements suffice. Both intact issues admit even only, both individual fourth trials fail, and all 36 crosses are refused.

The two payments in either control can be reordered by matching their full issues by producer. To compare the **changed partners** for these unordered control pairs, take the common first-pair payer 5 and common second-pair payer 12 as references for identifying their respective partners. The transpositions tested against 7 and 13 are then (6,7) and (11,13) on paired, both preserving, and (11,7) and (6,13) on crossed, both changing. For the paired case the other move does not shorten the group being exchanged. For the crossed case the two places still occupy different mixed groups even if the other cross has already been taken. Put the reference receiver's only group one at that place and the partner zero as before. The original fixed payers 15 and 21 participate only in the four main preparations.

Thus identical individual and total companion counts can give opposite solo answers and opposite actual offers. Pairing the removed companions together allows their forced opposite orientations to keep an old group mixed. Crossing them imposes mixing on the surviving group itself. Even the two earlier transposition answers match between CC and paired, and between OO and crossed, although the downstream permissions reverse in each comparison.

Across the registered preparations and controls there is **no reversal of the whole-state offer at fixed two odd-response values**. OO and paired both give the common setting demanded by (2). On every other arm at least one odd response is absent. At a *pinned* exterior, old constraints still matter. For example at OO, both companion pairs may instead be constant on a supporting even-even setting, eliminating the odd-odd alternative there. More generally fixed-parity independent factors forbid a cross between them regardless of the marginal possibilities that their own exteriors supply. Equation (2) identifies exactly what the common exterior must permit.

The earlier selected payments genuinely change which older fillings must coexist, which changes the ordinary offer between two distinct living names without another exterior payer. Their early issues remain in the relation even though none pays again. The reader supplies the preparation, comparison of partner transpositions and names used in the solo tests. Growth uses its usual joined constraints, chooses no assigned word, and receives no separately computed count or symmetry bit.
