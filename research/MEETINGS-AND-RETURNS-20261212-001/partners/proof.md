# Changing partners changes meetings between later fresh names

**Standard statement.** Two legal histories spend the same four names in different pairings and then have exactly the same 276 legal next pairs. Their missing tables have different sizes. After two identical further births, any name of the first fresh six can meet any name of the second in precisely one history. The effect repeats after two more common births on a different surviving group. It also repeats indefinitely under the stricter control in which all inputs from then on come from the last six and its descendants. Immediately before the birth that first separates the surviving inputs in each repetition, all available internal names can still meet one another in both histories. The invariant transmitted by the stricter control is whether an odd word on the last six can occur in a missing word of the whole list.

**Nearest known result.** The [two-completions identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything) decides each offer on one history. The [complete-menu theorem](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) rules out reunion after a product separation. Here all the common writes compare the same physical inputs and the same fresh lists by birth index, following a single change of partners. [Registered comparison](../instrument.md)

## The two histories at the same list

Write $m(S)$ when both bit values occur in the list $S$, and $p(S)$ for its parity. In equations all sums are modulo two. Tables below describe **missing** words on all available names. A proposed pair is offered when two such words agree everywhere except at its two names and differ at both. For a birth with inputs $x,y$, fresh six $U$ and surviving word $s$, the new missing condition is

$$
  m(U)\quad\text{and}\quad
  H(s,x,y)\ \text{for both assignments with }x+y=1+p(U).
$$

The total missing parity toggles at every birth. The seed has mixed even missing words. All allowed proper projections are free when the nonempty missing table has a fixed parity, and the physical all-zero solution supplies K3.

We use a simple witness repeatedly. Suppose the only conditions on a list are its total parity and that each of several disjoint groups of size at least three must be mixed. Additional individual names can be free. For two designated names in different groups make each affected mixed group's remainder mixed, then give the two designated bits the required sum. Both assignments of that sum work. For two names in one mixed group choose them opposite and use a third name to fit the total. The analogous choice for two free names only fixes their sum. Thus every pair is an offer. In every use of this observation the unchanged groups can be filled mixed.

At the first birth spend any two seed names. The six left from the seed and the fresh six are both mixed, with odd total parity. A cross between them leaves two groups $X,Y$ of five each, and a fresh six $Z$. All three are mixed and their total parity is even. Choose two names from each five. In the **cross history** spend one from each group twice. In the **double history** spend the two from $X$ together and then the two from $Y$ together. Write $A,B$ for the same ordered fresh lists in both histories. From here $X,Y$ denote the three survivors of each original five.

Both histories have even total parity on $X,Y,Z,A,B$. In both, $Z,A,B$ must be mixed. The remaining conditions are

| History | Test on $X$ | Test on $Y$ |
| --- | --- | --- |
| Two crosses | $m(X)$ | $m(Y)$ |
| Two doubles | $m(X)$ or $p(A)=0$ | $m(Y)$ or $p(B)=0$ |

For a cross the remainder of either old mixed group must allow its removed bit both ways, so it must be mixed. For a double with fresh parity zero the two old inputs take both opposite assignments, each of which makes the old group mixed. Fresh parity one instead requires both $00$ and $11$, which work together precisely when the remainder is mixed. These rules also verify the intermediate prefixes. More generally a nonempty missing table at the end of a sequence of writes implies nonemptiness at every prefix by the update above. Each nonempty table displayed here has a witness.

Every pair among the 24 names is offered in the cross history by the witness for mixed groups. The same two witness words remain missing in the double history. Hence the entire physical menus coincide at this stage. Nevertheless the missing counts are

$$
  \tfrac12\,6^2\,62^3=4{,}289{,}904
   \quad\hbox{and}\quad
  \tfrac12\,62(30\cdot8+32\cdot6)^2=5{,}785{,}344
$$

