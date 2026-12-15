# How many private choices can one free draw depend on?

Fix a positive number $h$ of unrestricted draws. For each of the following rows there are reachable preparations with a common complete menu and equally many names in every setting. Each intervention acts inside a different issued six. All combinations of the interventions are legal. No intervention varies the number of preparation births.

| Event on the specified draw | Number $k$ of private choices with a nonzero joint effect | Sign |
|---|---:|---:|
| Two old survivors lose a possible meeting, $E_h$ | $2h$ | negative |
| This happens while spending one name of the preceding six with an older name, $U_h$ | $2h-1$ | positive |
| This use passes the older replacement test below, $B_h$ | $2h-2$ | positive |

Use $h\ge2$ in the last two rows. These are sharp counts **in the preparations below**. They are attained on separate families. The contrasts are taken on the original probability scale. For a function $f$ on the $2^k$ settings write

$$
 \Delta f=\sum_x(-1)^{k-\sum x_i}f(x).
$$

Every term missing even one input cancels. Thus $\Delta f\ne0$ requires each input to matter at some setting of the others, and precludes even a sum of terms each using at most $k-1$ inputs. One common count can nevertheless describe a symmetric family. This is a statement about changes to probabilities. It gives no lower bound on how many bits the process remembers or how hard it is to predict.

## Starting histories

Use the [two-orientation rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md) for missing words. Write $M$ for containing both letters and $p$ for sum modulo two. A double spends two names of one mixed group. A cross spends one each from two groups. A seed payment leaves two ordinary mixed sixes subject only to a common parity. Cross two such sixes three times using distinct original names. They leave two mixed triples and three new ordinary sixes at the common parity prescribed by the history. Indeed the two orientations require each shortened group to remain mixed. Repeating this operation $l-2$ times supplies $l$ ordinary sixes and $2(l-2)$ mixed triples, for any $l\ge 2$. The other mixed names can always fit the total. All births have positive probability.

For the first two rows take $l=k$. For the third use $l=k+1$ and leave one six $F$ untouched as the older comparison. In each of the $k$ private sixes do exactly the [four local births](../series/proof.md), choosing the fourth partner independently. Here independent means disjoint preparations legal in any interleaving, with all settings available. We supply these interventions. We assume no independent random distribution on the settings. The principal part has all $N=m=8+4[1+3(l-2)+4k]$ names. Its missing words have a fixed total parity. Each outside group must mix. Each private set comprises three old names $R_i$ and 19 more $V_i$ with condition

$$
 \big(M(R_i)\ \text{or}\ p(R_i+V_i)=1\big)
 \prod_{G\text{ in }V_i}M(G).
$$

The group sizes in $V_i$ are $(4,4,5,6)$ at zero and $(3,5,5,6)$ at one. Match the two possible fourth partners by transposing them. The $R_i$ are held fixed. Thus a switch adds three names in triples and removes two fours. The groups all belong to one part, using mixed $R_i$ to witness changes and another group to adjust the total. In this construction $E_1$ at $k=2$ has two private groups with no outside triples. Mixed names within the two groups still supply the adjustable letters.

The weight of a prescribed preparation can be included explicitly. At birth number $j+1$ there are $8+4j$ names and the required pair's part has size $s_j$. Multiply $2/[(8+4j)(s_j-1)]$ over the preparation. In the private construction the sixes stay in the common part, including the temporary four left by each first double. Each displayed setting therefore has strictly positive entrance probability. The theorems condition on entry. They give no uniform lower bound on entry.

## Why unused inputs cancel

For any unspent $V_i$ the full missing predicate has the form

$$
 \prod_{G\text{ in }V_i}M(G)\cdot H(p(V_i),\ \text{all exterior letters}).
$$

This remains true even if earlier draws spent some of $R_i$. Apply the two-orientation update on exterior names to obtain the new $H$ in both settings. The mixed groups have size at least three. They realize each parity, and any specified letter can change by itself across the two parities with its companions mixed. For any two specified names there are words at either prescribed total differing on just them. In the same group give them opposite letters and exchange them. In distinct groups make the other letters of both groups mixed. Other groups fit the sum. These witnesses cover all tests of whether two missing words can differ on the specified pair.

