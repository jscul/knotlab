# Why two unspent names can lose permission

**Confirmed for the specified switched payments.** The names in \((20,219)\) and \((26,219)\) survive in all 16 histories. When the first gate is paid, the parity of its six fresh letters equals the sum of letters 8 and 14 after the second payment. Changing 219 together with 20 or 26 violates this equation. When the first rival is paid, different equations hold. They permit \((26,219)\) in every such history and \((20,219)\) precisely when the second gate is paid. The choice between gate and rival is supplied. The equations and the two-name permissions then follow from the eight-place primitive. The third-gadget calculation identifies which later refusals have a spent name. [Three-gadget derivation](parity_three.md)

## The missing words at the first gate

Write \(a_n\) for the letter at name \(n\). Every sum below is modulo two. A missing word on the unpaid names has no filling of the paid names satisfying all copies of the primitive. A proposed pair is legal when some missing word stays missing after changing both letters. For a birth issuing a six \(U\), a new word is missing exactly when \(U\) is mixed and **both** old assignments to the paid pair with sum \(1+p(U)\) are missing. Here \(p\) denotes parity and a mixed word contains both letters. A mixed six permits exactly these two assignments by the odd rule. A constant six admits assignments of both parities, and all old missing words have one total parity. [Derivation from the primitive](../../THREE-INPUTS-20261214-001/referee-R1/parity_proof.md)

Put \((r,b)=(a_7,a_8)\), \((x_i,y_i)=(a_{13},a_{14}),(a_{19},a_{20})\) for \(i=1,2\), and \(W=(a_{21},\ldots,a_{26})\). Write \(h_i\) for the parity of all unpaid names in the 16 copies below gadget \(i\). The attainable values are \(0\) in every history and also \(1\) if either contribution of that gadget took A. Fixed concrete interior words can realize each of these parities. All later probes in this calculation leave those interior words in place. Write \(q_i=x_i+y_i+h_i\). Given admissible interiors, the exact remaining missing-word requirements are

\[
\begin{gathered}
W\text{ mixed},\qquad x_i\ne y_i\ \text{or}\ h_i=1\quad(i=1,2),\\
r+b+p(W)+q_1+q_2=1,\\
\text{exclude }r=b,\quad p(W)=q_1=q_2=1\ \text{occurring together}.
\end{gathered}
\]

The last exclusion is where a constant seed could be filled while all other copies took odd words. The two gadget interiors each join to their issuing copy through four paid names. The first line prevents each issuing copy from taking a constant. [Derivation for the identical four-contribution base](../../THREE-INPUTS-20261214-001/referee-R2/parity.md)

In particular paying \(x_i\) together with a name outside its gadget needs \(h_i=1\). The two old orientations change \(x_i\) while holding \(y_i\) fixed. At \(h_i=0\) one would have \(x_i=y_i\). The positive gate and rival witnesses at both cuts are included in the [certificate](parity_two.json). Thus gate \(i\) is legal exactly when either of its two contributions took A.

## After the first gate is paid

Let \(u=p(219,\ldots,224)\) and \(v=p(225,\ldots,230)\) denote the parities of the two issued sixes. When the first actual payment is \((7,13)\), both old orientations must obey \(r+x_1=1+u\). They force \(h_1=1\), so the total and the seed exclusion give

\[
b+y_1+u=1+p(W)+q_2,\qquad (p(W),q_2)\ne(1,1).
\]

For the exclusion, if \(p(W)=q_2=1\), one of the old orientations gives \(r=b\), and the total then forces \(q_1=1\). If the second gadget is narrow, \(q_2=1\) in every missing word, forcing \(p(W)=0\). This already gives \(b+y_1+u=0\), and the rival \((24,25)\) preserves that equation. If the second gate is paid, its old orientations on \((19,21)\) change both \(q_2\) and \(p(W)\). Avoiding \((1,1)\) in both orientations forces \(p(W)+q_2=1\), again giving

\[
a_8+a_{14}+p(219,\ldots,224)=0 .
\]

Both target pairs change exactly one letter in this equation. Every history taking the first gate therefore refuses both pairs.

## After the first rival is paid

Here \(h_1=0\), \(x_1\ne y_1\), and \(q_1=1\). Substituting the old orientations of the rival \((22,23)\) into the total gives \(r+b=p(W)+q_2\), where \(p(W)\) uses \(a_{22}+a_{23}=1+u\). The seed exclusion again forbids \(p(W)=q_2=1\). Where the second gate is paid, both old orientations change \(p(W)\) and \(q_2\), forcing \(r+b=1\). Using \(h_2=1\) and \(a_{19}+a_{21}=1+v\) gives

\[
u+v+a_{24}+a_{25}+a_{26}+a_{20}=0.
\]

Where the second rival is paid, \(h_2=0,\ x_2\ne y_2,\ q_2=1\). The seed exclusion forces \(p(W)=0\). Substitute the old pair sums \(1+u\) and \(1+v\) from the two rivals to obtain

\[
u+v+a_{21}+a_{26}=0,\qquad a_{19}\ne a_{20}.
\]

