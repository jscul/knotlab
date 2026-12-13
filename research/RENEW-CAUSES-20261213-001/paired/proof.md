# What remains after using a prepared triple

**Standard statement.** In the paired-four preparation with $r\ge2$ pairings there are exactly $54r^2+51r$ possible next payments with a surviving meeting restored by withholding the tip cross $G$. This is a fraction tending to $3/4$ of the $\binom{12r+16}{2}$ pairs in the main menu. After a sequence of the previously displayed payments, the intervals they span give the exact remaining count. Over unrestricted subsequent work the expected number of realized losses restored on a survivor of one of the original triples is $\Theta(\log r)$ under uniform first names. A displayed new cause $e$ has zero such opportunities immediately. Its first possible successor requires at least three payments involving its own affected names. A physical continuation can nevertheless rebuild the whole preparation at a new loss requiring $e$. [All waits](wait.md) · [The new cause and the return](successor.md)

**Nearest known result.** The earlier construction certified $18\binom r2$ payments at the first cut and an increase in expected active size from keeping two causes briefly. Its count did not require the alternative to produce another restoration. Here payments, available pairs and actual losses on the continuing history are counted separately. [Two live causes](../../REMEMBER-CAUSES-20261213-001/union/two_live.md)

## The full next menu

Write $p$ for parity and $M$ for the presence of both letters. The even entrance has original pair $P$, successive fours $R_1,\ldots,R_{2r}$, tip $A$ and other six $B$. On withholding $G$ the two original sixes are mixed. The effective suffix bits and root condition are

$$
a_i=(2r-i)+p(A)+\sum_{l>i}p(R_l),\qquad
p(P)=a_0+p(B),\qquad (a_0,p(B))\ne(1,1).
$$

Each $R_i$ must be mixed or satisfy $a_i=0$. These equations on bits describe the whole entrance. The actual tip cross uses one $A$ and one $B$ letter and issues $D$. It puts $P$ aside opposite and requires every $R_i$, both remaining fives and $D$ mixed at a fixed combined parity. The preparation pays one letter of each $R_{2l-1},R_{2l}$ together to make $Z_l$. The main part now has $2r$ mandatory mixed triples, $r$ mixed sixes $Z_l$, two mixed fives and the mixed six $D$, with one total on $12r+16$ names. Each payment replaces its two old letters by both possible orientations at sum one plus the new six's parity and requires the six mixed. [Named entrance section](../../REBUILD-SPLITS-20261213-001/short/wide.md#one-terminal-before-the-cross) · [Two-completion rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

Call a payment of the previously displayed kind $(k,j)$ when it takes a surviving letter of $R_{2j}$ with one in $Z_k$, $k<j$. Consider any list of $t$ such payments with distinct target triples and distinct previously untouched $Z$'s. The positions $j$ need not increase. The list describes actual physical payments whether or not each gave a restoration. Within the main part this list is consecutive. Work confined to other independent parts can be retained when they are kept in their common actual sections. In particular the opposite pair $P$ can be serviced in its opposite sector on the omitted tape. Outside work is unrestricted in the separate [upper bound](wait.md).

Each of the $t$ payments sets its surviving $R_{2j}$ pair opposite, shortens the used $Z_k$ to an ordinary five, and gives a new ordinary six. Thus the continuing part still has separately mixed groups and one total. Its size is $c=12r+16+2t$. Put

$$
 I=\{1,\ldots,2r\}\setminus\bigcup_{(k,j)\ {\rm paid}}[2k,2j],\qquad n=|I|.
$$

The exact next payments with a loss restored by omitting $G$ are the crosses from a triple $R_i$, $i\in I$, to any different group except $D$. Their count is

$$
                    3n(c-9)-9\binom n2.                         \tag{1}
$$

