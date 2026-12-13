# An untouched loss can have no child, or have one on the very next draw

**Standard statement.** For each $k\ge1$, the eight-name seed admits $2^k$ histories with the same entire named present, the same specified $k$ paid losses $e_i$, the same surviving watches and the same $k$ untouched receipts. For each zero bit, its loss has had no direct successor and can never have one under any continuation from this cut. For every one bit the same next payment $f$ is an actual direct successor if paid. All the marked losses and $f$ use the same physical input slots in all histories. The construction takes $21k+10$ births to the common cut, and one further birth for $f$.

**Nearest known result.** The [sixteen-payment construction](../../REMEMBER-CAUSES-20261213-001/merge/proof.md) gave every answer vector to one subsequent refusal. A negative at one refusal left other possible successors open. Here one matched history rules out **every** direct successor of the marked payment, including further continuation and any child prior to the indicated cut. [General test for all prospective targets](update.md)

## The marked payment

Work with the missing relation. A pair $a,b$ is offered when two missing words differ on precisely $a,b$. A birth issuing $V$ requires $M(V)$ and both older completions of sum $1+p(V)$, where $M$ means mixed and $p$ denotes parity. Sums are modulo two. A nonempty missing section witnesses K1, fixed total parity gives K2 and the all-zero allowed word witnesses K3. This applies to every physically retained row below. [Eight-name law](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

In the first eight payments of each marked stage use the following inputs. A numeral following a letter denotes an individual birth slot.

| Rows | Ordered payments |
| --- | --- |
| 1–3 | Double the three consecutive pairs of the current six $Q$ to issue $B,D,C$ in that order |
| 4–6 | $(B_1,B_2)\to I$, $(B_3,B_4)\to S$, $(I_1,I_2)\to T$ |
| 7, 8 | $(B_5,I_3)\to W$, $(T_1,W_1)\to J$ |
| 9, 10 | $(S_1,S_2)\to A$, $(S_3,A_1)\to K$ |
| 11, the marked loss $e$ | $(A_2,I_4)\to H$ |

Write $q,b,c,d,s$ for the corresponding original parities. The first three payments require mixed $B,C,D$, $b+c+d=1+q$, and forbid $b=c=d=1$. At row eight write $u=B_6$, $G=I_{4:6}$, $T'=T_{2:6}$ and $W'=W_{2:6}$. At fixed $b$ the exact private requirements are

$$ M(S)M(T')M(W')M(J)M(G)[b=1\ \text{or}\ s=0],
\quad 1+b=u+p(G)+s+p(T')+p(W')+p(J).\tag{1}$$

Only $b$ occurs in the conditions outside this private group. [Derivation through row eight](../../FREE-CAUSE-20261212-001/cost/proof.md#one-decision-on-an-intact-six)

Rows 9 and 10 are entirely within $S$. Put $S'=S_{4:6}$ and $A'=A_{2:6}$. They replace the factor $M(S)$ by

$$M(A')M(K)[M(S')\ \text{or}\ s=1],\qquad s=p(S')+p(A')+p(K).\tag{2}$$

Indeed, after row 9 the residual old four must be mixed when $p(A)=1$. Row 10 tests both $A_1$ values. In the completion with $p(A)=1$, a constant triple $S'$ of value $z$ requires $S_3\ne z$, and the parity before row 10 gives $S_3=s+z$. This proves (2) for constant and mixed triples.

The marked payment flips $x=A_2$ with $y=I_4$. This flips $s$ at fixed $b$. Equations (1) and (2) therefore force $b=1$, $M(S')$, $M(A_{3:6})$ and $I_5\ne I_6$. These suffice. Besides that opposite pair, the private group consists of the free $u$ and the mixed $S', A_{3:6}, T', W', J, K,H$ at one fixed total parity. In particular $J$ and $K$ are interchangeable ordinary mixed sixes here. At the terminal groups, $b=1$ sends an even input to $(c,d)=(0,0)$ and an odd input to $(0,1)$ or $(1,0)$.

The marked payment removes $(u,C_1)$, both of whose physical names survive to the final test. Before paying it, choose $d=0$ and $s=0$, keep $G,S',A',K,T',W',J$ mixed and $C$'s untested tail mixed. Vary $u,C_1$ together, varying $b,c$ at fixed $b+c=1+q$. One of the other mixed groups can fit the initial private total. After payment $b$ is fixed, so $u$ belongs to a separate fixed-parity group. The receipt $H$ will never supply a required intervening input.

## Ten payments after the loss

| Bit | Row 12, issue $R$ | Row 13, issue $V$ | Row 14, issue $L$ |
| --- | --- | --- | --- |
| 1 | $(J_1,W_2)$ | $(K_1,K_2)$ | $(J_2,W_3)$ |
| 0 | $(K_1,W_2)$ | $(J_1,J_2)$ | $(K_2,W_3)$ |

At rows 15–18 pay $(V_1,V_2)\to U$, $(V_3,V_4)\to Z'$, $(U_1,Z'_1)\to N$, $(V_5,U_2)\to F$. These rows select exactly effective $v=p(V)=1$. After the first two doubles and cross, $v=0$ requires $V_5,V_6$ opposite. The last payment varies $V_5$ with $V_6$ fixed, leaving $v=1$ and a nonempty separate part at fixed total. [Four-row derivation](../../REMEMBER-CAUSES-20261213-001/merge/proof.md#seven-private-payments-whose-difference-disappears)

The twice-crossed six has a mixed remainder of four. The doubled six has a mixed remainder of four or $v=0$, so at the end both remainders are mixed. $W_{4:6}$ is mixed. All other predicates and totals coincide by physical name. The last three rows are common in both histories:

$$ (A_3,A_4)\to X,\qquad(A_5,A_6)\to Y,\qquad(I_5,I_6)\to Z''.\tag{3}$$

In the actual history $X,Y$ must be mixed and cannot both be odd. If they were both odd, their two old pairs could all be equal; an even receipt always supplies an opposite old pair. The last receipt $Z''$ must be mixed even. The two histories have now spent exactly the same physical names and have the same entire relation on the same remaining names. They differ in physical incidence even under consistent renaming. The doubled six feeding the four-row selector was issued using a sibling $A_1$ of the marked input $A_2$ exactly in the bit-one case.

## What withholding $e$ does

The omitted tape restores $x=A_2,y=I_4$ and leaves out $H$. Every retained cleanup payment stays within the original $B$ family, so its two older completions preserve $b$. In (3) the old guard $M(x,A_{3:6})$ reduces to the same condition that $X,Y$ are not both odd. With both odd their old pairs can all equal the restored $x$; with either even they already contain both letters. The old $M(y,I_5,I_6)$ requires $Z''$ even whichever $y$ is restored.

For **zero**, the first $K_1,W_2$ payment probes both values of $s$ at fixed $b$. Thus (1) forces $b=1$ and (2) forces $M(S')$. All succeeding guards are now independent of $s$. The two calculations in (3) remove the only remaining dependence on $x$ and $y$ separately. Their only occurrence is through $x+y$ in the private total. Flipping both restored inputs together therefore preserves the **full omitted missing table** at each common exterior. Its exception set is empty. This remains true through every further payment avoiding $H$. Any payment using $H$ ends the literal comparison. [Sterility lemma](update.md#all-candidate-next-losses-at-once)

For **one**, the $J,W$ crossings are outside the original $S$ family, and both $K$ inputs are spent together. The four rows selecting $v=1$ act within their receipt; both doubles on the four $A$ siblings also act within $S$. Hence $s$ retains one value through every old completion in this whole cleanup. At any actual private word, choose $x$ to make $s=0$. Indeed in (2) $p(A')=x+p(X)+p(Y)$ after the two doubles, and the effective $p(K)$ is fixed by the current K-family letters and the known number of its internal payments. $S'$ is already mixed. Then choose $y$ to fit the full original $B$ parity equation with $b=0$. The guards in (3) hold at this very common word regardless of $x,y$. The $b=1$ section is likewise available. All other private families can keep their actual common values. In particular no missing receipt and no alternative intervening payment has been introduced.

Neither version had already passed the effect to a child during its own ten cleanup rows. To see this for the first seven, let $D$ be the result of applying the rows paid so far just to the three original factors $M(K)M(J)M(W')$. Every omitted word satisfies $D$. In the actual history these seven payments act only on those factors and their descendants. All that is required of the other private variables is the opposite $I$ pair, mixing on $S',A_{3:6},T',H$, and a fixed private total with the free $u$. Take a common meeting in this private group allowed by the omission after such a payment. Keep its witness on $D$. Arrange the letters of $S', A_{3:6},T'$ mixed across both orientations. For one flipped letter choose two untouched letters opposite; for two in one group one may choose those two opposite. Choose a fixed mixed $H$ of the parity fitting the private total. This gives an actual meeting as well. A pair crossing the separate $I$ pair or crossing the whole private group was unavailable in the actual history before each cleanup, and the $I$ pair itself stays offered. Outside groups keep their full relation. A watch containing an $H$ name is undefined in the omission. At (3) the ordinary remaining group has only mixing guards and its fixed total. The first new even $X$ allows either orientation of any surviving old pair, including a pair using one of $A_5,A_6$. The next new even $Y$ allows either $X$ parity. No old meeting is lost at either double. Redeeming the separate opposite pair loses no meeting of two surviving names. Together with the empty-exception argument, a zero mark has no previous child to carry its ancestry and can acquire none in any continuation.

## The common next payment

The first seed payment leaves mixed sixes $Q,Z$ of odd joint parity. Prepare once the first eight rows and the original ninth payment $(S_1,I_4)$, which forces $b=1$. Reserve its $C=P$ and continue on $D_0=D$. Apply the 21 rows above $k$ times to the same continuing daughter, retaining $C_i$ and continuing on $D_i$ irrespective of every bit. The complete named present is the same at each completed stage. Exactly one of $P,Z,C_1,\ldots,C_k,D_k$ is odd, and every choice of that odd position occurs with freely mixed terminal groups at these parities. For an alternate opening, a single double on a separately released mixed-even six gives a mixed six and mixed four of odd joint parity; use the four as $Z$. [Physical seed opening and alternate opening](../../REMEMBER-CAUSES-20261213-001/merge/proof.md#the-opening-and-the-private-table-at-a-high)

Pay $f=(P_1,Z_1)$ and watch $(C_{k,1},D_{k,1})$. Before payment the unique odd position can move between the watched groups. In the two backward orientations of $f$, the $P,Z$ parities both flip. Thus the odd position must be on one of $P,Z$, forcing all the others even, and the watched pair is lost. Withhold a bit-one $e_i$. Let the original odd position move between $P,Z$; this gives even entrance to $D_0$. Pass even to stage $i$ where its additional $b_i=0$ allows exactly one odd daughter. Pass that odd position through the continuing daughter of later paid stages, and let it switch between $C_k,D_k$ at the end. Thus all four combinations of the two flips have one common exterior. Untested tails can be mixed with even parity, so that the tested pair letters are opposite in each flip. Restored $x,y$ and the common private letters can be chosen as above. This verifies the actual refusal and the matched positive omission immediately before and after $f$. For zero, the [full-table certificate](update.md) excludes this and every other possible target. All actual $H_i$ remain wholly untouched.

The space of answers to the $k$ individually specified questions therefore requires at least $k$ extra bits in the worst case, even given the complete present, the marks, their original source watches, the intact receipt identities, and the proposed next birth. The cut has $48+84k$ available names. The bits also encode the answer to whether **any** future direct successor is possible for each mark. Other, unmarked preparatory births may have descendants of their own. The physical law does not select the displayed continuation. Interchanging $J,K$ at the actual marked payment carries each of the two three-row prefixes to the other and fixes every other fresh slot. After the common selector the named relations coincide. The $2^k$ specified tapes consequently have equal probability conditional on their set under either drawing rule. At $k=1$ the probability of a first direct child on the next actual draw is zero on one tape and $4471/24794$ (eligible first names) or $339/2126$ (uniform legal pairs) on the other. Those fractions come from the [complete physical next-menu check](check.md). They do not establish indefinite succession under free growth.
