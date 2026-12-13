# How many earlier decisions can make one later meeting impossible?

For every \(k\ge1\), nine births per decision suffice for \(k\) independently variable payments, each between two previously available, mutually exclusive meetings. On the all-high history, withholding **any one** of the first \(k-1\) high births, and keeping all later births through the \(k\)th high, prevents the \(k\)th loss. Switching the selected earlier birth to its rival has the same effect. Both tests use the same surviving physical names. Each high is itself a new loss, and one of its two watched groups supplies the next decision. Positive-length instances occur without changing either draw law. The [selection bound](selection.md) distinguishes repeated finite instances from an indefinitely mediated line.

## One decision on an intact six

Write \(M(R)\) for a word containing both letters on \(R\), and \(p(R)\) for its parity. Lowercase group letters denote parities. Sums of parities below are modulo two. A birth spending \(a,b\) and producing \(H\) requires \(M(H)\) and both old completions with \(a+b=1+p(H)\). A meeting is possible when some two missing words differ on exactly the proposed coordinates. All sixes are numbered internally from 1 to 6. These are labels for matching a witnessed finite occurrence. [Physical two-completion law](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

Start with an intact six \(Q\). At each supported setting outside \(Q\) its slice consists of all mixed words of a single parity \(q\). The starting comparison uses a separated mixed-even six, denoted \(E_6\). A fixed external setting always stays fixed throughout the calculations below. The following are the actual pairs.

| Birth | Spent names | New six |
|---:|---|---|
| 1 | \(Q_1,Q_2\) | \(B\) |
| 2 | \(Q_3,Q_4\) | \(D\) |
| 3 | \(Q_5,Q_6\) | \(C\) |
| 4 | \(B_1,B_2\) | \(P\) |
| 5 | \(B_3,B_4\) | \(S\) |
| 6 | \(P_1,P_2\) | \(T\) |
| 7 | \(B_5,P_3\) | \(W\) |
| 8 | \(T_1,W_1\) | \(J\) |
| 9, high \(X\) | \(S_1,P_4\) | \(X\) |
| 9, low \(L\) | \(J_1,P_5\) | \(L\) |

At birth three the full slice is

\[
 M(B)M(C)M(D)\,[b+c+d=1+q]\,[ (b,c,d)\ne(1,1,1)] . \tag{1}
\]

Each double with even child parity supplies an opposite old pair in both orientations. If all three children are odd, the three old pairs can be oriented to the same constant, violating \(M(Q)\). This also proves sufficiency of (1). After forgetting \(C\), any \(b,d\) can occur except \(b=d=1\) at \(q=0\).

Let \(u=B_6\) and \(G=(P_4,P_5,P_6)\). At fixed effective original parity \(b\) the exact row-seven condition inside \(B\) is

\[
 M(S)M(T)M(W)\,[M(G)\ \text{or}\ t=0]\,
 [b=1\ \text{or}\ s=0]\,[b=u+p(G)+s+t+w]. \tag{2}
\]

This is the four-birth calculation on an intact six. At row eight \(T^-=T_{2:6}\), \(W^-=W_{2:6}\). The exact result is

\[
 M(S)M(T^-)M(W^-)M(J)M(G)\,
 [b=1\ \text{or}\ s=0]\,
 [b+1=u+p(G)+s+p(T^-)+p(W^-)+p(J)]. \tag{3}
\]

Indeed the flip of \(T_1,W_1\) visits both original \(t\)'s with \(G\) fixed. Mixing of each old six at both orientations is equivalent to mixing on its tail. The parity equation follows by substituting \(T_1+W_1=1+p(J)\). All displayed conditions are sufficient as well. [Four-birth identity and legality](../../LOSS-DEPENDENCE-20261212-001/criterion/proof.md#what-the-last-four-births-test)

In (3), at fixed \(b\), high is possible exactly for \(b=1\), because it flips \(s\). For sufficiency keep the surviving pair of \(G\) opposite, \(S_{2:6}\) mixed, and fit the total with \(u\). Low is possible at both \(b\)'s. Keep the other pair in \(G\) opposite and \(J_{2:6}\) mixed, and choose \(s=0\) when necessary. These same choices work at fixed \(q,b,c,d\) whenever (1) allows them. Row eight with no payment also permits either \(b\). Nonempty terminal tables pull back to witnesses at every preceding birth. The original missing tables' fixed total parity and the all-zero allowed word yield the physical K1–K3 checks.

The two rival offers are disjoint, but cannot both be paid in either order. Their four backwards orientations visit all four assignments to \(P_4,P_5\) with \(P_6\) fixed. One makes \(G\) constant, contradicting (3) at every exterior. Each alternative separately can be paid from every supported \(q\), using \(b=1\) for high. This gives a genuine choice with a common physical continuation on \(D\).

## Repetition with literal omissions

Write \(x=1\) for high and \(0\) for low. Equations (1)–(3) give the exact transition for the possible parity \(d\) of the continuing six,

\[
                              x\,d\le q . \tag{4}
\]

Here the inequality is on ordinary bits. Withholding high entirely has the low transition. For every admitted \(d\), all mixed words of that parity on \(D\) occur. More precisely, after fixing all the other available names at this cut, the condition on \(D\) is mixing and its single effective parity. This follows directly from (1), since the later births act only inside \(B\). Therefore the same calculation may be used inside \(D\) at the next decision, choosing witnesses consistent with any surviving exterior. When evidence calls for \(q=1\) at a later decision, it may use a different setting of the **intermediate** exterior from the setting giving \(q=0\). Both can be constructed above the same original exterior of the released \(E_6\).

Prepare cell \(i+1\) on \(Q_{i+1}=D_i\), regardless of the payment at \(i\). From \(q_1=0\), even remains possible at every step and odd is possible precisely when some preceding high was switched to low or omitted. This is a direct induction from (4). Thus every binary word gives legal births with the **same** labelled preparation rows at all cells. At a switched cell, the paid input pair changes there alone. At an omitted cell, the six never issued from that payment is never called for. Match later outputs by their producing birth and slot, even after a literal omission.

Immediately before high, each of the 36 offers \(C_a,D_b\) is possible. Use \(b=p(B)=0\) in (1), choose either compatible orientation of \(c,d\), and keep the five untested letters of each six mixed when flipping its test letter. This uses one fixed setting outside the two groups. After high \(b=1\). At \(q=0\), (1) forces \(c=d=0\), eliminating all 36. At \(q=1\), it allows both \(01,10\), and all 36 survive at one supporting exterior for each proposed pair. Low permits \(b=0\) and therefore leaves all 36 possible for each \(q\). These facts include the precondition in the actual, switched and omitted histories. Withholding the high at the tested cell also preserves the meetings, including when one earlier high is withheld too.

On the all-high word every high is a new measured loss. For every \(i<j\), withholding just \(X_i\) keeps the actual suffix through \(X_j\) legal and preserves all 36 offers after \(X_j\). Substituting the actual rival \(L_i\) does likewise. This treats each earlier decision separately. The same watched \(D_i\) supplies every input of the next cell's first three births, and none of the twelve names tested at \(j\) is spent by the triggering \(X_j\). Any other representative of either watched six gives the same result. The intervening cells replace the entire sending six, while many names elsewhere remain.

For a genuinely fresh comparison, a letter of the high's own receipt \(X\) cannot meet a letter of either \(C\) or \(D\), at **either** incoming parity. The reconstructed parity \(b\) toggles under a single flip on \(X\) with all the other \(B\)-family names fixed, whereas high forces \(b=1\). Two letters within \(X\) can meet, by fixing them opposite and choosing the parity of the other four. After low a receipt letter \(L_1\) can meet \(C_1\), and likewise \(D_1\). For the first comparison hold \(d=0\) and \(s=0\). Equation (1) admits the two joint orientations of \(b,c\), and the parity equation (3) after paying low toggles \(b\) with \(p(L)\) at fixed other internal names. Keep both shortened groups mixed and adjust \(u\) for the initial orientation. The case with \(D_1\) uses \(c=0\). These controls use the receipts that actually exist in each paid history; none is a permissible substitute for an absent receipt in a literal omission. [Named finite checks](../cube_check/check.md)

## What changes about the next decision itself

Choose a particular watched offer \(Y=(C_1,D_1)\). At \(q=0\), paying \(Y\) *first* forces \(b=0\), because its backwards orientations change \(c,d\) together at fixed \(b\), and \(b=1\) allowed only \(00\). Thus the very named high which was paid on the observed word is unavailable after \(Y\). If an earlier high was withheld or switched, the arriving \(q=1\) slice permits \(b=1\), both \(01,10\), and both independent orientations for \(X\) within \(B\). This supplies all four missing words for paying **both** \(X,Y\), in either order. Either payment individually was possible in both preparations. The earlier decision changes their joint permission. Paying \(Y\) uses \(D_1\) and precludes retaining the original complete next cell in that intervention.

A version which keeps all six names of \(D\) in this last comparison costs four further births. Before \(X\), perform rows four through seven on \(C\), with primed output groups \(P',S',T',W'\). Equation (2) says the internal probe \(Y'=(S'_1,T'_1)\) works exactly at \(c=1\). At that parity take the three-name remainder mixed, keep the other five names in each tested six mixed, and fit the total by the old single survivor. At \(c=0\) its \(S'\) flip is prohibited. The two parts now impose independent local tests at fixed \(b,c,d\). Thus \(X,Y'\) together require \(b=c=1\); (1) allows this exactly at \(q=1,d=0\). Either alone can be paid at either \(q\). After an earlier omission the two may actually be paid consecutively and followed by a new cell on the same untouched \(D\); on the original all-high prefix that pair of payments fails. In particular an actual high can remove all 36 \(S'\)-to-\(T'\) choices. The two alternatives \(X,Y'\) at \(q=0\) both force the outgoing parity even. The independent binary input in (4) is supplied by \(X,L\). Identifying the two comparisons would give an incorrect transmission claim.

## Optional matching of the entire surviving roster

The nine-birth version changes one paid pair when a choice is switched. It preserves every common later input but leaves different unused slots available in \(S,J,G\). There is a fourteen-birth version if a comparison instead requests equality of the **entire roster** after each binary choice. After the ninth birth perform these five cleanup births before descending into \(D\).

1. Double the two surviving original \(G\) names.
2. In \(S\) after high, or \(J\) after low, double slots 2,3 to issue \(U\).
3. Cross slot 4 of the same group with \(U_1\).
4. In the other group (\(J\) after high, \(S\) after low), double slots 1,2.
5. In that other group double slots 3,4.

Across the choices the union of originally spent names is exactly \(G\cup S_{1:4}\cup J_{1:4}\). The same single fresh slot \(U_1\) is spent. Indexing outputs by row and slot therefore matches all available names after cleanup. To check that (4) survives, choose the new six from the first cleanup double even. Its two old names are then opposite in both orientations, guaranteeing \(M(G)\) in (3). Keep \(S_{5:6}\) and \(J_{5:6}\) opposite throughout and \(U_{2:6}\) mixed. Every required mixing condition on these parts and their intermediate outputs holds in every backwards orientation. For a low with \(b=0\), the two doubles in \(S\) can choose their output parities to make the old \(S\) even. The old free \(u\) fits the total. For high \(b=1\) gives both values of \(s\) needed by its flip. The same witnesses work for every triple admitted before cleanup. Conversely projecting through the five legal updates cannot introduce an excluded effective parity.

Literally withholding a high and keeping its five actual cleanup rows restores \(S_1,P_4\). Choose the first cleanup-double six even as before. The restored \(S_1\) can set \(s=0\) if \(b=0\): the three-name operation on \(S_2,S_3,S_4\) fixes their effective sum for both orientations, since it transfers \(U_1\) back through its own double. Thus either \(b\) is then available and the omission test still holds. The roster comparison after a **switch** uses different cleanup pairs. Use the nine-birth version when the intervention must leave every subsequent pair literally unchanged.

## Information and work at the stated observation

The terminal named \(C,D\) proposal, after \(k\) binary payments from \(E_6\), is permitted exactly if at least one was low. Equivalently one can ask whether the continuing \(D\) supports an odd missing word, or use its ordinary four-birth test with one final proposed meeting. On the all-high input, any exact reader supplied **only** the \(k\) raw choices must inspect all \(k\): changing any unread choice gives the opposite answer for the same terminal names. Reading all \(k\) and retaining one bit attains this bound. The number of actual earlier binary decisions individually necessary for the final loss is \(k-1\), plus the immediate triggering high. There are \(9k\) local births and \(6+36k\) names in the complete released family at this cut. Distinct one-birth interventions are separate comparisons, with no assertion that all \(k\) intervention histories had to occur in the draw. With the named current menu already supplied, the terminal query is a single lookup. These prices give neither a growing online memory requirement nor hardness for reconstructing a general history.
