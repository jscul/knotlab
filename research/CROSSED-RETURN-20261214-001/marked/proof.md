# One newest six in arbitrarily many distinguishable roles

For every \(k\ge4\), one reachable present admits \(k\) different chances for the same event on the next unrestricted draw. Mark only the six names just issued. Ask whether exactly one of them pays with an older name and **every meeting among old survivors remains possible**. The complete unmarked relation agrees in all \(k\) histories under a matching fixing every name present before the last \(k\) payments. All available names belong to **one** permission part, and service of the newest six has the same probability in every case. At any fixed depth reached by consecutive successes, the next two draws still distinguish the initial \(k\) roles, even when all successful partners are allowed at every step.

The earlier four probabilities used four different unmarked relations after preparation. Here the only difference in the present is which six was issued last. Its mixed words still have only one parity at each fixed exterior. Exterior partners make the different responses observable. The order bringing a specified role last is supplied, and the proof assigns no prior over these histories. [Earlier four-way comparison](../../AFTER-USE-20261214-001/four/check.md) · [Frozen test](../plan/marked.md)

## Constructing one common relation

Write \(M(G)\) for the condition that the letters of \(G\) contain both values, and \(p(G)\) for their parity. All sums of parities are modulo two. A word after a birth is missing exactly when the new six is mixed and both old assignments with payer sum \(1+p(\text{new six})\) were missing. The fixed old total parity excludes a constant new six. A named pair is legal when two missing words differ on just those names. A missing word after a proposed tape pulls back to witnesses certifying all its payments. All parts of a physical menu are complete and the missing relation factors across them. Consequently distinct parts cannot rejoin. [Birth identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md) · [Physical complete menus](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md)

Pay one seed pair, for example \((1,2)\). The old six \(A\) and new six \(B\) now both mix and have odd joint parity. Indeed a constant \(A\) would force odd \(B\), allowing the constant old seed in one of the two required old orientations. Conversely mixed \(A,B\) of odd joint parity supply both. Whenever names from two separate ordinary mixed groups are crossed, and both shortened groups still have at least three names, the shortened groups must mix and the new six must mix. At both orientations this is precisely what the two old mixing conditions require. Within a collection of such groups at a common total, that total switches and no other condition is added.

Take the two full sixes, cross three disjoint pairs between them using three old names from each, and keep all three outputs. This leaves two triples and three ordinary full sixes in one part. Repeatedly take two full sixes and repeat those three payments until there are \(k\) full sixes \(S_1,\ldots,S_k\) and \(2(k-2)\) ordinary triples. An explicit order takes the two oldest whole sixes each time and crosses their corresponding first three slots. Their names have no later significance as watched partners.

Inside each \(S_i\), pay the first pair for \(A_i\) and the second pair for \(B_i\), leaving the last pair \(T_i\). Put \(t_i=p(T_i)\), \(a_i=p(A_i)\), \(b_i=p(B_i)\). Its old parity is \(t_i+a_i+b_i\). Both outputs must mix, and \(t_i=1\) or \(a_i=0\) or \(b_i=0\). Otherwise one backwards orientation can make \(S_i\) constant. Now cross one name of \(A_i\) with one of \(B_i\), producing \(C_i\). Let \(V_i\) be the union of their two mixed fives and mixed \(C_i\), and \(v_i=p(V_i)\). The old \(a_i+b_i=1+v_i\). If \(t_i=0\), both orientations must avoid \(a_i=b_i=1\), exactly \(v_i=0\). Thus the full local condition, besides mixing of the groups and the overall total, is

\[
                t_i=1\quad\hbox{or}\quad v_i=0.
\]

The original \(p(S_i)\) is \(1+t_i+v_i\). This derives the condition at each complete ambient exterior.

Choose \(n_i=2i\) for \(i=1,\ldots,k\). Within \(V_i\) take \(n_i\) further crosses, alternating the following two operations. Cross one member of each of the two fives, which leaves two fours and issues a second full six. Then cross one member of each of the two sixes, which leaves two fives and issues one full six. Always take the lowest surviving slot in each selected group for a named replay. The number of fours increases by two per two operations. Each such crossing switches the parity representing the *old* \(v_i\) and adds four to \(|V_i|\). No group drops below four. After the last crossing in this family, the whole \(V_i\) has \(n_i\) mixed fours, two mixed fives, and one mixed six \(X_i\), the result of that crossing. In particular,

\[
               |V_i|=16+4n_i,\qquad
               t_i=1\quad\hbox{or}\quad p(V_i)=n_i\bmod2.             \tag{1}
\]