Consequently every exterior pair has the same answer in the two settings, every interior pair can meet, and an exterior name has exactly the same partners inside under the matching. This remains true after every exterior payment, including one that separates the whole unspent set from other names. The sizes, weights and old-survivor tests therefore transport. The older comparison below is exterior whenever the actual tape misses $V_i$. Match each such tape to the one toggling its first missed input. Its contribution to the full difference cancels exactly. This is a cancellation in a sum over **all** draws. No draw is suppressed. The [complete-menu result](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md) gives the weights we use, including on newly detached parts.

## Calculating the first two rows

There are at most $2h$ payers, or $2h-1$ available for touching the original $V_i$ when one is from the preceding birth. At equality each contributing earlier draw is a cross of two previously untouched private sets. It forces both $R_i$ to mix, because the two orientations change the local total on each side. Each triple hit releases one opposite pair. A shortened four or larger group retains both parities and all the usual flip witnesses. The new six is ordinary. All continuing groups therefore share one total with the other, untouched private groups. This proves the step for the next cross as well.

Let $d=h-1$ and write $b_1,\ldots,b_{2d}$ for the indicators of hitting a triple on each earlier payer. Write $S_j=\sum_{i\le j} b_i$. The served part before draw $t+1$ has size $m+4t-2S_{2t}$ for $0\le t\le d$. Write

$$
 D_{h,d}(m)=
 \sum_{b\in\{0,1\}^{2d}}(-1)^{2d-S_{2d}}
 \prod_{t=0}^{h-1}\frac1{m+4t-1-2S_{2\min(t,d)}} ,
 \qquad
 C_h(N)=\prod_{t=0}^{h-1}\frac{2}{N+4t}.
$$

These factors include the chance of service in competition with all released parts. Every earlier private payer changes counts by $+3$ on hits and $-3$ on misses. The final ordinary event is an OR of two triple hits, giving $-3^2$. The final use event requires a triple hit with any of six new names, giving $+18$. Assign distinct private sets to the chronological positions and divide by two for each unordered cross. The answers are

$$
 \Delta P(E_h)=-9\,\frac{k!}{2^h}3^{2d} C_h(N)D_{h,d}(m),
 \qquad
 \Delta P(U_h)=18\,\frac{k!}{2^{h-1}}3^{2d}C_h(N)D_{h,d}(m)
$$

at their respective $k$. To see strict positivity of $D$, write each reciprocal as $\int_0^1 x_t^{m+4t-2-2S_{2\min(t,d)}}\,dx_t$. A hit in position $i$ multiplies the integrand by the product of $x_t^{-2}$ over subsequent denominators seeing it. Taking the difference introduces that product minus one. Every position affects at least the last denominator and each factor is strictly positive in the interior. All exponent choices are integrable since the smallest continuing size exceeds one. The empty set of hits gives a positive product as well.

The sign need not reflect something unique about the last output. In every maximal term for $U_h$ an untouched ordinary six could do the very same work. This motivates the stricter test.

## The old replacement has to fail

Measure $B_h$ as [specified before the comparison](../instrument.md). The penultimate birth keeps its part together. The last birth uses one member of its new six $W$ with an older $z$, and separates old survivors. Replacing just that new payer by one member of the untouched older six $F$, against exactly $z$, is legal and leaves the serving part's old survivors together. Every draw that already spent $F$, even at the last birth, scores zero. The process has no instruction to spare it. This is a comparison to an ordinary older six and does not test every older name.

At $2h-1$ different private sets the new six and $F$ are interchangeable, giving zero. Now let $k=2h-2$. Among the $2h-1$ older payer positions only one can do anything other than meet a previously untouched $V_i$. At least one such $V_i$ must be used at the penultimate draw.

