# Replacing every earlier name

**Claim.** There is one schedule of roles for the [two-output rule](../carry/archive.md), under the unchanged eight-name law, that admits every sequence of the two decisions. Every name is eventually spent. At successive finite stages every indexed decision is still readable and can be used again on fresh descendants. The exact joint permission formula survives. In each decision, V and W are made before any private survivor is used.

**Comparison.** Literally identical later pairs can never spend *all* survivors after two different disjoint choices. A name spent on one side is already absent there. Keep that strict comparison separately. For spending, fix a bijection of the private survivors, fixing every common name, before continuing. Match the two decision outputs by position and all subsequent outputs by producing pair and position. This is the only relaxation. We do not supply private settings or an earlier answer to any subsequent permission test.

## Spending after either decision

Use the notation and equations (1) and (2) of the [record proof](../carry/archive.md). All words below are missing words. Fix an entrance exterior and parity $q$, with all mixed entrance words of this parity. The decision output is $D$. After the two common writes producing $V,W$, perform these thirteen births.

1. Double the two remaining $K$ names, matching $K_5$ after $X$ with $K_4$ after $Y$ and fixing $K_6$.
2. Pair $G_4$ with the other private survivor, $M_1$ after $X$ or $G_1$ after $Y$. Call this new six $T$.
3. Pair the surviving $H_6$ with $M_2$.
4. Take the consecutive disjoint pairs within each of $L_{3:6}, M_{3:6}, N, D$, producing two, two, three and three sixes.

Thus the 21 births including the eight in the decision replace the six input names by fifteen disjoint sixes, among them $V,W$. Both trials in the original competition were legal singly and excluded one another before the replacement. The doubling in step 1 replaces a required opposite pair by a new independent mixed-even six. No other output of the replacement is assumed independent.

**Exactness.** Later writes away from $V,W$ can only remove sectors of these untouched outputs. We prove that they remove none. For a mixed group of $2s$ places, $s\ge2$, consumed in disjoint pairs, the new parities must sum modulo two to the former parity plus $s$, and they cannot all be one. This condition suffices because one opposite pair protects mixing under all backward orientations. Both old parities have completions, using zero or one odd outputs. This applies when the old group enters the other conditions only by parity. In particular one may still fit the parity of $D$ at the end.

* After $X$, the surviving $K$ pair is opposite and $w=0,\ v\le q$. After the doubles producing $V,W$ there is no further restriction on the single letters $G_4,H_6$ except the total parity. In the case $q=1$, a possibly constant $G$ in a backward orientation already has its permitted $h=0$. The two new crosses preserve the total and require the final four $M$ letters to be mixed. That requirement suffices in every orientation. The remaining mixed groups can fit the total by adjusting $D$.
* After $Y$, let $\gamma=G_1+G_4$. For each permitted $vw\le q$ take $h=w,\ \gamma=q+v+w$ in the old equations. The double producing $T$ just fixes $p(T)=1+\gamma$. Both orientations preserve $\gamma$. The cross involving $H_6,M_2$ preserves $h$ because both letters are among the $H$ descendants. Mixed $M_{3:6}$ protects the entire old five. The parity of $D$ can still fit $h$. The final doubles are therefore possible at every admitted $v,w$.

All mixed words of $V,W$ in one supported sector extend together at one exterior for that sector. Thus even when steps 1–4 are performed in every round, the continuing six is even-only exactly when all decisions so far were $X$, and the individual records and joint tests obey (3) and (4) of the record proof. At an earlier $X$ in an all-$X$ string, changing only that decision changes the final joint answer on the continuing six. The role schedule stays fixed. The collective test of (4) also makes every $Y$ record necessary to its particular refusal. These dependencies are stronger than merely recovering a mark from its unused inputs.

## Spending while reading

Refresh an intact record as in the [three-double test](../renewal/proof.md). Take just one of the two proposals after checking their joint permission. Keep the untouched six on which the new parity is $d'\le d$. The other groups are two mixed fives and a mixed six subject only to their total parity at fixed $d,d'$. Spend the two fives by two doubles in each and a cross between their two last letters. Require at least one even output among the two doubles in each five. These opposite input pairs keep the fives mixed in every orientation, and the cross output can fit either old combined parity. This suffices to retain every $d'\le d$. The remaining mixed six can itself be spent by three doubles. This proves that the replacement of a record with spending has exactly the same effect on the recorded parities as the ordinary refresh. The permitted set is downward closed and equality $d'=d$ always extends, so it is unchanged after eliminating the previous value.

## A single infinite order

The six opening births of the [physical controls](../combination/replay.py) leave an opposite pair, four mixed sixes of fixed combined parity and the independent even six. Spend the opposite pair once. From then on, at step $n$ of this prescription:

* use the current continuing six for a decision and replacement as above,
* refresh each record already present at the beginning of the step, including the spending of the fives,
* replace each other six present at the beginning by three doubles.

Use disjoint groups in a fixed order of their production and defer newly idle sixes to the next step. Every idle six now enters other restrictions only by parity and mixing. The double calculation extends both parities of each at once, even when those parities are related. The number of births in each step is finite. At its end all names present at its beginning are spent. Intermediate names are spent in this or the next step. Each record is read and renewed infinitely often, and at each decision both options are available regardless of the earlier decisions. This constructs one infinite order for any fixed infinite binary sequence by compatible prefixes. It does not take a limit of finite examples or assert a native infinite knot. The schedule spends increasing resources. It asserts no probability, efficiency, uniquely selected order or necessity in every legal history.

## The shorter fork as a separate control

In the [two-preparation comparison](../carry/proof.md), after $U,V,W$ match the two private survivors $g_2,j_1$ to $g_1,h_1$. Spend the opposite $g$ pair. Pair the second private survivor with $j_6$ producing $L$ and double $h_4,h_5$ producing $P$. Spend the decision six by three doubles producing $D_1,D_2,D_3$. Now every name of the original part present at the fork has been spent. Independent spares may also be spent as above.

With lower-case letters the corresponding parities, the exact remaining conditions besides mixing and the even six from the $g$ pair are
\[
 u+v+w+l+p+d_1+d_2+d_3=0,\qquad wp=0,\qquad d_1d_2d_3=0,
 \qquad
 \begin{cases}uvl=0& (X),\\uv=0& (Y).\end{cases}
\]
On $X$ the $J$ six goes to three disjoint pairs and the $H$ four to two. On $Y$ the two mixed fives each require an opposite internal pair because the last letter in each is crossed. Their combined parity is preserved with the offset of five writes. The two cases spend eight pairs on the three groups of even total, giving the displayed total. At $l=p=d_i=0$ the possible triples $(u,v,w)$ are $000,110,101,011$ after $X$ and all but $110$ after $Y$. The two fresh proposals of the shorter fork still work individually on both sides, but their independent flips are jointly possible only on $X$. This uses a single identical exterior of the proposed inputs and also proves global refusal on $Y$.
