# Referee check of spending every name

I uphold the spending construction, including the five-name remainders, the original spare component and the shorter control. The preserved quantity is the exact joint support of the designated parity choices. The number of fillings of a supported choice can change. The prescribed comparison fixes every genuinely common survivor and explicitly matches the private survivors and the two different decision outputs. [Spending proof](../spending/proof.md) · [Joint support before spending](../carry/archive.md)

## Checking all thirteen additional writes together

Fix an entrance parity $q$. Write $v,w$ for the two retained parities. In the notation of the construction, let $P$ denote $M_1$ after $X$ and $G_1$ after $Y$, and put

$$\alpha=P+G_4,\qquad \beta=H_6+M_2.$$

Write $\ell,m',n,d$ for the parities on $L_{3:6},M_{3:6},N,D$, with $D$ the decision output. These are old bits and old sums. A new output has parity one plus the old input sum. All displayed sums are modulo two.

* On $X$, the two free orientations at the decision require its remaining two $K$ bits to be opposite and $R=H_{4:6}$ to be mixed. After making $V,W$, the remaining conditions on their parities are $w=0,\ v\le q$. The total on the other groups reduces to
  $$\alpha+\beta+\ell+m'+n+d=q+1+w+v.$$
  Here $p(R)=1+w+H_6$, since $H_4,H_5$ made $W$. The two designated crosses preserve precisely the sums $\alpha,\beta$.
* On $Y$, the remaining $K$ pair is again opposite. The earlier $H$ parity satisfies
  $$h=1+w+\beta+\ell+m'+n+d,\qquad \alpha=q+v+h.$$
  The additional conditions are $w\le h$ and either $q=1$, $v=0$ or $\alpha=1$. For each $vw\le q$, choose $h=w$. The specified $\alpha$ then works, including $q=0,v=1,w=0$, which needs the two residual $G$ letters to be opposite. Both orientations of the $H_6,M_2$ cross preserve $h$.

Spend the remaining $K$ pair with old sum one, giving a mixed-even six. Protect mixing in each of $L_{3:6},M_{3:6},N,D$ by giving one of its old pairs sum one. A different pair in the group can fit either required total parity. Keeping $M_{3:6}$ mixed protects the larger $M$ remainder regardless of the orientations of either cross. In each displayed equation one can take $\beta,\ell,m',n$ arbitrarily, choose the indicated $\alpha$ on $Y$, and fit $d$. Thus every required combination of old orientations at the thirteen disjoint input pairs is available at one setting of the new names for each sector. Every mixed $V,W$ word pair of that sector extends at the same setting. Conversely, undoing births disjoint from $V,W$ gives an old word of that same sector. This proves equality of supports and legality of every prefix. Including the eight initial writes, $6+4\cdot21=90$ available names agree with the fifteen sixes in the proof.

## Refreshing two five-name remainders

Let $d_0$ be the old record parity, and perform the triple double and the first of the two proposed crosses. Let $c$ be the parity of the untouched six, $e$ that of the cross output, and $a,b$ the parities of the two mixed fives. Before spending these fives the exact conditions besides mixing are

$$c\le d_0,\qquad a+b+e+c=d_0.$$

They follow by adding the input sum $1+e$ back to the two five-name remainders in the three-group equation. If $c=1$, both orientations of that cross can avoid the excluded all-odd triple only when the original record was odd. Reversing the choice of cross exchanges the roles of the two outside groups.

Give both doubles on each five old sum one. This keeps each old five mixed in every orientation and leaves its parity equal to its last bit. Cross the two last bits with sum $d_0+e+c$. Both orientations then preserve the displayed equation. Choose $e$ using any mixed word of that parity, or spend its six by three doubles with one opposite old pair protecting its mixing. These fixed operations work for all $c\le d_0$. On a joint relation closed under lowering each record parity, substitution and elimination of $d_0$ preserve the projected support, since $c=d_0$ is always available.

## The common order and what it requires

After the six opening births the outside consists of a mixed pair and four intact mixed sixes of fixed joint parity. Spending the pair produces another mixed-even six. Each of the four outside sixes can be processed while the others are held fixed. More generally, an idle six occurring only by its mixing and parity can be spent by three disjoint doubles at either supported parity. Give one old pair opposite letters, and fit the other pair sums. For any prescribed joint sector of all other retained sixes, the chosen output words depend only on the old parity. For many idle sixes choose one formerly attained joint parity vector for them all. At its fixed parities the doubles in each group can be filled independently, preserving the mixed slices on all retained groups. The fresh outputs can be processed by the same rule when their turn comes.

At each stage decide on the continuing six, refresh every record present at the start, and process every other six present at the start. Newly idle sixes wait until the next stage. There are finitely many births at every finite stage. All names present at its start are spent by its end, and each new record is refreshed in every subsequent stage. This gives one infinite legal history for each prescribed sequence, with the same remaining role schedule. Increasing numbers of births per stage do not affect the eventual spending of a specified name. The private pairing and the matching of the two decision outputs by position are supplied comparisons. Withholding the decision while performing literally all of this later spending would attempt to use names with different availability or a decision output that had never been made.

There is a specific failure under another legal spending choice. Replace the registered $H_6,M_2$ write and $G_4,P$ write by taking $H_6,P$ first. On $Y$, flipping both inputs toggles $h$ and $\alpha=G_1+G_4$. Thus both old orientations force $w=0$ and $v\le q$. Those conditions suffice, since their two extra restrictions disappear and the new input sum can fit the total. On $X$ the matched pair $H_6,M_1$ also admits exactly $w=0,\ v\le q$, protecting $M_{2:6}$ by mixing. This one alternative write can erase the distinction on the two designated outputs even when both histories continue. It gives no equality assertion about other names or pair counts.

On an all-$X$ history, changing any one historical decision to $Y$ changes the final continuing readout under the registered schedule. In a fixed history the collective refusal involving all the $Y$ records and the continuing six also needs every designated terminal test. Changing one of those original $Y$ decisions to $X$ is a different intervention. Its recorded pair of proposed tests would already be refused on that individual record.

## Shorter control

In the two-preparation construction, after the common $U,V,W$ writes, map $G_2,J_1$ on $X$ to $G_1,H_1$ on $Y$, fixing common survivors. The $G$ pair is opposite in each history. Pair the second private survivor with $J_6$ giving $L$, double $H_4,H_5$ giving $P$, and exhaust the decision six into $D_1,D_2,D_3$. On $X$, all three pairs in the $J$ six could make it constant only if $u=v=l=1$. The two pairs in the $H$ four likewise exclude $w=p=1$. On $Y$ the $J$ five needs $uv=0$, and the $H$ five needs $wp=0$. In each five a single opposite pair is sufficient regardless of the orientation of the cross using the final letter. Both histories exclude $d_1=d_2=d_3=1$. The eight input sums across the mixed $H,J,D$ groups of even total give the parity equation

$$u+v+w+l+p+d_1+d_2+d_3=0.$$

Set $l=p=d_1=d_2=d_3=0$. The even triples on $u,v,w$ are all possible on $X$, while $Y$ loses 110, globally forbidden there. Two fresh readout flips can still be used jointly precisely on $X$. For a literal identical-pair schedule the common survivor $G_3$ is trapped with a different private partner in each history. The matched spending above genuinely uses the declared relaxation. [Shorter construction](../carry/proof.md)
