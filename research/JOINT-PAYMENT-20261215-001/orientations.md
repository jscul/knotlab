# What the first payment can remove from two surviving names

At each cut of the [registered comparison](test.md), suppose swapping the two payers of the first meeting preserves the entire missing relation. If two other living names had both equal fillings missing at one setting before the payment, they still have both equal fillings missing at one setting afterwards. Thus a *new* loss requires a first exchange that changes the relation. To use this implication, the reader supplies the test on the pre-payment relation. An even-only second issue can also result from an unchanged absence. The probability of reaching a loss requires separate accounting.

## Test entirely before the first payment

Write \(H\) for the old missing relation, \(p\) for the first pair, and \(q\) for the disjoint pair that remains available. With \(v\) the two letters on \(p\) and \(z\) all names outside the two pairs, put

\[
K(v,z)=H(p=v,q=00,z)\,H(p=v,q=11,z).
\]

The before-test is \(K\ne\varnothing\). Write \(\bar v\) for the result of reversing both letters. The after-test is exactly

\[
             \exists\,v,z:\quad K(v,z)K(\bar v,z)=1.                 \tag{1}
\]

Indeed the six issued by \(p\) must be mixed. Fixing its parity requires precisely the two old payer assignments \(v,\bar v\) of the opposite parity to be missing. The *same six* and the same surviving exterior must work for both equal fillings of \(q\). Conversely, for a witness in (1), choose any mixed six of the required parity. This proves (1) for the full physical missing relation. In particular a false before-test cannot become true under this payment. Replacing \(00,11\) in \(K\) by \(01,10\) gives the corresponding test for even support of the second issue. When an actual second payment loses the equal fillings, at least the opposite fillings still work, since that payment was legal. A newly issued name has no before-test. [Two-completion identity](../EIGHT-MAKERS-20261211-001/proof/identities.md)

If the transposition of \(p\) is a symmetry, any witness of \(K(01,z)\) supplies \(K(10,z)\) at that very setting. Consequently the only possible obstruction would have every old witness using equal letters on \(p\), with at most one of \(00,11\) working there for each \(z\). The physical structure excludes that obstruction.

## Why a preserving exchange suffices

Use the [normalized representation and its equivariant recovery](../COMMON-SETTING-20261215-001/inverse.md). The following facts matter. The missing relation is a product of parts of fixed parity. Except for an independent opposite pair, each part is represented by a tree with the living names as its leaves. Every site has at least three incident directions. A direct leaf gives its actual letter to the site. Each other branch can supply either value at its incident place, with an entire filling of that branch. Different branches can be filled independently once their incident values form an admitted row. The bit at a branch changes when just one of its leaf letters changes between two admitted words. This last fact also follows by summing the fixed parity equations on the branch, including the prescribed link signs.

Both names of the legal \(p\) belong to one part. If \(q\) crosses parts then its equal fillings cannot both be missing on one exterior, since reversing one letter in each part changes their parities. If \(q\) is in a different part from \(p\), that part is unchanged and the paid part still has a missing word. The before-witness for \(q\) extends immediately. This also handles an independent two-name part containing \(p\).

It remains to work in one part containing all four different names. A transposition of two leaf names that preserves \(H\) preserves the recovered tree while fixing every other leaf. One can take a third, fixed leaf as reference in the recovery. The exchanged leaves must be attached to **one site**. Otherwise the site next to the first leaf has a further branch toward neither exchanged leaf. A fixed leaf in that branch has a longer route to the second exchanged leaf than to the first, contradicting an automorphism of this auxiliary tree.

Call the common site \(w\). Only a parity site P or a restrictive site C can carry a direct leaf. A direct leaf has one living name in its direction, whereas every direction at a Q or T site contains an even number. At P reversing the two \(p\) letters preserves the local row and all other site rows, so any before-witness gives (1).

At C the admitted rows have even parity, except for zero and a mask with at least four ones. Its ones include **both** direct leaf positions on \(p\). Hence every even row with opposite letters on \(p\) is admitted. Consider the two words of an old \(K\) witness.

