# Two returns from the same loss

**Standard statement.** Six payments after the observed loss in a ten can separate two already prepared tens at a single new loss. On this shortest construction for the specified physical preparations, either loss has the same effect on all subsequent common proposals for which both omissions are defined. A different construction takes twelve payments to the separation and seventeen through both child losses. Each child then needs the separating payment, and the direct test omitting the older loss gives a defined refusal. The two restored proposals can be paid jointly in the first construction. In the second each can be paid separately even after both losses, and paying either removes the other. Both children supply the original starting configuration.

**Nearest known result.** The [loss inside a prepared ten](../../FIRST-DEPARTURE-20261213-001/restart/after.md) gives the starting sixteen. The [two-completion rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md) gives the exact new missing table. The [previous simultaneous departure](../../FIRST-DEPARTURE-20261213-001/challenge/proof.md) prepared the departing groups before the earlier loss. Here every preparation for the new separation takes place after it.

## The common start and three local calculations

Write $M(G)$ when both letters occur in $G$, and $p(G)$ for the sum of the letters modulo two. All products describe the **missing** words on the available names. At a fixed exterior the new six $U$ must be mixed, and both old orientations of the input pair with sum $1+p(U)$ must be missing. Thus a permitted pair has two missing words differing on exactly its names. Two disjoint pairs can both be paid precisely when their four backward orientations work at one exterior, for some two mixed receipts. Every nonempty table below has fixed total parity. This gives full proper projections of the allowed relation, and the all-zero physical word supplies an allowed state. Backward witnesses to a final table certify each earlier payment.

In the starting ten, pay the second double on two of the original four. Let $A,B$ be the sixes made by the two doubles, leaving a pair $P$. Just before $g=(A_1,B_1)\to D$ the table is
$$
M(A)M(B),\qquad p(P)+p(A)+p(B)=0,\qquad(p(A),p(B))\ne(1,1).
$$
The two orientations at $g$ change both six parities, forcing $P$ opposite. The other factor is
$$
M(A_{2:6})M(B_{2:6})M(D),\qquad p(A_{2:6})+p(B_{2:6})+p(D)=0. \tag{1}
$$
An explicit physical opening from the seed, numbering fresh slots consecutively from 9, is $(1,2),(3,9),(4,10),(5,11),(6,12),(7,8),(39,40),(41,42),(45,51)=g$. Here $A=45$–$50$, $B=51$–$56$, $P=(43,44)$ and $D=57$–$62$. For example $(43,46)$ is offered before $g$: keep $B$ even and flip the two marked letters with the remaining $A$ letters mixed. It is refused after $g$.

The following formulas hold at a fixed effective parity $s$ of an intact six $H$ for which all mixed words of that parity occur. In particular they can be used when $s$ varies with the exterior.

1. A first double in $H$ gives $U$ and leaves four letters $R$. The conditions are $M(U)$, $M(R)$ or $p(U)=0$, and $p(R)+p(U)=1+s$. At $s=0$ the four must be mixed, giving exactly the required ten. All mixed choices on the four and six of the stated total work at either $s$.
2. A second disjoint double gives $V$ and leaves $H_5,H_6$. Write $u=p(U),v=p(V)$. Besides mixing on the sixes the conditions are
   $$
   p(H_5,H_6)+u+v=s,\qquad s=1\quad\text{or}\quad (u,v)\ne(1,1). \tag{2}
   $$
   If either old pair is opposite, the whole six is mixed in every backwards orientation. When both pairs may be equal, the remaining pair must be opposite. The parity equation gives (2). Now cross $(U_1,V_1)\to N$. The tails $U_{2:6},V_{2:6}$ and $N$ must be mixed. In addition,
   $$
   s=1\quad\text{or}\quad M(H_5,H_6),\qquad
   H_5+H_6+p(U_{2:6})+p(V_{2:6})+p(N)=1+s. \tag{3}
   $$
   Indeed the two old orientations toggle $u,v$ together. At $s=0$ they must be opposite parities, forcing the remaining original pair opposite as well. At $s=1$ no such restriction is left. Before the cross the pair $(H_5,U_2)$ can flip at either $s$ by choosing $v=0$ in (2). After it the same pair can flip exactly in the $s=1$ section, keeping the other letters of its five mixed. Effective $s$ is unchanged by this flip as both letters are in the same terminal. At $s=0$ the output of (3) is exactly the opposite pair and (1) on new physical names.
