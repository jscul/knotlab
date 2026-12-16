# Independent review of the two free payments

**PASS at the specified 40-name opening.** Even-only support on the issue of the second payment certifies that exchanging the *first* payers would have changed the earlier relation. The certificate occurs with probability \(1/715\). I derived the joint law and the controls from the [fixed design](../design.md) and [earlier preparation](../../GROWN-PERMISSION-20261215-001/recognition.md) before looking at the new primary calculation.

## Two different tests

Write \(H\) for the missing words after forgetting all previously spent names. Exchanging the payers preserves the relation exactly when \(H(01,z)=H(10,z)\) for every complete exterior \(z\). The two equal-input cases of a transposition fix the whole word. At the second birth the tests instead are

\[
 e=[\exists z:\ H(01,z)H(10,z)],\qquad
 o=[\exists z:\ H(00,z)H(11,z)] .
\]

Here \(e\) gives even support and \(o\) gives odd support on the mixed new six. A missing word requires every hidden filling allowed by the fresh copy to be missing on the old side. A mixed fresh word allows precisely the two old fillings of opposite parity. A constant fresh word allows at least three and cannot be missing. Thus the report is \(Y=e\land\neg o\), where the two tests can use different exteriors. The swap concerns a different pair and a different opening. These distinctions hold on the full missing predicates and concern no assigned value.

The exact opening is a product of a mixed-even six, mixed groups of sizes 4 and 6 with odd total parity, and four mixed sixes with odd total parity. Each part has a complete menu. A pair crossing two parts reverses both fixed parities and cannot meet. Within a supplying group a transposition always preserves the relation. To break the exchange between two groups in one part, put a sole one at the marked source name and zero at the marked target with two other ones in its group. Set any further groups mixed even. The resulting missing word has odd total, and swapping the marked letters makes the source constant. This includes the case of two different sixes of equal size. The first-draw masses of changed exchanges are consequently \((10/40)(24/45)=2/15\) in the ten-name part and \((24/40)(216/276)=54/115\) in the 24-name part.

## All possible second payers

A payment in one part leaves the others as exact factors. The acting part grows by four. After the first payment all three parts still have complete internal menus with every name eligible. Their sizes are respectively (10,10,24), (6,14,24), or (6,10,28), according to which part was chosen. The next eligibility check tests \(e\lor o\) on each pair.

| First choice | Number of named pairs | Exchange changes the old relation | Second pairs with even-only new six |
| --- | ---: | --- | --- |
| In the independent six | 15 | No | None |
| Within the four or within the six of the ten | 6 or 15 | No | None |
| Across the four and the six of the ten | 24 | Yes | The three pairs in the three surviving names of the four |
| Within one six of the 24 | 60 | No | None |
| Across two sixes of the 24 | 216 | Yes | None |

Here is a proof of the full parity-support check. In a part requiring each group mixed and one fixed parity, keep two unmarked letters opposite in each marked group when possible. For *each* required input diagonal choose an exterior of the matching parity. An unmarked group of size at least three, or a mixed unmarked remainder of that size, can supply either parity. This covers all baseline pairs in the unchanged parts, including the single mixed-even six with four letters remaining after a pair. A payment inside that six creates the familiar mixed four and six at odd total. A cross in the 24 leaves obligatory mixed groups of sizes 5,5,6,6,6. An internal first pair in one of its sixes leaves a group of four that may be constant at even fresh parity and the other four groups of size six. Treating the four as mixed gives a sufficient witness for either diagonal of every second pair. The first case within the ten's old six likewise has sizes 4,4,6, all of which can be kept mixed to witness both diagonals.

After a first cross in the ten, its groups have sizes 3,5,6, all mixed at even total. A second pair inside the triple admits both opposite fillings together since they guarantee mixing. The remaining letter in the triple agrees with one of 00 and 11, so those two cannot both be missing at the same exterior. Every other pair can keep the unmarked letters of each affected group mixed, with the total adjusted as above. This proves \((e,o)=(1,0)\) exactly on the three exceptional pairs. Every other actual second pair in the table has \((1,1)\).

The first pair inside the ten's old four needs an extra check. Write its surviving two names as \(A\), the old six as \(B\), and the new six as \(C\). Total parity is even with \(B,C\) mixed and \(M(A)\lor p(C)=0\). A second pair disjoint from \(A\) can keep it mixed and fit the total with the two large groups. For payers in \(A\) or in \(A,B\), choose \(C\) mixed even, freeing \(A\). For one payer in \(A\) and one in \(C\), give the other five \(C\) letters weight two and \(B\) mixed even. For 00 and 11 make the remaining \(A\) bit zero. For 01 and 10 make it one. In both trials precisely the filling with odd \(C\) needs \(A\) mixed and gets it. These witnesses verify both parities even in the exempt group.

