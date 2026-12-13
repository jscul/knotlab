# Which of two fresh pairs can be paid?

**Standard statement.** From the eight-name seed, make two decisions. Each has two disjoint competing offers, and all four choices across decisions are possible in either order. Four fixed common births then give two disjoint fresh proposals. One is permitted precisely when both decisions chose $H$, the other precisely when at least one chose $J$. Paying the permitted proposal supplies an input to the same test with a new independent decision. For every $n\geq2$ the two permissions can therefore report the conjunction of $n$ actual decisions and its complement. On the single history choosing $H$ at every independent decision, each input is pivotal at every subsequent report that includes it.

**Nearest known result.** The [one-choice reversal](../../WHICH-CHOICE-20261212-001/opposed/proof.md) changes two single-pair permissions after one decision. The [archive](../../WHICH-CHOICE-20261212-001/carry/archive.md) combines decisions into a joint refusal, while [inclusion](../../WHICH-CHOICE-20261212-001/carry/limit.md) prevents complementary single permissions on its designated sixes. The construction below spends different names of the same two groups. Its truth table is ordinary conjunction. Its mathematical content is realizing both outcomes as physical permission and using either paid outcome again with identical preparations. [Frozen question](../instrument.md)

## Two independent decisions in one physical part

For a group $A$, write $M(A)$ when it contains both letters and $p(A)$ for its parity. Empty groups and singletons fail $M$. A missing word on the available names has no completion satisfying all physical knots. After a birth on two names a word is missing exactly when the fresh six are mixed and **both** old orientations of the spent pair of parity $1+p(\text{fresh six})$ were missing. The total missing parity changes by one. Nonempty missing set certifies legality. Several disjoint proposals can be paid, in any order, exactly when all simultaneous flips of subsets of their pairs preserve missingness from one word. [Birth identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything) · [Joint criterion](../../READ-THE-NEXT-SIX-20261212-001/criterion/proof.md#predicting-joint-permission-before-any-birth)

Spend a pair of the original eight, leaving two mixed sixes with odd total. Three crosses on distinct names of these two groups leave two mixed triples and add three mixed sixes. Repeat on two of the new sixes. There are now four mixed triples and four mixed sixes, with prescribed total and no other restriction. At each cross the two surviving groups and the fresh six must be mixed, which suffices by the birth identity. In particular all these groups belong to one physical part in which names from different groups may meet.

Choose two triples $G_1,G_2$, two sixes $H,J$ and a spare six $S$. The two decisions have offers

$$
 X_i=(G_{i,1},H_i),\qquad Y_i=(G_{i,2},J_i),\qquad i=1,2.
$$

Here and below a subscript on a six names a slot of that physical group. $X_i,Y_i$ spend different names but cannot both act. Their independent flips would set both of the first two $G_i$ letters equal to the third in one orientation. Every selection of at most one from each decision works. Start both marked triples at $110$, keep unmarked remainders of $H,J$ mixed and fit total parity on a spare. Every combination of the selected flips stays missing from that one word. Thus the decisions are independently selectable even though they use a common physical part. Decisions confined to genuinely separate factors, with all continuations internal to them, could never meet this way. A physical birth cannot use names from two such factors, and the factors cannot rejoin. [Separation](../../EIGHT-MAKERS-20261211-001/proof/identities.md#separated-choices)

## Four common births and every request that survives

Make the following births, keeping every input and every fresh slot fixed across all histories.

$$
 F=(H_3,J_3),\qquad T=(S_1,J_4),\qquad
 W=(H_5,H_6),\qquad V=(J_5,J_6).
$$

The two final proposals are $U=(W_1,F_1)$ and $D=(V_1,T_1)$. All four input sixes of these proposals are wholly fresh at the comparison. No private survivor or output of a decision is involved.

Let $h$ be the number of $H$-payments and $j$ the number of $J$-payments before the four births. The capacity test is

$$
 U\text{ permitted}\ \Longleftrightarrow\ h\leq1,\qquad
 D\text{ permitted}\ \Longleftrightarrow\ j=0. \tag{1}
$$

Whenever both are permitted, they can be paid together in either order. The counts include omitted decisions. In particular the following lists exhaust the first comparison.

| Earlier payments, in either order | $U$ | $D$ | Number of histories of the two supplied decisions |
| --- | --- | --- | ---: |
| neither | yes | yes | 1 |
| one $H$ | yes | yes | 2 |
| one $J$ | yes | no | 2 |
| $H,H$ | no | yes | 1 |
| $H,J$ | yes | no | 2 |
| $J,J$ | yes | no | 1 |

To prove (1), after the $G$ payments the surviving $H,J$ must be mixed. At each $G$ payment the shortened triple leaves an opposite pair and the new six must be mixed. These are all the conditions besides total parity and the other original mixed groups. The cross producing $F$ shortens $H,J$ once, and the cross producing $T$ shortens $J$ once more and $S$ once. Even at $j=2$ the latter cross acts on three remaining $J$ names and leaves a mixed pair.

When two names of a mixed group are used to create a six $Q$, the exact condition on the remaining group $R$ and the six is

$$M(Q),\qquad M(R)\ \text{or}\ p(Q)=0.$$

Opposite old inputs keep the old group mixed for either orientation. Equal inputs require a mixed remainder. Thus the entire new table retains the original total parity from before the four common births, requires $M(F),M(T),M(W),M(V)$, keeps the shortened $S$ mixed and has the two additional conditions

$$
 M(R_H)\ \text{or}\ p(W)=0,\qquad
 M(R_J)\ \text{or}\ p(V)=0,\qquad
 |R_H|=3-h,\quad |R_J|=2-j. \tag{2}
$$

All other conditions are on other names. If the remainder has size zero or one, its six is a separate mixed-even factor. No name there may meet any name outside it. This also treats the double on the last two $J$ names when $j=2$. If a remainder has at least two names, set it mixed. The associated six can then change parity at a designated slot with its last five mixed. Set the corresponding $F$ or $T$ tail mixed as well. Both slot flips together preserve total parity. When both tests pass this construction supports their four independent orientations at the same setting. An unused mixed group can fit the total. These words also witness every common preparatory birth. More generally, among the four resulting sixes every internal pair is legal, and a pair from different sixes is legal exactly when neither belongs to a separated six in (2). This gives all 36 slot choices at each positive cross and zero at each negative one.

With both decisions paid, varying either one changes the winner when the other chose $H$ and preserves it when the other chose $J$. Withholding one while the other chose $H$ restores both offers together. Withholding one while the other chose $J$ leaves only $U$. Withholding both restores both.

There are exactly five inclusion-minimal forbidden sets among the six requests on this first comparison:

$$
 \{X_1,Y_1\},\quad \{X_2,Y_2\},\quad
 \{X_1,X_2,U\},\quad \{Y_1,D\},\quad \{Y_2,D\}. \tag{3}
$$

Every one has been excluded above. They exclude all but **24 of the 64 subsets**. In the six table rows there are respectively $4,8,4,2,4,2$ permissible subsets after allowing each permissible final request to be omitted. Each remaining set works in every order once its inputs have been born. The four common births and the four original requests have disjoint input names and use none of one another's outputs.

One word even suffices for every positive subset after all six requests have been deferred. At that cut $R_H=(H_1,H_2,H_4)$ and $R_J=(J_1,J_2)$. Give both $G$ triples the word $110$, set $H_1=H_2=1,H_4=0$, and take $(J_1,J_2)=(1,0)$. Give $W,V$ even parity and give all four reporting sixes mixed five-name tails. Fit the total on a spare. Under any requested flips, the $G$ triples remain mixed if their two rivals are never flipped together. If $U$ is flipped, at most one $H$ mark can flip in an allowed subset, so the $H$ triple stays mixed. If $D$ is flipped, neither $J$ mark can flip, so its pair stays opposite. This proves the entire required family of orientations at this word. For a forbidden set it suffices that **one** subflip fails. Flipping both $J$ marks can make them opposite again after either mark alone made them equal.

## Actual use supplies the next input

On a full history pay the sole permitted report. Regard $D$ as the true outcome and $U$ as the false outcome. Predetermine the next two groups by

$$H'=T,\qquad J'=F.$$

Payment of $D$ spends slot 1 of $H'$, and payment of $U$ spends slot 1 of $J'$. In both cases their remaining words have exactly the mixing requirement and enter the rest of the table only through total parity. To check this last point, payment of $D$ shortens both $V,T$ to mixed fives. The two old orientations of $V_1$ have opposite $V$ parity, so (2) now requires $M(R_J)$, which is available because $D$ passed. The new decision output is mixed and every other condition remains on other names. The identical calculation at $W,F$ applies to $U$. When both are paid under withholding, the two requirements can be imposed simultaneously. When neither is paid, (2) has no condition on $F,T$ other than their mixing and total parity.

Take a new waiting mixed triple $G$. Give it the independent alternatives $(G_1,H'_2)$ and $(G_2,J'_2)$. Whichever earlier result was paid, its two groups have at least five names each, so each of these new alternatives is possible and their joint payment is impossible. Apply the same four common births to $H',J'$ and a spare. Slot 1 is reserved for the earlier result, slot 2 for the independent decision. Slots 3 through 6 needed in the common preparation exist in every history. The proof of (2) is unchanged with any predicate on older names: it stays on those names, and an unused mixed group supplies either total parity. Hence the true report is permitted exactly when the earlier result and this independent decision both supplied an $H'$ payment. Its false rival is permitted exactly in the other three cases. All fresh names are matched by producing common birth and slot. The construction never follows a chosen birth's private output.

This proves the induction for every string of independent inputs. After $n$ of them exactly one offer passes. $D$ passes for the all-$H$ string alone, and $U$ passes for every other string. Paying the winner repeats the same calculation. Consequently at the all-$H$ history changing any one of the first $n$ independent decisions changes this $n$th report, with every other independent decision and every common input fixed and with the permitted intervening reports actually paid. If exactly one input chose $J$, only that input is pivotal for the final truth value. With at least two $J$ choices no individual input is pivotal there.

There is also an exact intervention rule when payments are left open. For each gate use

$$
h=\mathbf1_{\text{incoming true report paid}}+\mathbf1_{\text{new }H\text{ paid}},
\qquad
j=\mathbf1_{\text{incoming false report paid}}+\mathbf1_{\text{new }J\text{ paid}} .
$$

Then apply (1), even if both prior reports were paid or neither was paid. Each count is at most two; the two counts can total three. Equations (2) and the preceding two-orientation argument prove this case as well. For example a withheld incoming report and a new $H$ permit both results together. A withheld report and a new $J$ permit only $U$. Paying both incoming reports and a new $H$ permits neither. Subsequent common preparations still work. Fixing the same actual intervening report in two histories where it is legal gives the same next test for the same new independent input, irrespective of the earlier choices. On the all-$H$ run an omission can therefore change the final answer by allowing a different intervening payment. After an intervening payment has been fixed, that payment supplies the value used by the next test.

An unlimited supply comes from the same seed. Use three batches of three crosses, each time on two wholly fresh sixes, after the first seed double. This leaves five fresh sixes and six mixed triples. Use $H,J,S$ and two triples for the first gate and keep two sixes untouched. Before each remaining gate, cross the two reserves three times on distinct slots. This supplies a spare $S$, two new untouched reserves, and two new mixed triples, of which only one is needed for the independent decision. These are all common births. The same schedule works for every decision string, and each finite prefix is legal. Counting from the seed, the opening costs ten births. Through the paid report on $n\geq2$ independent decisions the schedule uses $10+n+5(n-1)+3(n-2)=9n-1$ births. This is a construction cost. It leaves unused names.

## Two controls on the hypotheses

**Separate pairs of sixes.** In the registered first preparation the two triples shorten separate pairs of sixes. In each pair the standard four common births cross the pair twice and double each remainder. The shortened side then gives a separate mixed-even six, the untouched side gives a six which can still meet the common groups. The two cross outputs always remain available to the common part. This is (2) with *both* source groups crossed twice, on a pair with precisely one earlier hit. For either pair the long remainder after the double has two places which can be made opposite. Do so in both pairs to support all available crosses on the same setting. Among the eight fresh groups, a trial inside one group always passes. A cross passes exactly when both groups still belong to the common part. Its truth set is consequently constant, one literal, or a conjunction of two literals, one from each decision; a contradictory conjunction never passes. A test depending on both decisions can single out one of the four histories, but its three-history complement never occurs. This excludes the opposed two-input report in that specified preparation.

**An unequal fork.** In the shared preparation one can first double two names of a spare mixed six and use the fresh result for $H$, with an ordinary six for $J$. Keep its old four $R$ out of the schedule. The sole extra condition is $M(R)$ or $p(H)=0$. If the first decision pays on $H$, its two old orientations require opposite $H$ parities, so $R$ must be mixed. After the rival $J$ payment there are also missing words with $R$ constant, $H$ even, the two surviving $G$ names opposite and the five surviving $J$ names mixed. Another spare fits the total. On $M(R)$, exchanging $H,J$ and the first two names of $G$ bijects the two resulting missing sets with $R$ mixed. Therefore the two actual outcomes have strictly different total counts of missing words, even if arbitrary renaming is allowed. Keeping $R$ mixed gives all the positive witnesses in the construction. The extra condition can only remove words, so every earlier negative still holds. Thus the named response and induction also hold from this unequal start.

The result supplies physical permissions on one prescribed set of names and births. No exterior assignment goes into a decision. The two proposals, their matched inputs, the order of common births, and the instruction to pay the permitted member are supplied. Other legal births remain available. The proof gives an order for every input string, including the single all-pivotal infinite history, without assigning a probability to these orders.