3. Doubling all three disjoint pairs of a mixed six of parity $q$ produces mixed sixes of parities $b,c,e$ with
   $$
   b+c+e=1+q,\qquad (b,c,e)\ne(1,1,1). \tag{4}
   $$
   An even receipt supplies an opposite old pair. With three odd receipts the backwards orientation making every old letter equal is unavoidable.

## Six payments to the split, with both shortcuts

Use the following actual rows after $g$. The slots keep their original numbers throughout.

| Row | Inputs | Receipt |
| ---: | --- | --- |
| 1 | $A_2,B_2$ | $Z$ |
| 2, 3 | $A_3,A_4$ and $B_3,B_4$ | $C,E$ respectively |
| 4, 5 | $C_1,C_2$ and $E_1,E_2$ | $C',E'$ respectively |
| 6 | $A_5,B_5$ | $F$ at the separating loss $f$ |

After the first row the two old tails are mixed fours. After rows 2 and 3 their remaining pairs satisfy
$$
[M(A_5,A_6)\text{ or }c=0]\,[M(B_5,B_6)\text{ or }e=0],\qquad
p(A_5,A_6)+p(B_5,B_6)+c+e+p(D)+p(Z)=1,
$$
where $c,e$ refer to the effective original parities of $C,E$. Rows 4 and 5 put a ten at each of these parities by calculation 1. Before $f$, fix both remaining old pairs opposite. The watched $C_5,E_5$ can flip together: hold both remaining terminal fours mixed in either orientation, both terminal sixes mixed, and select $D,Z$ of the joint parity needed for the two words. The same construction works for any one name of each ten. Every pair inside either ten is offered by the all-mixed sector. Thus all twenty old names were in one menu. Paying $f$ visits both choices of $A_5$ and $B_5$ with $A_6,B_6$ fixed. This forces $c=e=0$. Conversely these values suffice. The residual main table has $A_6,B_6$ free apart from its even total with the three mixed sixes $D,Z,F$. Both independent terminal factors are precisely the odd-total tens of calculation 1. The watched meeting disappears.

