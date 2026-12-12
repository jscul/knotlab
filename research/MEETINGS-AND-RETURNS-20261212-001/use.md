# What changes when the groups actually meet?

**Statement.** In the eight-place odd-or-constant growth there is a repeated comparison on two groups of six fresh distinctions. Ask whether a member of the first can meet a member of the second. From the two matched starts below, five legal births can reverse the answer on two wholly new groups. Whenever a meeting across groups is possible, actually choosing two such meetings makes the next answer **no**. Pairing within each group instead makes the next answer **yes**. If the answer is no, the latter is the only pairing of the four selected inputs. This can be repeated indefinitely under one prescription.

The [identical-birth test](partners/proof.md) can carry a difference without using its distinguishing offer. Here we use it. Each comparison consumes the same old names and has the same three subsequent births. The five operations, the roles of the two groups and the test for choosing a pairing are supplied. The underlying law still admits other births. It does not demand a five-birth schedule.

## The two groups and what is fixed

Let F and G be the fresh sixes of two successive births, the second avoiding F. Let M mean that a list contains both letters, and p its parity. Fix all remaining available letters z. By the [two-completion rule](../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything), the missing set at that setting has the form

$$
 M(F)\ M(G)\ B_z(p(F),p(G)).
$$

Indeed the first six can occur only mixed and is otherwise tested through its parity. The next birth avoids those names and so retains this form. As the entire missing set has fixed parity, each nonempty table B at a fixed setting is a singleton or consists of both parity pairs of one total parity.

A cross between F and G is legal exactly when **some one setting** has both pairs of a given total parity. A flip of a name in each group must preserve the remaining letters. Conversely, at a setting with both pairs, leave the other five letters in each group mixed and realize both choices by the two flips. Every possible cross in the two groups then qualifies. This tests the whole reading, without having the growth supply a particular setting.

We also require that odd F occur in the missing list at some setting. The first matched histories in [the partner proof](partners/proof.md) supply this condition. Use for F the output of the common single use of X with Z and for G the output on the last two names of X. After the earlier two crosses, G is mixed even and F can take either parity by adjusting the mixed remainder of Z. After the earlier two doubles a cross is possible, which already implies the odd-F condition. We prove that the condition renews itself below.

## Five births

Choose two names of F and two of G. In the first two births make U and V, each with six fresh names. Either use two crosses, one name from each group at each birth, or make U from the two F names and V from the two G names. The remaining four of F and four of G have the same identities whichever pairing was used.

In the third and fourth births each use one remaining F and one U, making A and then F′. In the fifth use the remaining two F names to make G′. The new groups to compare are F′ and G′. Every other available name, including the remaining four of U, the remaining four of G and all six of V and A, is left aside from now on. No name of an earlier round is needed as an input to the next round. Write F₄ and G₄ for the four-name remainders just after the first two births and U₄ for the last four of U.

**After two crosses.** In each of the two original groups the first two uses are single ones. Both F₄ and G₄ must be mixed. To see this directly, if either were constant, among the required backwards completions one could choose both its removed letters to have that constant value. This would make a whole input six constant. For mixed remainders all orientations of the two consumed pairs work precisely when the old table contains both parity pairs of the required total. There is such a setting by hypothesis. At that setting the only other conditions are mixing on U and V and total parity.

