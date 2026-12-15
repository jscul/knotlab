# Arbitrarily many distinguishable roles recur on the same passive succession

For every \(k\ge4\), starting at a return to a separate mixed even six \(E_6\), there are \(k\) positive-price ways to spend **two generations of the same last-payment observation**. All give the same whole unmarked relation up to one renaming. Even the physical names of the final two payers can be kept identical. Where their issue sits in that relation changes the distribution of the number of meetings lost between two *older* survivors at its next use with an older name. Every possible older partner counts. Each of these finite local marked states occurs infinitely often almost surely on one unrestricted observed line from the seed. This coexists with [loss of dependence on the starting local state](passive.md). [Frozen event](../plan/roles.md)

## Two actual passive replacements from one six

Write \(M(G)\) for the condition that a group mixes and \(p(G)\) for its parity. Use the [two-completion rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md). Number the current marked six \(Q\) by slots \(1,\ldots,6\). The following names specify one legal preparation whose probability will be charged. They prescribe no action to the actual drawing.

| Family birth | Payers | Receipt and remaining old names |
|---|---|---|
| 1 | \(Q_1,Q_2\) | \(U\), with \(A=Q_{3:6}\) and \(U\) mixed, odd joint parity |
| 2 | \(Q_3,U_1\) | \(V\), with \(Q_{4:6}\) an ordinary triple and \(U_{2:6}\) an ordinary five |
| 3 | \(U_2,V_1\) | \(W\), with an ordinary old four and five |
| 4 | \(U_3,V_2\) | \(Z\), leaving ordinary groups \(Q_{4:6},U_{4:6},V_{3:6},W,Z\) of sizes \(3,3,4,6,6\) |
| 5 | \(Q_4,Q_5\) | An independent \(E_6\). The one remaining original \(Q_6\) is free apart from the main total parity. |

For the first row, if the old consumed pair is opposite, the four left behind have odd parity and therefore mix. If the consumed pair can be equal, both its constant orientations must work, so the four must mix. An ordinary cross of two groups requires each shortened group to mix and issues a mixed six. The double on the triple in row 5 requires an even receipt because an odd one would allow both equal old inputs to be set to the remaining letter. Conversely an even receipt always supplies opposite old inputs, leaving \(Q_6\) unconstrained except by the total. These updates establish the full missing relation at every row.

While \(Q_6\) is still available, apply \(k-3\) expansion batches to two of the current whole sixes, beginning with \(W,Z\). The three disjoint crosses of one batch replace two full groups by two triples and three full groups. Take the two oldest current fulls and corresponding first three slots for one definite legal tape. Then pay \(Q_6,V_3\). This spends the last original of \(Q\) and issues its **passive child** \(S_*\). The old four \(V_{3:6}\) has become a triple. The active part now consists of \(k\) full sixes \(S_j\), including \(S_*\), and \(2(k-2)\) ordinary triples, all mixed at one joint total. The separate even six from row 5 remains available. This takes \(3k-3\) actual family births, and the main total parity is \(k-1\) modulo two, just as in the earlier preparation started at the eight-name knot. No outside group was borrowed. [Expansion construction](proof.md)