In addition to (1) for every \(i\), the complete missing relation requires mixing in each ordinary group, including the initial triples, and just one overall total parity. All these requirements are sufficient by the successive two-completion updates. The following argument also proves this relation nonempty.

**Every pair can meet.** This remains true after any of these internal crosses leaving the ordinary groups of size at least three. To flip two names outside all the \(T_i\), set every \(T_i\) opposite. Each ordinary group containing one flipped name can keep two of its other letters opposite. For two flipped names in the same group, start them opposite. For a single flip inside \(T_i\) whose partner is outside \(V_i\), set \(p(V_i)\) equal to the right side of (1), so both values of \(t_i\) work. This can be done separately if the other flip is in another \(T_j\). If the other flip is inside the same \(V_i\), take \(t_i=0\) and \(p(V_i)\) equal to the right side of (1) before the flip. After it, \(t_i=1\). An unqueried ordinary group inside \(V_i\) can fit the starting \(p(V_i)\). If both names lie in \(T_i\), start them opposite. A separate untouched ordinary triple fits the common total in all comparisons. There are at least four of these triples, so one is always available. This gives two complete missing words at exactly the required flip.

Prepare each family up to its last cross, then take the \(k\) final crosses in any order. They have disjoint inputs and none uses another's issued names. Match final sixes by the **paid pair that issued them** and match their slots, keeping the entire prior roster fixed. Under this single renaming even the collections of physical eight-name knots coincide. Thus the whole allowed relation agrees, before or after forgetting witnesses. Taking family \(i\) last marks \(X_i\). Leaving the mark out gives the same law for **all** later unmarked observations by transporting each subsequent pair and issued slots. More generally, any whole-state matching also taking mark to mark couples the entire marked future, since both the birth law and the drawing commute with that matching.

There are \(L=6k-5+\sum_i n_i=k^2+7k-5\) payments, giving \(N=8+4L=4k^2+28k-12\) available names. Since the terminal relation has one complete part, the factorization and non-rejoining property show every prefix did as well. Terminal witnesses ensure each intermediate payment was legal. Consequently every specified preparation order has exactly the same price from the seed,

\[
          \prod_{j=0}^{L-1}\frac{2}{(8+4j)(7+4j)}.
\]

For \(k=4\) the four last roles can also be realized by independently exchanging the first and second *pairs of families* in the terminal order and reversing the order inside both pairs. These are two choices of how to order commuting payments. They add no special permission to the law.

## Every older partner at the next draw

In a part containing \(N\) names that is the whole menu, the uniform eligible first name followed by uniform legal partner gives each unordered pair weight \(w_N=2/[N(N-1)]\). All six marked slots are exchangeable. Fix one of them \(x\in X_i\). Every older name is available as its partner.

* If the older partner lies inside \(V_i\), it is in a different ordinary group with at least four names. This is an ordinary internal cross. Both shortened groups have at least three names, (1) switches its parity offset, and the argument proving that all pairs meet still applies. Every surviving old meeting remains possible.
* If the partner is outside \(T_i\cup V_i\), the two backwards orientations flip \(p(V_i)\) while holding \(T_i\) fixed. Both require \(t_i=1\). The former two \(T_i\) names could meet every other old name, and now can meet only each other. At least one old meeting disappears.
* If the partner is in \(T_i\), the two backwards orientations toggle \(t_i,p(V_i)\) together. The one with \(t_i=0\) needs \(p(V_i)=n_i\bmod2\). Hence \(t_i+p(V_i)\) is fixed in every required old completion and so is the parity of the surviving names of \(T_i\cup V_i\) **together with the new six**. A flip of one old survivor there with one outside is impossible. There are old survivors on both sides, which could meet before the payment.

Let \(E\) be the event that the next global payment spends exactly one of the marked six with an older name and removes no meeting of old survivors. No older name, group identity, success or opportunity is supplied to the drawing. The service probability \(6(N-6)w_N\) is common. The calculation gives

\[
 {\Pr}_i(E)=6(|V_i|-6)w_N,\qquad
 {\Pr}_i(E\mid\text{service})=\frac{|V_i|-6}{N-6}.                 \tag{2}
\]

At \(k=4\), 39 payments give \(N=164\). The unconditional probabilities are \(54,78,102,126\) divided by \(6683\) and the corresponding service-conditional probabilities are \(9,13,17,21\) divided by \(79\). Distinct laws on all \(k\) marked presents follow already from (2). In particular a full-relation isomorphism cannot carry one of these designated \(X_i\) to \(X_j\) at \(i\ne j\). There is no single-sample decoder from this binary event, which has probability strictly between zero and one in all cases.