Two more crosses, now between F₄ and U, require the remaining pair of F to be mixed. The [cross update](../EIGHT-MAKERS-20261211-001/proof/identities.md#groups-that-can-still-meet-one-another) also leaves U₄, A and F′ mixed. Spending the remaining F pair requires G′ to be mixed **even**, since both old completions must be mixed pairs. This holds in every surviving setting. No cross between F′ and G′ can be legal. The resulting missing set is nonempty, and F′ can have odd parity, since V is mixed with either parity available to balance the total.

**After the two within-group births.** Fix a setting allowing odd F and one compatible parity of G. It suffices to follow this subset of the old missing words. The two-completion update preserves inclusion. Keep G₄ and V mixed with the needed combined parity. They never enter the remaining births.

On the F side the double makes U mixed and imposes only $p(F₄)=p(U)$. Indeed when F₄ is constant its parity is even. The two old inputs are then opposite, so **both** make F mixed. Thus F₄ has no independent mixing requirement. In the next two births the two U inputs can vary either way exactly when the four retained U letters are mixed. Both orientations of each consumed pair impose the same parity equation and no mixing condition on the last two F names. These two names can be equal or opposite, subject to total parity. Their use therefore leaves exactly

$$
 M(U₄)\ M(A)\ M(F′)\ M(G′),\qquad
 p(U₄)+p(A)+p(F′)+p(G′)=1\pmod 2
$$

on this side of the chosen subset. The total starts odd and changes four times. With U₄ and A fixed, both required parity pairs on F′ and G′ are present. The next cross is possible, and odd F′ is again available. These witnesses remain valid for the full missing list.

All intermediate choices are legal. Each displayed nonempty final missing set implies a nonempty missing set at each earlier prefix, by pulling a missing word back through both completions. Fixed parity gives freedom on every proper projection, and the all-zero assignment supplies a physical solution. The individual eight-place relation is unchanged. [Primitive and binding test](../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

## The control and the limit

| Cross available now | Pair the four names | Cross available on F′ and G′ |
| --- | --- | --- |
| Yes | Twice across | No |
| Yes | Once within each group | Yes |
| No | Once within each group | Yes |
| No | Twice across | Illegal |

The two yes-input rows hold the whole earlier history fixed. They use the same four names, introduce the same numbers of new names, then use precisely the same named pairs. The two possible pairings across are equivalent by exchange of the two participating G letters. In the yes-input case a change in pairing suffices to change the later answer. If both histories always take the within-group alternative, the difference in this answer disappears after one round. No claim is made that the entire readings then agree.

Taking the cross alternative whenever possible forces alternation **within this prescription**. At every no step the earlier split prohibits using a name from each group, yet the subsequent pair of groups can meet. They both descend on the F side in that case. The earlier separated parts have not rejoined. At a yes step both old groups contribute to the crossed births and the new separation forms at the second F₄–U cross. Thus an enduring separation alone cannot account for the sequence of results. No return of a previously spent name is needed.

Allowing either legal pairing at each round gives exactly the sequences of yes and no having no consecutive no answers, from the specified initial answer. Necessity is the table. Sufficiency follows by choosing the indicated legal pairing at each step and applying the invariant. From yes this includes an unbroken sequence of yes answers and periodic returns with any prescribed gap of at least two rounds between no answers. The literature calls the two-sided version of this sequence constraint the [golden mean shift](https://www-igm.univ-mlv.fr/~perrin/Enseignement/Master2017-18/Cours1/lecture1.pdf#page=7). Here the constraint comes from a choice of partners and projection of allowed states. The sequence does not by itself choose its rhythm.

**Where the starting condition matters.** In a different legal preparation both new sixes allow only even words in the missing list. Then the first two answers under this prescription are both no. The first new F′ admits an odd word, so the third answer is yes. The [review](review/partners.md) proves that an initial double refusal is the only exception for arbitrary such successive fresh groups. The [physical check](one_more.py) realizes it without fixing any outside letters.

## Exact finite check

[Backwards calculation](use/check.py) · [Output](use/results.json). For either matching, reverse the five writes and require both old completions at each write, up to 32 backwards choices. Check against the closed parity and mixing formulas. The final local letters are in six exchangeable groups of lengths 4, 4, 6, 6, 6 and 6. The 60,025 possible weight vectors represent all 2³² words. For each vector the check recovers which parity pairs must belong to the initial table and tests the six possible nonempty tables, including those where the odd-F premise does not hold. In the latter cases a within-group pairing need not restore a cross. The premise matters.

Run from the repository root with a 128 MiB limit. Restricting the first two weights to two took 0.03 seconds. The full check took 0.14 seconds and peaked at 12,608 KiB.

```bash
prlimit --as=134217728 -- python3 -B research/MEETINGS-AND-RETURNS-20261212-001/use/check.py --pilot
prlimit --as=134217728 -- python3 -B research/MEETINGS-AND-RETURNS-20261212-001/use/check.py | cmp - research/MEETINGS-AND-RETURNS-20261212-001/use/results.json
```