In each \(S_j\), spend its slots 1,2 together, then 3,4 together, producing two mixed groups. Cross one slot from each of these two receipts. Let \(T_j\) be the still unused original slots 5,6. Let \(V_j\) now consist of two mixed fives and the new mixed six. The complete extra condition is \(p(T_j)=1\) or \(p(V_j)=0\). Indeed, before this cross the two receipt parities \(a,b\) require \(p(T_j)=1\) or \(a=0\) or \(b=0\). If \(p(T_j)=0\), both toggled orientations of \(a,b\) can pass exactly when they are opposite. Their old sum is \(1+p(V_j)\). [Full two-double calculation](proof.md#constructing-one-common-relation)

Assign the counts \(n_j=2,4,\ldots,2k\) by any permutation to the physically identical starting \(S_j\)'s. Within each \(V_j\) perform that many internal crosses. Alternate one cross between the two fives and one between the two resulting full sixes, choosing the lowest remaining slot in each group. Each two crosses create two more fours and restore two fives and one full six. The parity in the guard toggles on each crossing, and hence returns to its starting value after the assigned even count. Now redeem all \(T_j\)'s, as doubles, in the **same** order ending with \(T_*\). The last issued \(U_*\) is the next passive mark, since these were exactly the last originals of \(S_*\). Between the birth of \(S_*\) and this one there is no other passive replacement. The same physical slots in the same earlier birth pay this last row on all \(k\) tapes. Names of its newest receipt agree by physical birth and slot. Write \(U_j\) for each newly issued group. The prior \(U,V\) in the bootstrap had different, earlier births.

Put \(v_j=|V_j|=16+4n_j\). The complete main-part missing relation now requires

\[
  M(U_j),\qquad p(U_j)=0\ \text{or}\ p(V_j)=0
                                      \quad (j=1,\ldots,k),            \tag{1}
\]

mixing on the \(n_j\) fours, two fives and one six in each \(V_j\), mixing on the outside triples, and one common overall parity. Substitution \(p(T_j)=1+p(U_j)\) proves (1) in both directions. To witness a meeting of each main-part name with the same ambient triple name, set the corresponding \(U_j\) even for a flip in \(V_j\), or \(V_j\) even for a flip in \(U_j\), and fit the total on a spare ordinary group. A queried ordinary group of size at least three can preserve mixing when a letter flips by keeping two of its other letters opposite. A flip of two members of one group can start them opposite. These witnesses and completeness of physical permission parts show that the whole main roster forms one part of size

\[
      s=\sum_j(6+v_j)+6(k-2)=4k^2+32k-12.                            \tag{2}
\]

Match families by expansion count, ordinary groups by their sizes and slots, the \(U_j\)'s by the corresponding families, the ambient triples by any one fixed bijection, and the detached six to itself. Equations (1) and (2) give identical **complete** unmarked relations, including their total. Names outside the starting \(E_6\) family can be held fixed. Each history can end with \(U_*\) playing any one of the \(k\) roles. The next observation needs only the whole current relation and the newly issued six.

## All older uses and an exact least number of lost meetings

On the next draw of the marked part, if exactly one marked name meets an older name, count the lost meetings of two surviving names **both outside the entire marked six**. Otherwise report no such use. At the instant of issue these are precisely the older survivors. Across intervening payments exclusively in disjoint parts, the same test on the first service of the marked part still has the same eligible names. The denominator for the next *global* draw is given below.

Suppose the mark corresponds to role \(i\) of size \(v=v_i\), the paid member is \(x\), and the older partner is \(y\). In the two old completions, a group containing precisely one of these payers toggles its parity. By (1) the exact new factors are as follows. All named old groups shortened by an outside payer must still mix. Call the six issued by this payment \(D\).

| Older partner \(y\) | Effect of the two old completions | Number of old survivors from this part able to meet \(D\), including surviving members of the mark |
|---|---|---:|
| Inside \(V_i\) | \(p(U_i),p(V_i)\) toggle together. Their sum must be one, hence the union of the two shortened sets and \(D\) has fixed parity. It is a separate ordinary part. The complement remains one part. | \(v+4\) |
| In \(U_j, j\ne i\) | Both toggled \(U\)-parities need their respective bodies \(V_i,V_j\) even. Each body separates. | \(s-2-v-v_j\) |
| Inside \(V_j, j\ne i\) | \(V_i\) must be even and \(U_j\) must be even. Both separate. | \(s-2-v-6\) |
| In an ambient triple | \(V_i\) must be even. The shortened ambient triple must be opposite. Both separate. | \(s-2-v-2\) |

These factors are sufficient as well as necessary. In the first row the orientation with \(p(U_i)=1\) sees \(p(V_i)=0\), and the other orientation requires nothing further. In the middle two rows satisfying the displayed fixed parities makes both old guards valid on both orientations. The same holds for the one outstanding old guard in the last row. The overall total supplies the one parity for the remaining part. Every detached \(V_j\) is an ordinary collection of mixed groups, all of size at least four, at its prescribed parity. In the first row the one shortened ordinary body group remains of size at least three. Its separate part contains the mixed remaining marked five, the mixed \(D\), and all the other ordinary body groups. Two names there can flip together at the given total by taking opposite values in one group, or using mixed remainders in two groups and another group to fit the total. Each remaining main part has spare ambient triples. The witness against one ambient name following (1) applies to its unaffected guards and to any remaining ordinary groups. Thus no extra split alters any count in the table. Equation (1) determines these counts. The starting physical menu gives only the part size \(s\).

In the first row the older survivors split into sets of sizes \(v-1\) and \(s-6-v\), each internally complete. Exactly

\[
                    L(v)=(v-1)(s-6-v)                               \tag{3}
\]

old–old meetings disappear. In every other row all \(v\) members of \(V_i\) survive in a separate part, so at least \(v(s-7-v)\) such meetings disappear. The excess over (3) is at least \(s-6-2v>0\) for \(k\ge4\). The frozen least count therefore has **exactly all \(v\) partners in \(V_i\)** for each of the six marked slots. The function (3) is strictly increasing over the assigned sizes, since for \(w>v\) its difference is \((w-v)(s-5-v-w)>0\). Even if large loss counts elsewhere overlap between roles, their least possible counts give different distributions.

The same table gives a single binary test independent of which role is marked. Ask whether exactly one marked member pays with an older name **and** its new receipt \(D\) can meet fewer than half the \(s-2\) old survivors in that part. In the first row \(v+4<(s-2)/2\). The other counts all exceed half because the two largest different bodies have sizes summing to \(24+16k<2k^2+16k-7=(s-2)/2\) for \(k\ge4\). So this new-receipt test counts precisely the same moves as the least loss. No partner, input family or body size is nominated in drawing or scoring it.

For a matched global count \(N\), the respective chances of the binary event **and** of a marked-with-older use attaining its least old–old loss are

\[
 \frac{12v}{N(s-1)}\quad\text{on the next global draw},\qquad
 \frac{12v}{s(s-1)}\quad\text{on the next draw of this part},\qquad
 \frac{v}{s-6}\quad\text{given a marked-with-older use on that draw}.
\]

The last conditioning uses the common immediate service opportunity at the stated cut. Every global draw outside this part contributes zero to the first event. For \(k=4\) the part size is 180, the four sizes are 24, 32, 40 and 48, and the exact least losses are 3,450, 4,402, 5,226 and 5,922. The four part-draw probabilities are respectively 24, 32, 40 and 48 divided by 2,685. In every case **some** old meetings disappear on every marked-with-older use. Whether any meeting disappears, without the further count or the new-receipt comparison, cannot distinguish these roles. [Physical checks across 4,176 uses](../profiles/roles.md)

There is no interchangeable older intact receipt **in this prepared family**. The other guards' sixes have different least losses by (3). The only remaining intact sixes in the main part are the ordinary sixes inside each \(V_j\). For any such six a cross with an older four or five in that same \(V_j\) leaves the older group mixed with at least three members and the six-name group mixed with five. It toggles the parity offset in that guard and the overall total. The complete-part argument after (1) still applies with either offset. Thus a use preserving all old meetings exists for each of those ordinary sixes, while every use of the marked \(U_i\) with an older payer loses old meetings. The detached six has no older partner. This control excludes an automorphism sending the marked receipt to any of the other physical receipts in the prepared family. An unrelated part elsewhere could have a copy of the entire preparation.

## Price and recurrence on one randomly growing lineage

The complete named tape from \(E_6\) has \(m=3k-3+4k+\sum_jn_j=k^2+8k-3\) family births. Before row \(j+1\) there are \(F_j=6+4j\) family names. Rows 1–5 are paid before a separate part appears. After row 5 there is one detached even six and the rest stays one complete part. Indeed the preparation never touches that separate six and ends with exactly one other complete part. Any further division would have persisted. Births outside this family can happen freely. Conditional on a service of this family, all its names compete, **including** those first six detached names. A specified tape, including its fixed choices of slots and order, thus has exact family-draw price

\[
       p_k=\prod_{j=0}^{4}\frac{2}{F_j(F_j-1)}
             \prod_{j=5}^{m-1}\frac{2}{F_j(F_j-7)}\ >0.             \tag{4}
\]

Every stage has another service almost surely. At a global starting total \(N_0\), the stricter event that these are also the next \(m\) global draws uses \(N_0+4j\) in place of the first \(F_j\) of each denominator. This distinguishes free exterior waits from steering the growth. If corresponding tapes are compared at a fixed start, their family totals and their part sizes match at every step. Exterior service times, exterior pairs, and all names they issue can therefore be matched, giving equal whole unmarked relations at the common observation. Occurrences at different dates in a single history identify the same **local** marked state each time the specified role recurs. The whole global roster grows between visits.

Choose any one \(k\) and assignment giving a specified marked role. At an observed \(E_6\) start, the probability of obtaining that role exactly two passive retirements later is at least \(p_k\), uniformly in the complete past of the whole history. For nonoverlapping trials, resume at the first return to \(E_6\) at or after the two retirements of the preceding attempt. This is a stopping time and is finite almost surely by the [uniform two-generation return](passive.md). The last prescribed row is the first that retires \(S_*\) on an agreeing prefix. This makes success of the named preparation measurable by the end of the two retirements. The conditional failure bound over \(h\) attempts is at most \((1-p_k)^h\). Applying it also after each success proves infinitely many occurrences. Intersecting countably many probability-one events gives **all finite \(k\) and all the roles at each \(k\)** on the same passive lineage starting from the first physical issue at the seed.

The part-draw test itself can also be realized infinitely often in each role. Append its first service with the binary event above, costing \(12v/[s(s-1)]>0\) from the verified local cut, and resume attempts after the next retirement. This extra service occurs no later than the next retirement and the same conditional trial argument applies. The proof gives no corresponding frequency per global birth. It shows repeated production and actual use of different finite roles under one weighting and passive observation. It supplies no ability to decode an arbitrary role on one draw, to retain which earlier visit produced the present role, or to sustain a causal intervention through the [four-single redemptions](../free/barrier.md).
