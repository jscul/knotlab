# A fixed comparison for a running parity

This is a supplied order for [the second question](question.md). Letters denote groups, subscripts count their original slots from one. A cross uses one specified name in each of two different groups. A double uses a pair from one group. Number each resulting fresh six in advance. Private slots and outputs of an alternative are never common inputs later.

**Opening.** Double the first seed pair. Twice take two full groups and cross their first three slots in matching order, three births each time. There are four triples and four full sixes. Use one triple to spend its first letter against slot 1 of $A_0$, leaving $A_1$ intact. This fixes an initial zero and leaves two full reserves $R,L$. Alternatively let this decision choose slot 1 of $A_1$ using a distinct letter of the triple to start at one. Those are the two competing opening proposals. For the count of tens below, fix the initial zero. No claim of automatic preparation is made here.

## One round (33 births)

1. Cross $R,L$ on slots 1,2,3 in order. Call the three fresh sixes $B_1,B_0,S$, and the two remaining triples $G,Z$ in that order. Cross $Z_1,S_1$ for the next reserve $R'$. Number the triples afresh. (4 births.)
2. For each of $P=A,B$ do two crosses on $P_1,P_0$ in matching slots 2 and 3, giving $F_P,T_P$. Double slots 5,6 of $P_1$ for $D_P^0$ and of $P_0$ for $D_P^1$. When the decision on slot 1 chooses value $v$, only $D_P^v$ will be able to meet names in the continuing part. (8 births.)
3. For the marked variant double slots 3,4 of $D_B^0$. Decide the new bit $b$ by choosing $G_1,B_{1,1}$ for one or $G_2,B_{0,1}$ for zero. (2 births.) These two and the preparations on $B$ commute on their disjoint inputs when the decision is taken first. Count the marked product of ten only after the decision. The unmarked version skips the extra double.
4. Give the two decisions to two separate preparations. Into $H_1=F_A,J_1=T_A$ deliver $a,b$ in slots 1,2 respectively. Into $H_2=F_B,J_2=T_B$ deliver $1-a,1-b$ in slots 1,2. A delivery always offers both values: the source is slot $i$ of $D_P^v$ for destination number $i=1,2$. The target is the prescribed slot of $H_i$ for a delivered one or $J_i$ for a delivered zero. Pay the only legal option. Do $A,B$ for the first destination, then $A,B$ for the second. (4 births.)
5. Prepare $i=1,2$ in order. In each make $F_i=(H_{i,3},J_{i,3})$, $T_i=(S_{i+1},J_{i,4})$, $W_i=(H_{i,5},H_{i,6})$, $V_i=(J_{i,5},J_{i,6})$. Slot 1 of $S$ is already spent and the next two uses leave a triple. (8 births.)
6. Take $H_3=F_1,J_3=T_1$. For $i=1,2$ offer $(W_{i,1},H_{3,i})$ or $(V_{i,1},J_{3,i})$. Pay the only legal one. Thus the inputs at the third preparation are the *complements* of the preceding results. (2 births.)
7. Prepare $i=3$ by the same four births, using $F_{2,1}$ as spare instead of an $S$ slot. Preserve the full $L'=T_2$. (4 births.)
8. Offer $(V_{3,1},T_{3,1})$ for one and $(W_{3,1},F_{3,1})$ for zero. Pay the only legal one. Put $A_1'=T_3,A_0'=F_3$. Return to step 1 on these groups and $R',L'$. (1 birth.)

The letters $F_A,T_A,F_B,T_B$ in step 2 differ from $F_i,T_i$ in step 5. Only the four reserves and current groups $R',L',A_1',A_0'$ enter another round. A receipt always means an actual legal birth. Its private output is never the source of later evidence.