Every whole intact issued six still present is one of the \(X_j\). The other old groups now have two to five surviving names. Thus in the history ending at \(X_i\), **no intact older issued six** can be exchanged with it under an automorphism. This conclusion concerns older physical receipts. For a positive exchange control, use \(n_i=2i-1\) internal crosses instead. Each \(V_i\) then contains two full mixed sixes, the last output and an older one. Its predicate sees both exactly through their mixing and their equal roles in \(p(V_i)\). Exchanging their six coordinates is an exact whole-relation automorphism fixing all other names. Formula (2) still distinguishes the \(k\) families from one another. It now gives exactly the same law for the marked six and its older substitute in the **same** family.

## Keeping the very last physical payment fixed

There is a stronger comparison in which all histories pay exactly the **same physical pair** at the last birth. Form all \(k\) initial guarded families first, in one fixed order, so their two original fives have the same physical names in every history. Select one name in each of those fives to reserve. On their first internal cross use other names. Both reserved names are then in different fours. Fours are never needed for the remaining alternating crosses. Assign the counts \(2,4,\ldots,2k\) to the \(k\) families by a permutation, keeping the total work and the final family index fixed. Use the same fixed order for the following \(k\) closing crosses.

* **Two reserved inputs.** In each family cross its two reserved names. The last family always pays its same two original names, on the same birth and with the same fresh slots. Its two reserved fours become triples. For an assigned count \(n_i\), the older groups inside \(V_i\) now comprise two triples, \(n_i-2\) fours, two fives and one older whole six, plus the newly marked six. The new guard retains (1) with its offset toggled. All surviving names still constitute one complete part. Within \(V_i\), paying with an older triple releases its opposite pair. The other older groups admit a cross preserving all old meetings. Outside \(V_i\) the previous two cases still give a loss. The number of successful older partners per marked slot is consequently \(4n_i+8\). The older full six in that \(V_i\) exchanges with the newest by a full-relation automorphism.
* **One reserved input and one matched fresh input.** Put aside the last *even* expansion cross in each family. After the variable work, run these \(k\) crosses in one fixed order. Their particular inputs may vary with the expansion. Their issued sixes \(Y_i\) have the same birth and slot numbers in every history because the total earlier work is fixed. In a common subsequent order close each family by crossing the first reserved name with the first name of \(Y_i\). Every closing has the **same literal physical payers** across histories. The reserved four becomes a triple, \(Y_i\) becomes a five, and the closing issues the only remaining intact six in that family. The corresponding older groups now number one triple, \(n_i-1\) fours and three fives. The successful-partner count is \(4n_i+11\). No other intact older six in the complete present reproduces the marked law, since each belongs to a family with a different assigned \(n_i\).

In each comparison, match the guarded families by expansion count, their retained pairs by slots and their ordinary groups by sizes. Match the original unguarded triples as well. Equation (1) with the closing parity offset, mixing and the total prove equality of the complete unmarked relations. The two ways of closing are separate controls with different group counts. Fixing the last physical pair in each control does not require a pre-payment isomorphism preserving that pair. Such an isomorphism would extend to a matching of the fresh output and preclude different marked laws.

The new common count is \(N'=N+4k\), and all specified histories have the same product of global pair prices, with \(k\) extra factors. At \(k=4\) this gives \(N'=180\), and the last specified pair has price \(1/15400\). The service probability is \(174/2685\). The four unconditional no-loss probabilities have numerators \(16,24,32,40\) over \(2685\) in the first control and \(19,27,35,43\) over \(2685\) in the second. These are probabilities on the free draw *after* all preparations.

## The actual result can pay again

After a success \(E\), mark **only the six just issued**. Use the same event on the next free draw. In the even-\(n_i\) construction that new issue is again the only full six in its \(V_i\). Each such payment involves the previous issue, enlarges \(V_i\) by four, keeps all the names in one complete part and toggles the local parity offset. None of these observations chooses a partner or excludes any competing payment from the draw probabilities.

For an actual run of \(r\) consecutive successes write \(c_d\) for the number of ordinary groups of size \(d\) in this \(V_i\), excluding the newest six. Initially \(c_3=0,c_4=n_i,c_5=2\). Success can now also have produced ordinary triples within \(V_i\). A cross to such a triple requires its two survivors to be opposite and loses an old meeting. The previous calculation proves that the only successful older partners are in a four or a five of this same \(V_i\). Their number per marked slot is \(u=4c_4+5c_5\).