respectively. A mixed six has 30 even and 32 odd words. The triple paired with it in the double history admits eight words in the former case and six in the latter. Each triple has equally many words of each parity under either test, giving the factor $1/2$. Even a relabeling of all the names cannot identify these readings.

## A distinction on two new sixes

Now make the same two births in both histories. Spend one surviving name of $X$ with one of $Z$, making $C$. Then spend the remaining two names of $X$ together, making $D$. Write $Z$ for its five survivors. Immediately before that last double, the two-name remainder of $X$ is required mixed in the cross history. In the double history it must be mixed only if $p(A)=1$. This follows by requiring both values of the removed $X$ bit at the first common birth. The $Z$ remainder always has to be mixed.

After both births, $Z,A,B,C,D$ are mixed, the total parity on $Y,Z,A,B,C,D$ is even, and the remaining conditions are

| History | Old surviving triple | Newest six |
| --- | --- | --- |
| Two crosses | $m(Y)$ | $p(D)=0$ |
| Two doubles | $m(Y)$ or $p(B)=0$ | $p(D)=0$ or $p(A)=0$ |

Indeed the two old input completions on the remainder of $X$ are both mixed exactly when $p(D)=0$. In the cross history $D$ is a separate even mixed factor. A flip on $C$ and $D$ cannot preserve it. In the double history give $A,B,Y,Z$ weight two each. Pick the proposed name in each of $C,D$ as zero with exactly two ones among its other five names. Those two proposed zeros may also both be ones with **every other bit unchanged**. Thus all 36 such pairs are offered there. The latter word in particular exhibits an odd $D$ at one fixed outside setting. In the earlier cross history an odd $D$ is absent at every outside setting.

For the two-birth second round, spend one name of $Y$ with one from $C$, making $E$, then spend the remaining pair of $Y$ to make $F$. Immediately before this round $Y,C$ and their possible inputs belong to a single complete menu in both histories. In the cross history one can hold $D$ at any even mixed word and use the witness for the other mixed groups. Those same words work after the doubles. With the shortened $C$ now of size five, the table after the second round requires every remaining group mixed and even total parity. In the cross history it additionally requires $p(D)=p(F)=0$. In the double history the additional conditions are

$$
                (p(D)=0\ \text{or}\ p(A)=0)
                 \quad\text{and}\quad
                (p(F)=0\ \text{or}\ p(B)=0).
$$

The derivation repeats the shortening of a triple and expenditure of its last two names. Giving $A,B,C,D,Z$ weight two each, the marked names in $E,F$ can again flip together with all other values fixed, from two ones to three in each of those sixes. The cross history refuses the flip on $F$. The same result is obtained if the first input paired with $Y$ is from $Z$ instead: $Z$ then has size four and $C$ stays six. This control does not use a previous fresh input. It shows that the spare condition on $Y,B$ already suffices for this second effect. The observed first differing offer $C$–$D$ was never taken in either common sequence.

## All further inputs can stay among the descendants of the last six

Return to the stage immediately after the common births of $C,D$. The next argument uses $D$ alone and repeats on its successor. Write $Q$ for the active six and $o$ for *all* other available names. In both histories the missing table has the form

$$
                          m(Q)\,G(o,p(Q)).
$$

At each particular outside setting admitting any missing words, the parity $q=p(Q)$ is unique by the fixed total parity on the full list. At the initial $Q=D$, only $q=0$ occurs in the cross history. In the double history a setting with $q=1$ exists as exhibited above.

Fix such a setting $o$ and its value $q$. Spend a double from $Q$, leaving $R$ of size four and making a mixed six $U$. Cross one $R$ with one $U$, making $T$. Cross the surviving $R,U$ again, making $W$. Spend the remaining pair of $R$, making $V$. These are four identical writes in the two histories. We retain the names $R,U$ for their shortened lists. At fixed $o$ the table at each step is exactly as follows.