To verify the interval test, consider a still unspent triple $R_i$ being shortened a second time, leaving two old survivors. If these can agree after withholding $G$, both previously exposed letters at $R_i$ have a backward orientation setting them equal to those two. This gives a constant original four, which requires $a_i=0$. Hold the two exposed values so chosen. In computing $a_i$, every initial $Z_k$ pairing other than the one producing a letter from $R_i$ has both inputs on the same side of $i$. A change of one $Z_k$ letter passes through to that side's parity. For the initial pairing using $R_i$, its $R_i$ letter is fixed and the change passes through the other input. In particular $Z_k$ is on the suffix side for $i\le 2k-1$, and on the preceding side for $i\ge 2k$. A previous payment $(k,j)$ on a triple different from the target therefore has inputs on opposite sides exactly for $2k\le i<2j$. Its two old orientations toggle $a_i$ while the two $R_i$ values stay fixed. Both orientations must lift, so the constant four is impossible. The target $i=2j$ itself was spent. This proves the necessity, independently of the new partner.

For sufficiency fix $i\in I$, any proposed outside partner other than $D$, and a surviving $R_i$ letter to watch with a surviving $B$ letter. Give the other original shortened groups mixed tails, opposite when only two survivors remain. Keep all untested sixes and their tails mixed, including the residual tip and $B$. The two $R_i$ survivors can both be zero in the first watched word. In its only possible constant completion the two exposed $R_i$ letters are zero. This fixes their partners through the two receipts, also when the second payment uses a name from the first receipt. Every other freely chosen backward orientation changes two old places on the same side of the suffix, by the interval test. Consequently $a_i$ has a single value at all constant completions. Set it to zero by choosing the tip parity. Even if the proposed partner comes from the tip, other unspent tip letters can accomplish this while keeping the tip mixed. Choose $P$ opposite and fit the original total with the available $B$ letters. The root guard follows since $a_0,p(B)$ are opposite. Flipping the watched $R_i$ and $B$ letters now preserves the total and the second watched word has opposite $R_i$ survivors. Its original four is always mixed. These two words use the same exterior. The watch was possible in the actual menu before the payment and is refused once that pair separates. If previously separated pairs have been served, their full actual opposite sectors used here preserve that service.

To check exhaustiveness, a cross between groups of size at least four leaves all their old survivors in the common menu. A double within any one mixed group also preserves every old meeting on survivors. Choose its new six even so the old pair is opposite in both orientations and its surviving list has no mixing condition. This permits every old two-letter flip at the required total. A double in a triple can put a *new* mixed-even six aside, while all surviving old names can still meet. A cross involving one or two triples can therefore lose old meetings only on their surviving pairs. If every such triple failed the interval test, each of these pairs is also necessarily opposite on the omitted tape. Uses of $D$ make that comparison undefined. Work inside the previously separated $R$ pairs cannot give an additional next loss on old survivors: a two-name payment consumes them both. More generally their full opposite sectors carry all retained outside service in the positive comparisons above. Equation (1) concerns the next offers in the specified continuing menu.

At $t=0$, substituting $n=2r$ in (1) gives $54r^2+51r$. At $t=1$, conditional on a uniformly chosen displayed $(k,j)$, the surviving triple count is $2(r-j+k)-1$. For $u=r-j+k=1,\ldots,r-1$ there are $u$ such placements. Averaging (1) yields $39r^2+3r-63$. If only the original displayed kind is counted, the number of available index pairs after this payment is

$$
 \binom{k-1}{2}+\binom{r-1}{2}-\binom{j-1}{2}.
$$

Its mean is $(r-2)^2/3$, with 18 physical choices per index pair. By choosing successive $(1,2),(2,3),\ldots,(r-1,r)$ one history realizes $r-1$ distinct restorations from $G$. None needs one of the other displayed payments: each acts on a different source six and a different triple. A first payment $(1,r)$ leaves no further payment of the original displayed kind with a fresh earlier $Z$. A different next $G$ restoration, for example one on $R_1$, can still occur.

In the physical $r=2$ replay the main counts are $318/780$ before $(1,2)$ and $99/861$ after it, in agreement with (1). The sole surviving original triple is $R_1$. Excluding the six names just issued leaves $99-18=81$ opportunities for $G$. No next payment changes a surviving meeting by omitting the new cause $e$. The denominators here count pairs within the main menu. [Physical results](../replay/results.json)