| Actual older partner | New counts \((c_3,c_4,c_5)\) | New number of successful partners per marked slot |
|---|---|---:|
| A member of a four | \((c_3+1,c_4-1,c_5+1)\) | \(u+1\) |
| A member of a five | \((c_3,c_4+1,c_5)\) | \(u+4\) |

Both types count every slot. The old mark shrinks to a five, the older partner's group shrinks by one, and the new issue is the next mark. Let \(n=N+4r\) count all available names at this cut. The next one- and two-draw probabilities, with free competition on both draws, are

\[
\begin{split}
  \Pr(E)&=6 w_n u,\\
  \Pr(E,E)&=36 w_n w_{n+4}\{4c_4(u+1)+5c_5(u+4)\}\\
          &=36 w_n w_{n+4}(u^2+u+15c_5).
\end{split}                                                       \tag{3}
\]

These two probabilities recover \(u,c_5\), hence \(c_4\). Along every successful run \(c_3=c_5-2\) and

\[
                          n_i=c_4+2(c_5-2)-r.                      \tag{4}
\]

Equation (4) follows immediately from either count update. At **any fixed \(r\)**, two different initial roles therefore have different next one- or two-draw distributions, for **every** choice of the successful older partners so far. Each last mark is a new physical result and the preceding one has actually paid. No previous receipt needs to remain designated. Equation (4) uses the depth of the comparison and the known starting size. Reconstructing these probabilities from samples would require a statistical procedure beyond this exact comparison. The changing relation in the surviving older groups contributes to the result.

This renewal also holds with the same last physical pair. In the closure using \(Y_i\), \(c_6=0\) for older whole sixes, so the two transitions and (3) still hold. The initial counts are \(c_4=n_i-1,c_5=3\), giving \(n_i=c_4+2c_5-5-r\). For the two-reserved closure let \(c_6\) count the older whole six in \(V_i\), initially one. The current per-slot successful count becomes \(u=4c_4+5c_5+6c_6\). A fresh use with an older six produces two fives in place of the old and formerly marked sixes, as well as the new marked six. It increases \(u\) by four, just as a five-partner does. The two-draw factor in (3) becomes

\[
       4c_4(u+1)+(5c_5+6c_6)(u+4)=u^2+4u-12c_4 .
\]

Thus the two probabilities determine \(u,c_4\). The remainder \(u-4c_4=5c_5+6c_6\) determines \(c_6\) modulo five. It must be zero or one throughout these successive uses, so \(c_5,c_6\) are recovered exactly. Each possible next successful partner increases \(c_4+2c_5+3c_6\) by one. Initially this sum is \(n_i+5\). Therefore \(n_i=c_4+2c_5+3c_6-5-r\) on every actual run of \(r\) successes. This proves continuing distinguishability in both same-payment controls.

One draw really can lose this distinction. In the \(k=4\) panel start at \(n_i=2\) and observe eight consecutive successes with older partners in fives. In the \(n_i=8\) history observe eight successes with older partners in fours. Both have positive probability, respectively \(60^8\prod_{j=0}^7w_{164+4j}\) and \(24^8\,8!\prod_{j=0}^7w_{164+4j}\), including all global competition. The two new counts \((c_4,c_5)\) are \((10,2)\) and \((0,10)\). Both give \(u=50\), with exactly the same immediate event probability \(10/637\). The last factor \(u^2+u+15c_5\) in the two-draw test is \(2580\) versus \(2700\). The ordered samples here exhibit a collision in the one-draw chance and a separation by the second draw. Formula (3) includes all successful types on both future draws.

Every finite length has positive probability from each fixed preparation, since \(c_5\ge2\) and a five can always supply the next success. In fact \(\Pr(E^r)\) is strictly increasing in the initial \(n_i\) for every fixed \(r\ge1\) across the \(k\) marks. Match the smaller family's fours and fives to a subset of the larger family's, match the marked six, and extend the injection by matching each new issue by slot. This injects every successful ordered tape into one with the same global pair prices. A tape using one of the extra fours on its first payment is absent from the image and can continue successfully to every finite length. No prior probabilities of the initial roles enter this comparison.

An indefinitely consecutive run of this event has probability zero. At step \(j\) after the prepared cut the probability of any service of the newest six with an older partner, conditional on all past successes, is \(6(N+4j-6)w_{N+4j}\). The product of these service probabilities for \(j=0,\ldots,r-1\) tends to zero and bounds \(\Pr(E^r)\). Once a draw fails \(E\), (3) and (4) no longer describe the unrestricted history. An unrelated global birth also changes which issue is newest. Ignoring such waits while following the former issue defines another observation.

