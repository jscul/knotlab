# Minimum words determine the entire relation

[The complete count](../futures/count.md) · [Minimum and parts](minimum.md) · [Timing](clock.md)

Let S be the missing words of a reachable whole roster on \(N=8+4n\) names, \(k=N/4\), and let M consist only of those with k ones. **There is an exact inverse from M to S.** It uses no initial grouping and no information about earlier payers. In particular, for any two whole reachable openings of that size under one matching of names,
\[
                         S\subseteq H\quad\Longleftrightarrow\quad
                    M_S\subseteq M_H .
\]
This applies to arbitrary legal histories. It does not require random births.

Consider every partition into k nonempty classes of even size. Keep a partition if M contains **every** word obtained by putting a single 1 in each class, independently. For each retained partition take **every** word of odd sum in each class. The union is exactly S.

## Why this covers every missing word

Start with any missing word. On the singleton partition the [one equation per use](../futures/count.md) argument keeps an affine set through this word, cut out by at most k binary equations, entirely in S. Each chosen equation is invariant under complementing all the original letters. A current cell label changes by the parity of its number of names, including after any number of reverse steps, since each step replaces six letters by two. Each equation concerns one even cell or two odd cells. The seed total also has even length.

Every solution has weight at least k. Choose independent coefficient rows and then a basis of columns. Solving with all nonbasis letters zero needs at most one 1 per basis column. Hence there must be k of them and all are needed. In the coordinates of this basis the right side is all ones. No other column has two or more ones, since using it once could replace at least two basis columns. There is no zero column since the total parity equation, with all coefficients one, is among the original rows or their span. Thus the affine set is exactly odd sum on each class of equal columns. Complement invariance makes each class even. Every word with one 1 in each class belongs to M. This proves coverage.

## Why no extra word is introduced

Fix one retained partition. Write F for its odd-sum words and D for its words with exactly one 1 per class. So far we know only \(D\subseteq S\). In this proof we use the earlier history of S. The reconstruction itself need not be given that history.

Reverse the n births, starting with each available name as a singleton cell. A reverse step at issue W joins all cells hitting W into one, removing W and restoring its two payers. Each cell C also has a set \(I_C\) of **original roster indices** carried with it. These sets start as singletons, are joined by union, and always partition the N indices, even when the set of currently available names changes. Let \(h_C\) count the merges used to make the cell, including a one-cell replacement as one merge. When cells join, their counts add and one is added. For a word z write \(a_C(z)\in\{0,1\}\) for the label propagated by the reverse rule. Hence
\[
           a_C(z)=h_C+\sum_{j\in I_C}z_j\pmod 2.
\]
The labels are defined even before checking that z passes all steps.

For every \(z\in D\) there is an **integer** identity
\[
              \sum_{j\in I_C} z_j=h_C+a_C(z).
\]
It begins true. At each reverse step the number of 1 labels drops by at least one. It starts at k and must end at two or more at the seed, so every drop is exactly one. Summing the identity for the cells just merged and using that drop proves the next identity.

Consequently at most one class of the retained partition can meet both \(I_C\) and its complement. Otherwise the number of 1s there would vary by at least two over D, since the classes choose independently. If no class is split, the label is constant on F. If one class is split, the integer identity forces the label on D to be exactly the indicator that its chosen 1 is in \(I_C\). By the binary formula, on all of F this label is the parity of that class within \(I_C\).

At each reverse test, including the seed, examine the cells wholly inside the set being checked. Every word in D must give at least one such cell label 1, since otherwise the tested set could be constant zero. Either there is a fixed 1 among them, or some one class has **all** its possible choices in the indicated portions of the split cells. Indeed if every class had an uncovered choice, make all those choices together. This would give only zeros. In the latter case the labels belonging to that class in those cells still sum to 1 throughout F since they partition the class. Thus every word in F passes the exclusion of constant zero.

Complementing the N letters keeps F invariant and complements every current cell sum according to the size of that cell. An all-one filling at any of the tests would therefore give an all-zero filling for another member of F. Finally every member has the same total parity as D, so the seed parity test holds. These are exactly the reverse checks. It follows that \(F\subseteq S\). This proves the inverse and the inclusion equivalence.

## What it gives growth

Two names can meet precisely when two words in M differ just there. For the forward implication put the pair in one input piece and use singletons elsewhere, with every label flexible. A legal meeting gives a viable tuple. Apply the same column argument to the affine system through it. The weight here counts **piece labels**, with lower bound k. The total row still has all coefficients one. Choose the pair label as the single 1 in its equal-column class and one 1 in each other class. This viable tuple gives two old words of weight k by using the two opposite fillings of the pair. The reverse implication is the definition of a meeting. This proof uses no assumption that the initial witness was opposite.

Thus an exact predictor can retain M, recover S by the union, apply the [unchanged birth law](../context.md) and retain the new minimum words. The information suffices for every subsequent possibility and the current drawing probabilities. This need not be an economical algorithm. Neither the partition test nor the set of minimum words is asserted to be small. Growth still makes the actual choice by drawing, and the observer still matches names.