## Joint probabilities and controls

Each of the 24 qualifying first pairs has price \(2/(40\cdot9)=1/180\). Each of its three reporting second pairs has price \(2/(44\cdot13)=1/286\). All 72 named histories have probability \(1/(180\cdot286)\) each. The specific second pair in the witness was never reserved in this accounting.

| First payers' exchange changes the relation | Second issue even-only | Second issue admits odd |
| --- | ---: | ---: |
| No | 0 | 137/345 |
| Yes | 1/715 | 5935/9867 |

The four cells sum to one, and the stopped mass is zero. Among changed first exchanges the certificate reports a fraction \(69/29744\). Even following a cross in the ten, choosing two surviving names of its old six instead gives both parities. Under the separate weighting uniform on all legal unordered pairs at both draws, the report would instead have mass \((24/336)(3/382)=3/5348\).

In the reporting representative, pay (41,51), then (43,44). The second payers *are themselves interchangeable* inside the surviving triple. With the disjoint first rival (52,53), the exact same second pair now admits both parities. It also admits both after the control (41,42). One correspondence from the reporting history to the disjoint rival exchanges 41 with 52 and 51 with 53, fixing common old survivors and identifying later issues slot for slot. For the control use the exchange of 51 and 42 relative to the same reference. The transported pair and all later trial roles agree. These are comparisons of alternative choices at the common opening. A symmetry of that opening carrying one first choice onto the other would preserve the exchange answer and cannot do so here. Within-group permutations give such alternatives for each positive case.

A reachable counterexample challenges any extension to arbitrary starting openings. Move the start ahead by the legal (41,51) payment, leaving the mixed triple intact. First pay (45,46) in the untouched mixed-even six. Their exchange is a symmetry there. Now pay (43,44) in the unchanged triple. Its issue is even-only. This argument uses the same rule and exact independent factors. It changes the registered starting opening and makes no claim about the second study.

## The common continuation

At a fixed supporting exterior of the second issue \(U\), its slice consists of all mixed words with one parity \(t\). The four internal payments are \((63,64)\to E, (65,66)\to F, (69,70)\to G, (67,71)\to J\). Before the last, write \(R=(67,68)\), \(L=(71,72,73,74)\), \(f=p(F),g=p(G)\) and \(a=p(L)+1+g\). Undoing the three joins requires \(F,G\) mixed, \(M(L)\lor g=0\), \(M(R)\lor a=0\lor f=0\), and \(p(R)+a+f=t\). Take \(R=01\), \(L=0011\), \(f+g=t\). Keep five other letters of each \(F,G\) mixed. Every one of their 36 cross reversals then works at this exterior.

After the fourth payment let \(r\) be the value of name 68, \(L'=(72,73,74)\), and \(j=p(J)\). One of the two required fillings has 67 equal to \(r\), requiring \(a=0\) or \(f=0\) there, with \(a+f=t\). The resulting conditions are \(F,G,J\) mixed, \(M(L')\lor g=0\), \(t=1\lor f=0\), and \(r+p(L')+f+g+j=t\). Taking \(L'=011\), \(f=g=j=0\), \(r=t\) proves all common prefixes are legal at either entrance. At even entrance flipping one \(F\) and one \(G\) violates \(f=0\). At odd entrance the same reversal preserves all conditions when the other five letters in each output stay mixed. Thus 36 offers become zero on a certificate and remain 36 on each control. Since every free-draw output has even support, and each nonreporting output here also has odd support, the same fixed-exterior reduction applies to every case. This is a conclusion about the permission along the specified continuation. The continuation itself has not been selected by these two free draws. [Earlier fixed-exterior derivation](../../GROWN-PERMISSION-20261215-001/access.md)

## Check against the primary record

For an independent finite check, I enumerated weights inside the three proven factors. On every feasible pair of first groups, I compared the 01 and 10 sections over all exterior weights for the exchange answer and projected by trying all four hidden fillings in the primitive. On every group pair for the second payment I tested 01/10 and 00/11 separately at fixed exterior weights. Subsequent weighting used the named multiplicities and actual partner counts. A pilot on a cross in the largest factor took 0.0031 seconds internally. The 14 first types, second menus and exact sums took 0.04 seconds including startup at 11,804 KiB peak under a 256 MiB cap. Of 143,568 named histories, 72 have both answers yes, 103,704 have a changed exchange only and 39,792 have neither. All positive parity supports and the four *weighted* probabilities agree with the [primary result](../certificate.md) and [separate replay from the seed](../census/check.json). No assigned bit or individual missing word is sampled by this draw.