- If there is a branch at \(w\) containing none of \(p,q\), it has the same value and filling in both words. If \(p\) was equal, change it to \(01\) and switch the bit of that unused branch to keep even parity at \(w\). Replace the branch by one compatible filling for its new bit, **the same filling in both words**. All branches containing a \(q\) name keep their old assignments in their respective words. Both local rows now have opposite \(p\) letters and hence are admitted, as are their exchanges to \(10\). This gives all four old words in (1) at one new \(z\). An originally opposite \(p\) already suffices by symmetry.
- Without such a branch, C has exactly four places. Its minimum is four, two places are occupied by \(p\), and the two names of \(q\) account for every other direction. In particular \(q\) has one name in each of the other two branches. The excluded mask must be \(1111\), so a local row has exactly two ones. Reversing \(q\) at the fixed old exterior toggles both other place bits. If both \(p\) letters were zero, the other bits would have to be \(11\) before **and** after this toggle. If both were one, both other bits would have to remain \(00\). Therefore the \(K\) witness already has opposite \(p\), again giving (1).

This proof uses one common replacement for the unused branch, and permits the original and the final witnesses to have different exteriors. It applies wherever the stated recovered part representation holds. Within the six registered cuts it rules out a preserving first exchange in the new-loss cell independently of the census. It does not say how often a changing exchange produces a loss or which payment free growth chooses.

## A genuine loss and a rival in the same part

A short example starts at the specified single seed. Pay \((1,2),(3,9),(4,10)\). At this third cut there are four mixed groups

\[
 A=(5,6,7,8),\quad B=(11,12,13,14),\quad C=(15,\ldots,20),\quad D=(21,\ldots,26)
\]

with odd joint parity. The first payment produces two mixed sixes at odd total. Each of the two crosses shortens both old groups, requires each shortened group to remain mixed, and adds a fresh mixed six at flipped total. This proves the displayed cut directly. Every pair is legal there, since the unspent letters can keep the affected groups mixed and another group can supply either parity. [Group update](../EIGHT-MAKERS-20261211-001/proof/identities.md)

Take \(p=(5,11)\) and \(q=(7,8)\). The exchange of \(p\) changes \(H\). A word with ones exactly at 5, 12, 13, 15, 16, 21, 22 is missing, and swapping 5 with 11 makes A constant. Before payment put 5,6 opposite, and take each of B,C,D mixed even. This one exterior allows both equal \(q\) fillings in \(H\).

After \(p\) the groups have sizes \(3,3,6,6,6\), must all be mixed, and have even total. In the first triple \((6,7,8)\) no fixed letter at 6 makes **both** equal \(q\) fillings mixed. Both opposite fillings work, for example with 6 equal to one and each other group mixed with two ones. Thus \(q\) still actually pays and issues an even-only six. The full five-payment named history has positive probability since each prescribed pair is legal under the free draw with all competitors.

Alternatively pay \(p'=(15,16)\) at the very same cut. It is in the same part and avoids both \(p\) and \(q\). Take 5,6 opposite, B and D mixed even, and exactly one 1 among 17–20. Both opposite fillings of \(p'\) and both equal fillings of \(q\) now give all four missing words at the same remaining setting. Equation (1) proves that the identical \(q\) retains odd support on this rival. This is one positive case at cut three and one same-part alternative, without claiming they exhaust the sampled choices.

A focused literal check assigned every spent bit at the actual primitive copies for 12 specified words. It checked the exchanging example and its swapped word, the two old equal fillings, two surviving opposite fillings after \(p\), all four old words for the rival, and the two resulting equal fillings after \(p'\). In the old equal-filling check the fixed ones were 6,12,13,15,16,21,22. After \(p\) add 27,28 to those fixed ones and one of 7,8. In the four trials for the rival use fixed ones 6,12,13,17,21,22, one of 15,16, and either both or neither of 7,8. After the rival replace the selected 15 or 16 by 27,28. This direct check took 0.01 seconds under a 128 MiB cap. The universal refusal after \(p\) follows because neither fixed value at 6 works with both equal fillings.

## Inherited absences

The two earlier negative controls have \(K=\varnothing\) *before* the first scored payment. After five specified payments of the seed, the opposite pairs (7,8) and (13,14) are already independent. Paying the first preserves its exchange symmetry and leaves no equal fillings on the second, just as before. In the other control, first move the 40-name opening forward by the cross (41,51). The prospective \(q=(43,44)\) already sits in a mixed triple. Spending (45,46) in the independent six leaves that obstruction in place. At the original 40-name opening itself, before the cross, two other A names can be kept opposite. There the cross causes the loss on \(q\), and either (52,53) or (41,42) as first payment retains the equal response on the same \(q\). These distinguish loss from an inherited report, without treating the 40-name preparations as sampled cuts. [Main controls](../FREE-PERMISSION-20261215-001/certificate.md) · [Independent triple control](../FREE-PERMISSION-20261215-001/review/certificate.md)