**Why complete spending fails here.** After the first success the original marker has five unspent names. Later it may supply an older name, but a cross into it once only three remain releases the residual opposite pair. Such a payment is excluded by \(E\). Thus at least **three** names of the original marker survive on every consecutive-success path. Three is attained by spending an original name on each of the first three successes, initially as the marked payer, then twice as the older payer. More generally on *any* legal history that consumes an intact mixed six's names only one at a time, its unspent remainder must stay mixed. Every backwards update consuming a single remainder name asks for both values at fixed other remainder names, which forces both letters to occur among those other names. A payment avoiding the remainder preserves its mixing requirement. At two names they must be opposite, and can be spent only together. Hence even if losses are allowed, a line always paying exactly one member of the immediately preceding issue with an older partner can never spend all the original six. Intervening payments using two older names change this obstruction.

Under unrestricted eligible-first growth every given available name is eventually spent almost surely. Its chance of being chosen first at global birth \(j\), given it has survived so far, is \(1/(N+4j)\). The product of the complementary probabilities tends to zero. Applying this to the six original names shows that almost surely some actual later payment spends two of them together. A countable union extends this assertion to all actual issues. Thus the exclusion of complete turnover above identifies an operation free growth eventually performs, even if an observer would prefer to follow only the current received six. [Earlier one-name waiting argument](../../EIGHT-MAKERS-20261211-001/names/proof.md) · [Earlier path of double children under its paired beginnings](../../UNTOUCHED-GROUPS-20261212-001/names/path.md)

## What the one-bit result covers

An intact six \(X\) has missing slice \(M(X)F(p(X),e)\) at its full exterior \(e\). For a finite list \(\sigma\) of payments whose inputs are all in \(X\) or its internally produced descendants, let \(K_q(\sigma)\) be the internal missing table obtained by starting with all mixed six-words of parity \(q\). Apply the same two-completion updates for the list. The whole missing relation then has precisely the form

\[
       \bigvee_{q\in\{0,1\}} F(q,e)\,K_q(\sigma)(\text{internal names}). \tag{5}
\]

The internal total is \(q+|\sigma|\) for each surviving term. A further internal pair is possible exactly when some term supported by an original exterior has a two-flip witness in its \(K_q\). All our marks initially admit both \(q\)'s, since every marked name can meet an outside name. Thus their internal permission trees are identical at **every** common internal prefix. More generally the established inclusion of finite even-legal lists in the odd-legal lists means one bit, whether odd is supported, suffices for all such permissions. This conclusion applies to the language of possible internal lists. [Internal-slice result](../../LOSS-DEPENDENCE-20261212-001/criterion/proof.md) · [Proof of even-to-odd inclusion](../../DIFFERENCE-AFTER-20261212-001/limits/proof.md)

There is also an exact control for the **prices** of consecutive wholly internal global payments. Fix the initial global count \(N\), the size \(s\) of the part containing \(X\), and its supported parities. By (5) the following two conditions are necessary and sufficient for an internal name \(y\) to meet an original exterior name \(z\).

1. There are words of \(K_0(\sigma)\) and \(K_1(\sigma)\) differing just at \(y\).
2. Originally \(z\) could meet a name of \(X\), equivalently there are two supported exterior settings differing just at \(z\) and requiring opposite \(q\)'s.

Any words in the first condition may be combined, with their corresponding \(q\)'s, with the two exterior settings in the second. This proves sufficiency and necessity. Since every original part is complete, the second condition holds for exactly its \(s-6\) exterior names. The current paying part of any internal \(y\) therefore contains its internally determined partners and itself, augmented by either all \(s-6\) or none. The price of a specified next internal pair is determined under the full eligible-first drawing, with global denominator \(N+4|\sigma|\). Multiplication prices all consecutive internal-only tapes. When \(s>6\) both parities were supported, and when \(s=6\) the independent mixed six has a single fixed parity. Thus the same one bit together with \(N,s\) suffices here. The initial 15 doubles already have a total price \(30/[N(s-1)]\) depending on both counts.

In particular the \(k\) histories constructed above have the same prices for **all** consecutive wholly internal named tapes and the same probabilities for observations on their internal menus along such tapes. The \(k\) different one-step chances in (2) and the subsequent carried differences in (3) use an actual older partner. Counting missing exterior assignments, scoring changes to older outside relations, admitting intervening outside payments, or passing to the next fresh issue together with its surroundings are different questions. No multiple-bit internal truth value is needed for the marked six.