| Completed write | Required mixed groups | Additional condition | Total parity on all listed internal names |
| --- | --- | --- | --- |
| Double in $Q$ | $U_6$ | $q=1$ or $m(R_4)$ | $q+1$ |
| First cross | $U_5,T_6$ | $q=1$ or $m(R_3)$ | $q$ |
| Second cross | $U_4,T_6,W_6$ | $q=1$ or $m(R_2)$ | $q+1$ |
| Double in $R_2$ | $U_4,T_6,W_6,V_6$ | $q=1$ or $p(V)=0$ | $q$ |

For the opening double the raw extra condition is $m(R_4)$ or $p(U)=0$. If $R_4$ is constant, $p(R_4)=0$, so the total parity condition makes this possible exactly when $q=1$. Each cross requires its $U$ remainder mixed. An existing mixed requirement on $R$ shortens in the same fashion, while a free $R$ stays free. The double on two required mixed letters forces $V$ even; a double on free letters admits either fresh parity consistent with the total. These computations keep $o$ unchanged throughout. Every fixed-$q$ table is nonempty at each prefix.

At the start, after the opening double, and after the first cross the internal offers in **both** histories are respectively all $\binom62=15$, $\binom{10}2=45$ and $\binom{14}2=91$ pairs. In the $q=0$ tables all required groups at those times have at least three members. In the $q=1$ tables the $R$ positions can be free. The same complete-menu witness applies to both. Even immediately before the second cross every $R$ and $U$ candidate can still meet. It is that common second cross which first separates the mixed pair $R_2$ in the $q=0$ history. At $q=1$ the internal menu remains complete. The final common double moves this distinction to $V$. In the $q=0$ history all of $V$ is a separate even mixed factor. In the $q=1$ setting any chosen name from $W$ and any from $V$ can flip together. For example, take $U_4,T$ mixed of weight two, and take the chosen two bits as zeros, with two ones among the other five of $W$ and three among the other five of $V$. Flipping both chosen bits leaves the same $o$, the same $U_4,T$, and all other bits of $W,V$ unchanged. This exhibits the new offer between two groups born inside this block.

For completeness, after the second cross the even-input history offers $\binom{16}{2}+\binom{2}{2}=121$ internal pairs and the history admitting an odd input offers all $\binom{18}{2}=153$. After the final double the corresponding counts are $\binom{16}{2}+\binom{6}{2}=135$ and $\binom{22}{2}=231$. In the even-input history each of the two separately constrained groups has fixed parity. Inside each group the mixed-group witness supplies every pair, including the pair of a required mixed two. A flip using one name of each group violates parity. In the odd-input setting a single total parity and the listed mixed groups give every pair throughout.

Take $V$ as the next $Q$ and include $U_4,T,W$ in its outside setting. The last row again has the required form $m(V)G'(o',p(V))$. If $q=0$ was the only attainable parity before, $V$ is even everywhere. If $q=1$ was attainable, its very same original outside setting admits an odd $V$ by taking $U_4,T,W$ mixed of even parity. It also admits an even $V$ upon changing the parity of one of these new outside groups. Thus the availability of the odd parity recurs without consuming any older outside name. For arbitrarily many iterations one may keep the original $q=1$ setting fixed and choose $U_4,T,W$ even in each completed block to witness the next odd parity. The companion word for a particular $W$–$V$ offer changes only the two displayed bits. The complete internal menus before each new division show that the two new outputs did not merely inherit two different older menus.

There is an exact limit to this comparison. Pin the same outside setting at the start of a block, requiring it to be admitted by both histories' missing tables. The total parity fixes the same $q$ in the two histories. Their four internal tables then agree at that setting. The extra actual offer in the double history comes from its access to an additional outside setting with odd incoming parity. It does not require two different settings for the two witness words of that offer. The proof prescribes the common births and leaves the outer groups untouched. It establishes repeated permission under that schedule, with no frequency assertion or rule selecting the next birth.