In each ten $H=C,E$, double $H_3,H_4\to H''$ and pay $g_H=(H'_1,H''_1)\to D_H$. Watch $J_H=(H_5,H'_2)$. These are two further payments per child, ten in total after $g$. Equation (3) shows the two actual losses and the fresh positive controls $(D_{H,1},H'_2)$. With $f$ alone omitted, hold both old pairs opposite. Now $c=e=1$ can hold together, by selecting the joint parity of $D,Z$. At that fixed exterior the two post-cross $s=1$ tables are independent. Each $J_H$ is offered and all four backward orientations for paying both coexist. The sibling's actual rows are retained in either order.

**Exact exchange control.** With just $g$ omitted, $f$ performs the same physical cross as $g$ at a different slot of each original supplier. More precisely the two single-omission rosters, after the slot of $f$, are isomorphic by exchanging $A_1,A_5$ and $B_1,B_5$ and matching $D,F$ by slot. All the intervening physical knots are fixed. The $f$-omitted record with $g$ paid therefore gives every answer just obtained also on the $g$-omitted record with $f$ paid. In particular the meeting at $f$ survives after it when $g$ is omitted. Immediately before $f$ in that omission it is already offered: the first common $A_2,B_2$ cross is the original separating cross, leaving the restored $A_1,B_1$ in the fives. Take the untouched $A_1,A_5,A_6$ and $B_1,B_5,B_6$ mixed after the next two doubles, so that both $c,e$ can toggle at fixed other letters. Later common rows and probes on surviving names are literally identical between tapes. The four swapped input slots are unavailable in at least one of the omission rosters, and neither receipt exists in both. Thus **every further comparison defined on both omissions** retains the exchange. Further common service cannot remove just one shortcut.

**Scoped minimality.** Suppose both target tens are already present on physical names before $f$ and are disjoint. Each must consist of four untouched survivors of a six issued after $g$ and the intact six issued by its unique internal double. Require the work to stay in (1), with $D$ untouched through $f$. Four distinct preparation rows are necessary, the issuers of the two parent sixes and their two doubles. If there were precisely four, both original issuers must take names in the old fives $A,B$. Every other new name must survive to $f$, apart from the specified internal doubles. For the same reason $f$ must use two more old names in $A,B$.

* If a parent was made by an $A,B$ cross, its own parity enters the outside through the joint total alone. In the two possible input orientations each old tail must satisfy its own condition in both orientations. This holds whether the other original issuer is earlier or later, and whether it was a cross or a double. If there is an earlier double its guard belongs entirely to that old side and the other child. The later $f$ cannot introduce the cross child's parity into any guard: all its inputs are in $A,B$, and $D$ still absorbs either total. Choose all-mixed words of either effective parity in this child's four and six with $D$ fitting the total. Its ten is not fixed at the required odd total.
* If the two parents came from doubles on different fives, each old remainder is a triple guarded by “mixed or child even.” For a cross $f$ keep both surviving pairs opposite. For a double $f$ in one triple, keep the other triple mixed and set the first child even. In either case at least one parent can be odd, with $D$ fitting the total.
* If both came from doubles on one five, that five has one old survivor. Its only guard on the two children is that they cannot both be odd. Indeed the old singleton can be matched by both equal pairs exactly when both children are odd. A further $f$ either crosses the singleton with the other five or doubles in that five. The guard still allows either selected child odd with the other even. Take the other old tail mixed in the cross case, or an even $f$ receipt in the double case, and use $D$ for the total.

Thus four preparations cannot give both odd-total tens at $f$. The six-row example attains the bound of five preparatory payments and the separating payment. This counts the stated physical preparations and does not bound separations of groups with arbitrary provenance.

## Seventeen payments through two children, with the shortcuts removed

Here are the common rows after $g$.

| Row | Inputs | Receipt |
| ---: | --- | --- |
| 1, 2 | $A_2,B_2$ and $A_3,B_3$ | $Z,T$ |
| 3 | $A_4,A_5$ | $Q$ |
| 4–6 | $Q_1,Q_2$ then $Q_3,Q_4$ then $Q_5,Q_6$ | $J,C,E$ |
| 7, 8 | $C_1,C_2$ and $E_1,E_2$ | $C',E'$ |
| 9, 10 | $J_1,J_2$ and $J_3,J_4$ | $L,K$ |
| 11 | $L_1,K_1$ | $N$ |
| 12 | $J_5,L_2$ | $F$ at $f$ |
| 13 | $A_6,B_4$ | $Z'$ |
| 14, 15 | $C_3,C_4$ then $C'_1,C''_1$ | $C''$, then $D_C$ at $g_C$ |
| 16, 17 | $E_3,E_4$ then $E'_1,E''_1$ | $E''$, then $D_E$ at $g_E$ |

On the displayed physical opening these seventeen pairs, in order, are

    (46,52) (47,53) (48,49) (75,76) (77,78) (79,80)
    (87,88) (93,94) (81,82) (83,84) (111,117) (85,112)
    (50,54) (89,90) (99,141) (95,96) (105,153)

The three watches are $(91,97),(91,100),(97,106)$.

**Where the two entrances come from.** In (1) each of the first two crosses requires exactly that each remaining tail be mixed. At row 3 the old $A_4,A_5,A_6$ must be mixed, so only opposite orientations of the doubled pair work. The receipt $Q$ is an independent mixed-even six. The outside factor has the singleton $A_6$, mixed $B_{4:6},D,Z,T$ and odd total. In the omission of $g$ row 1 itself performs the original separating cross, separating exactly the same opposite $P$. Row 2 then leaves mixed fours $(A_1,A_4,A_5,A_6)$ and $(B_1,B_4,B_5,B_6)$. Write $q=p(Q)$, $\alpha=A_1$, $\gamma=A_6$. Row 3 gives the **exact** remaining conditions
$$
M(Q)M(B_1,B_4,B_5,B_6)M(Z)M(T),\quad
[q=0\text{ or }\alpha\ne\gamma],\quad
\alpha+\gamma+p(B_1,B_4,B_5,B_6)+p(Z)+p(T)+q=0. \tag{5}
$$
For $q=1$ take $\alpha\ne\gamma$, the $B$ triple mixed and the restored $B_1$ fitting the total. This fixes an entire exterior allowing every mixed odd word on $Q$. An even section also exists. An arbitrary actual history in the old opposite pair and its descendants can be kept by commuting its rows with the alternate separating cross. Other old parts were independent before $g$.

**The private four payments.** In (4) put $b=p(J),c=p(C),e=p(E)$. Rows 7 and 8 prepare the terminal tens at $c,e$. At fixed $b$, rows 9–11 are exactly (2)–(3) with $H=J$ and $U,V=L,K$. Thus $L_{2:6},K_{2:6},N$ are mixed, their parity plus $J_5+J_6$ is $1+b$, and $b=0$ requires $J_5,J_6$ opposite. At row 12 the flip of $J_5,L_2$ is therefore possible exactly when $b=1$. Both old orientations then work exactly when $L_{3:6}$ remains mixed. After this row the private table has that mixed four, mixed $K_{2:6},N,F$, and
$$
J_6+p(L_{3:6})+p(K_{2:6})+p(N)+p(F)=b=1.
$$
All its names are independent of the terminals at this fixed parity. At $q=0$, (4) now forces $c=e=0$. The tens therefore separate with every mixed four and six of odd joint total on each. Just before $f$, $q=0,b=0$ allows both $(c,e)=(0,1),(1,0)$. The marked pair $(C_5,E_5)$ can flip by moving between these rows while all other physical names are fixed and all touched tails stay mixed. This works for any pair of one name in each ten. Internal pairs are also permitted. The private inputs belonged to this same menu. With $J_5,J_6$ initially opposite and $L_{3:6}$ mixed, either $J_5$ or $L_2$ can toggle $b$ from zero to one together with the odd terminal's marked name. Thus $f$ is an actual loss on names already present. In the $g$ omission take $q=1$ in (5). Then $b=1$ allows $01,10$, so the very same watch survives both before and after $f$ with one exterior. This gives $g\to f$. As a fresh control, $(F_1,F_2)$ is offered and $(F_1,C_5)$ is refused under either entrance after $f$. A single flip on $F$ changes the private total, while $b=1$ is forced.

**The retained row that removes the older effect.** Row 13 takes $\gamma$ and $B_4$ in the actual outside factor. The other two $B$ letters can be opposite, and $\gamma$ is free apart from the one total, so the pair is permitted. In (5), $q$ is an effective parity of the physically disjoint $Q$ family. Holding that whole family fixed in the two backwards orientations holds $q$ fixed. At $q=1$, one value of $\gamma$ equals the restored $\alpha$ and fails. Thus even if $g$ alone is omitted, row 13 forces $q=0$. This is possible: take $B_5,B_6$ opposite, take the mixed new receipt of either required parity, and fit the exterior total with $B_1$. The internal $Q$ relation on that section is exactly the actual one. In the $f$ omission, $g$ was retained and row 13 acts outside the independent $Q$ family.

**The two tests.** Again watch $J_H=(H_5,H'_2)$ at $g_H$ for each $H=C,E$. By (2)–(3) the watch passes before and fails after at the actual even entrance. The fresh control $(D_{H,1},H'_2)$ passes after, including under either earlier omission. With $g$ alone omitted and $f$, row 13 retained, both terminals are necessarily even. The same before/after loss persists. With $f$ alone omitted choose $q=0,b=0$ and put the single odd terminal at the child under test. This restores its precise watch through the paid $g_H$ while the other child's entire actual even history is legal. Both probes separately remain available at the common cut after row 17. They cannot be paid jointly in either order. Each requires its own effective parity odd, a value fixed over all backwards orientations of that probe. At $q=0$ there is at most one odd terminal at every private exterior. If row 13 is skipped in the older omission, $q=1,b=1$ instead restores both watches individually, demonstrating the work done by that row. No comparison spends either absent receipt. All common births use the same input names and match their outputs by row and slot.

**Repetition and limits.** Each actual child loss returns (1) and an opposite pair on its own names. Both children can start the displayed tape again. At a parent $f$ omission hold the sibling even and use the tested child odd. This retains arbitrary service of the sibling along its actual history, even when its preparations precede the tested child. At a $g$ omission the first alternate cross separates the old $P$ and (5) permits the exact even $Q$ section through row 13. Consequently all local arrows and their older-omission controls hold in one prescribed tree through any finite depth. Complete successive finite generations to obtain one order carrying them all.

On that order the losses' own receipts stay unused in the entire continuation. With an old $f$ omitted the section $b=1$ permits both even children and their complete actual futures. With an old $g$ omitted use the even section just described. Thus these omission comparisons remain defined as far ahead as desired. If the omitted ancestor predates a retained $g$ in a later block, the two intact sixes supplying that $g$ were still issued and must each be mixed. Its two old orientations force each residual five mixed. Rows 1 and 2 similarly force the old $A$ triple mixed, even in the presence of additional constraints. Row 3 therefore forces $q=0$. A later retained $f$ fixes both terminals even and the older omission restores neither its watch nor their later watches. The omission of $g$ itself at those latter tests is handled by row 13.

For eventual spending protect receipts through their own finite tests, postpone service of any pending sixteen until its turn, and then process old names in finished independent factors in order of age. Every such name has a partner in its factor. New service receipts can be put after all previously waiting names. Each sixteen is processed after finitely many other prescribed blocks, and no one original name of it passes into the grandchildren's sixteens. This gives eventual use together with all the stated local tests. An old omission whose receipt was subsequently used ceases to define a comparison at that later cut. These are selected physical orders. No frequency or infinite-survival conclusion follows from prescribing them.