The last condition prohibits \((20,219)\). The following witnesses give every positive entry. The word in each row is missing before and after changing the indicated two names. The string under “other letters” uses the order in its cell. The two interior parities can be represented by the same interior words on both flips. The two-completion formula above checks the four old orientations at the two payments.

| Second payment | Probe | Other letters | \(h_1,h_2\) | Word on 219–224 | Word on 225–230 |
|---|---|---|---|---|---|
| Gate \((19,21)\) | \((20,219)\) | \(7,8,13,14,20,24,25,26\) read \(01010001\) | \(0,1\) | \(011000\) | \(011001\) |
| Gate \((19,21)\) | \((26,219)\) | \(7,8,13,14,20,24,25,26\) read \(01010000\) | \(0,1\) | \(011000\) | \(011000\) |
| Rival \((24,25)\) | \((26,219)\) | \(7,8,13,14,19,20,21,26\) read \(01010100\) | \(0,0\) | \(011000\) | \(011000\) |

If the first rival \((22,23)\) is paid in **every** history, it is legal throughout. Each displayed witness still works when the first gadget is wide, since that gadget can still realize \(h_1=0\). The second gate still requires width in its own gadget, and the last condition above still rules out \((20,219)\) whenever that gadget is narrow. Under this change of payment policy, \((20,219)\) reads just the second gate, and \((26,219)\) always meets. Under the recorded policy the first new six itself admits both parities on every branch. The restriction appears when one of its names changes with a particular partner.

The independent arithmetic check verifies the entire reduced missing relation against both old completions for each payment. It also checks both orientations of each target probe with all other letters fixed. [Checker](parity_two.py) · [Recorded results and witnesses](parity_two.json)

## Why a common continuation of these gadgets cannot give either negative literal

There is a direct comparison on matched physical words. At one completed contribution write \(V,T\) for the two private sixes in A's labels. In B the matching assigns the first name of \(V\) to the surviving letter of the issuing copy, leaving the five other names at its first child. In A the requirements are that \(V,T\) are mixed and at least one has even parity. In B the other five \(V\) names must be mixed, \(T\) must be mixed, and the surviving letter must differ from the combined parity of those five names and \(T\). The last equation is \(p(V)+p(T)=1\). Hence **each matched B word also qualifies in A**. Of the 4,096 possible twelve-letter words, 1,860 qualify in B and 2,820 qualify in A. Direct enumeration finds zero B words outside A. [Local requirements](../../THREE-INPUTS-20261214-001/referee-R2/parity.md) · [Arithmetic check](parity_two.json)

In a missing word these local requirements force the interior copies to take odd words in any putative filling. All-odd feasibility on the four names connecting the connected 16-copy group to its issuing copy depends just on the group's parity. Replacing B by A on the same letters preserves that parity, the other local requirements, and the missing word. Thus the full matched missing set at the completed base can only increase. This holds for each contribution separately.

A common payment takes an intersection of two old completions for each new mixed word. It preserves inclusion of the matched missing sets. This remains true after any finite common continuation legally executed in every history, even if a later birth uses private names. A pair legal in the narrower history has the same two-word witness in the wider one. Both reported probes lose permission when the first gadget goes from narrow to wide with the second wide. Neither rule can result from a single such continuation of these completed gadgets. This conclusion uses the fixed A/B matching and meaning of wide. The earlier general exclusion of an agreement-only or disagreement-only rule is a different statement. [Earlier shared-sequence proof](../../SELF-ORGANIZE-20261214-001/referee-R1/no_matching.md)

## Which information the histories retain

The matched twelve private letters of each contribution have a parity. B offers one, and A offers zero or one. Each finished join contributes one, so the combined parity of a gadget's two joins is zero. For a missing word at the completed base, the gadget offers its issuing copy the parity \(h_i\), the sum of its two private parities. Its joins and their children must also satisfy their local requirements. Those requirements use the same named letters across all histories. Fix them and fix the parities \(h_i\). The possible fillings of the four names each gadget shares with its issuing copy are now identical across histories realizing those parities. This follows by solving the odd equations throughout each connected 16-copy group.

Consequently a continuation using only names outside the private contributions can observe at most the set of \(h_i\) each gadget offers. Indeed, in two histories with the same gadget widths, a two-word witness can pick the same \(h_i\) in both, using one fixed concrete private word of that parity per gadget in each history. Every old completion of every subsequent payment then tests the same constraints on its other names. This reasoning includes payments on names issued by joins. A policy that reads only those outside permissions makes the same choice in the two histories. For the three-gadget base this leaves at most three observed bits.

The private words give a separate measurement. In the two-gadget run, compare **ABAA** and **BAAA**, listing the first gadget's two contributions before the second gadget's. Both gates are legal and both are paid in both histories. Paying the first gate requires \(h_1=1\). The B contribution must have odd private parity, forcing the A contribution's private parity even. Thus the *first* contribution's private parity is always even in ABAA and always odd in BAAA. Direct calculation on the physical copies confirms both singleton parity sets. The three-bit bound concerns what the chosen gates read. [Physical parity check and named letters](parity_two.json)