Here is why the extra position is needed there. If that draw touches a completely untouched private set through a $V_i$ name and its other payer lies outside the set, the new $W$ enters only as an ordinary mixed group at the common sum, on the same footing as $F$. In the two orientations the shortened group must mix and the $R_i$ must mix. Having imposed these conditions, both old values there are available, so the outside payer is tested with both orientations whatever the parity of $W$. To see the symmetry even after other earlier payments, keep the **combined** parity of $F$ and this entire untouched set in the exterior predicate. This form survives all such payments. The update substitutes the combined parity of the shortened set, $F$ and $W$, up to the prescribed parity shift. It cannot distinguish $W$ and $F$. This rules out a replacement gap. If the extra position was spent earlier, the penultimate payment touches two new $V_i$ sets. At most one has had any $R_i$ disturbed, leaving the other completely untouched. The same argument applies.

Thus the first $d=h-2$ draws are exactly the crosses already counted. The penultimate draw is inside one new private set, touching its $V_i$. The last older payer $z$ is in the last untouched $V_j$. There is still a common part. A triple hit at $z$ would also split with $F$, so $z$ must come from a larger group. This condition has change $-3$. All the following cases use both orientations, with spare groups to fit parity.

* **Two names of one group in $V_i$.** With $Q$ its remainder, the update adds $M(Q)$ or $p(W)=0$, together with $M(W)$. The local three-name condition retains its form with shifted parity. For a triple the new six would be separate at once. For a four, both parities of $Q$ are available before the final draw. Crossing $W$ outside requires $M(Q)$, so the two old names of $Q$ must be opposite and separate from the rest. It also forces $M(R_i)$. With $F$ instead, $Q$ remains attached. For a five or six, forcing a mixed remainder of at least three leaves every name together.
* **Different groups of $V_i$.** Shortening a triple divides immediately. Otherwise $W$ still enters the local parity, but crossing it outside merely forces $M(R_i)$ on three names. They stay together with all the other names.
* **An $R_i$ name and a $V_i$ name.** A triple shortened in $V_i$ again divides immediately. Otherwise the new requirement on the remaining two $R'$ and the shortened $V'$ is $M(R')$ or $p(R'+V'+W)=0$. Indeed if $R'$ is constant, one orientation restores a constant old $R_i$, and the old local total was required to be odd. The birth flips the total. The two old names can still meet all the others. Crossing $W$ outside now forces $M(R')$ and detaches the opposite pair. Using $F$ leaves the local condition intact.

In these checks a mixed pair has fixed parity and cannot exchange a letter with the rest. When a two-letter remainder still has its alternative in the local condition it can meet the rest. For $Q$ choose $W$ even, keep $R_i$ mixed and change one $Q$. For $R'$ start at a constant word with the required sum and change one letter to mix it. Outside names can be adjusted using untouched mixed groups. To check other names choose the vulnerable pair already opposite, and use mixed remainders elsewhere. Thus these are actual changes of permission. No survivor is inferred from the number of parts alone.

The two settings supply $2\binom42+3\cdot19=69$ and $0+3\cdot16=48$ successful penultimate pairs. Their change is $-21$. There are six choices from $W$. With $k=2h-2$, $d=h-2$ the contrast is therefore

$$
 \Delta P(B_h)=378\,\frac{k!}{2^d}3^{2d} C_h(N) D_{h,d}(m)>0,
 \qquad 378=(-21)\cdot 6\cdot(-3).
$$

The penultimate draw adds four names in the serving part with no detachment, which accounts for the repeated hit count at the last denominator. One can also change how $W$ arose. For a double in the four, keep one payer and cross it with a name in the final private set’s untouched group of six. In this illustration take $z$ from another group of that set of size at least four. The shortened four leaves a triple. Both private guards are discharged, the new six is ordinary and the corresponding next draw causes no split. Both penultimate menus stay whole. This extra illustration is conditional. The displayed contrast uses the full replacement test.

## A different preparation

In an ordinary version use $l=2k+1$ for $B_h$. Keep the extra six $F$. Give each choice two independent sixes $G,H$ and a distinct outside triple $T$ from the $2(l-2)$ available. Pay $G$ against $H$ twice leaving two fours and issuing $C,D$. Pay one $T$ name against the four in $G$ at one or a different $T$ name against $C$ at zero. Both payments release a two-name opposite pair, so taking one prevents taking the other. Swapping the two possible $T$ payers and the two possible partners identifies the survivors. The private groups remaining in the common part have sizes $(3,4,6,6,6)$ or $(4,4,5,6,6)$. The active part has $m=N-2k$ names where $N=8+4[1+3(l-2)+3k]$. There are no local three-name conditions. The same cancellation applies, including payments of the detached pairs. The double in a four is now the sole source of the gap. Replace $378$ by $(-6)\cdot6\cdot(-3)=108$ in the formula. This version needs the ordinary groups to be prepared together. The first construction does all four private births within each issued six.

## Scope

Probability is taken over unrestricted **later** draws. The supplied histories, intervention settings, observation number, test and older comparison are fixed by us. The first $h-2$ crosses in the proof are identified by exact cancellation after summing the probabilities. They are never specified to the drawing law. Effects at a larger horizon can arise because the count of legal partners changes after a split. In particular the early private choices affect the denominator of later chances. A nonzero contribution of all $k$ choices on the probability scale does not require all $k$ to determine a single fixed named meeting. Interchanging equal-role contributions actually preserves the statistic. A [separation into independent parts](independent.md) would preclude this particular interaction.

We have a family for **each finite** $h$. It uses different starting histories of increasing size, including an observed older group for the strongest comparison. The proof does not show an effect bounded away from zero, creation of fresh private preparations at any given rate, or a succession of indispensable causes surviving from one fixed birth.

## Physical checks of the formulas

[Independent review](../review/audit.md) · [Second-draw census](census.py) · [Exact results](results.json) · [Third-draw check](third.py) · [Third-draw terms](third.json)

The separate physical issue calculation checks all settings of the two-, three- and four-contribution preparations. A chronological list of private moves gives each local group a distinct role. Permute letters within a role and permute whole private sets of identical settings. After the first payment distinguish every set it touched, preserving the issuing groups of the other members. These permutations fix every preceding free draw, preserve the full current predicate and hence preserve the update. Multiply by the number of represented physical pairs. An independent reconstruction from all written knots checks each prepared menu and every first successor. The code checks total weight one for both draws and uses score zero when the comparison is unavailable.

| Event | Contributions | Names | Direct difference and formula |
|---|---:|---:|---:|
| Second separation test at draw two, without requiring a first split | 4 | 100 | −6/409097975 |
| Separation using the preceding six | 3 | 72 | 18/174796675 |
| Older substitution, private groups | 2 | 56 | 9/32450 |
| Older substitution, ordinary groups | 2 | 72 | 3/90383 |

The 56-name calculation is also checked against the [projected physical relation](../series/reserve.json). At one more draw, the 112-name calculation uses only unused-input cancellation and the declared observation before evaluating actual and substitute payments. It permits all ways through a penultimate draw, including previously used private sets and an older name from the first draw. It makes 60,580 final comparisons by group, counting a failed prerequisite as zero. The masses in the file omit terms which cancel from the difference. They are **not** estimates of the total probability of the event. The fourth difference agrees exactly with $9/34700857555$. At four draws the formula gives about $3.71$ times $10^{-16}$ for the six-input difference. This last number is a formula evaluation only.

Run from this directory with Python 3. Use the argument pilot on either script for the timed prefix. Four first classes per check took 0.07 seconds in total. The second-draw runs together took 2.80 seconds and 16,724 KiB. The third-draw pilot on 18 first classes took 0.12 seconds and the full check took 4.40 seconds and 16,180 KiB.

~~~sh
prlimit --as=536870912 -- timeout 150s python3 -B census.py
prlimit --as=536870912 -- timeout 180s python3 -B third.py
~~~
