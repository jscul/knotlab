# The four-class marks can all be added to the price certificate

**Claim.** Use the [certified prices](../price/prices.txt), $C=6949564$ and $\rho=999/1000$. For every $n\ge4$ admit every marked type $Y$ of the [unequal-class construction](../price/size.md#the-first-demand-forces-exponential-growth), with price
$$
 w_n=\frac{V(16)+U(6n)}{\rho}.
$$
These additions obey the exterior and protected service inequalities simultaneously for every class partition, on top of the existing small and catalogue types. Consequently the weighted direct-successor decrease and its fixed-rank iteration extend to paths with arbitrary switches among the enlarged class. This statement uses the existing finite certificate as a premise. It permits a different proposed price for a different marked table at the same width.

## Recognizing all possible paid marks

Put $k=n+2$ and $s=6k$. On sixes in four nonempty classes of sizes $(2,a,b,c)$, $a+b+c=n$, the full prepayment table consists of mixed fillings whose set of odd sixes is empty or is a pair in different classes. In the original construction the two reserved sixes cannot both be odd. If both are even the remaining three classes admit zero or two odds in different classes. If one is odd the remainder must have exactly one odd. This proves the four-class description. [Two possible entrance sections](../general/return.md#a-named-physical-source)

The sixes are intrinsically recoverable as the classes of individually interchangeable names. To disprove a transposition across two sixes, put a unique one in the first, make a second group in a different class odd, and give the specified name of the exchange partner value zero. All other groups can be mixed even. The transposition makes the first six constant. Within a six every transposition works. Among sixes, distinct groups belong to the same class exactly when both cannot be odd together. Thus the full table determines the four classes and their sizes up to permutation. A marked type in the new class is exactly a cross of the two distinct sixes in a class of size two. Every group and within-group permutation respecting the class relation preserves the table. If $b_2$ classes have size two, exactly $36b_2$ of the $P(s)=\binom{s}{2}$ unordered pairs receive this reward. This also shows that any earlier intact receipt inside the table is one whole six.

There is a difference between recognizing this marked type and tracing it to 35 on the specified history. Conditional on service in this part, the chance of a $Y$ mark is $36b_2/P(s)$. Only the $36/P(s)$ paying the original reserved pair of groups are direct from 35 on this preparation. For any other size-two class, its own expansion forbids both of its sixes odd under either entrance at 35. Crossing the two still forces opposite old parities in both reverse rows, so the paying sixteen retains even parity on the omission. Every actual lost watch spans that sixteen and the other part, and no such watch can return. The designated reserved crossing has the positive fixed-exterior comparison in the original proof. Any size-two class can instead be chosen as the reserved one on a different physical preparation realizing its marked type. Billing all $36b_2$ in the upper bound keeps any earlier causal issuer admissible.

For a same-class cross in a class of size $x$, the two backward orientations must have opposite paying parities. Both-equal parities would ask for the forbidden pair of odd groups within this class. Thus the other $x-2$ sixes in that class are separately even and there is exactly one odd among the $k-x$ groups in the other classes. The two shortened mixed fives and new mixed receipt form a separate sixteen at even total. In particular $x=2$ gives precisely the protected sixteen and the exterior $6n$ in the formula for $w_n$.

For a different-class cross in classes of sizes $x,y$, equal paying parities allow both orientations exactly when every spectator is even. Opposite paying parities allow both orientations exactly when there is one odd spectator in neither paid class. Therefore the $x+y-2$ other sixes in those classes separate as individually even. The other $k-x-y$ sixes stay with the paying sixteen in one complete part. Any of them can change parity with a paying tail by toggling between the two cases, with other tails mixed. These calculations use both old orientations at a single fixed setting of the new receipt.

## Service budgets

Use the ordinary continuations on every safe outcome, plus the full reward on every eligible new mark. For any exterior service the continuation costs at most $C(s+4)$ because $U(j)\le Cj$ at all sizes. The budget per possible pair is $C(s+8)$. With an old receipt inside, there are $P(s-6)$ safe choices and the budget per safe choice is $C(s-8)P(s)/P(s-6)$. Its continuation costs at most $C(s-4)$ since $V(j)\le C(j-8)$ for protected $j\ge8$. Isolation in a six ends all subsequent charges to its old issuer. Its actual arrival is still priced whenever it can qualify. These estimates retain all daughter continuations. [Ordinary size envelopes](../price/larger.py) · [Protected service accounting](../review/large/proof.md#what-is-charged)

The protected slack per safe pair is at least $8C$. Subtracting $8$ from $(s-8)P(s)/P(s-6)-(s-4)$ gives $(18s-168)/[(s-6)(s-7)]$. Use $w_n/C\le(s-7)/\rho$ since $V(16)<5C$. Even billing every marked pair as safe, its total reward fits if $36b_2/\rho\le4(s-6)$. This holds for $s=36,42$ with $b_2\le2,3$ respectively, and for all $s\ge48$ with $b_2\le4$. Thus no additional protected-placement discount is needed.

For the exterior account, the ordinary slack is $4CP(s)$. At $s\ge54$ at most three classes can have size two. For $s\ge60$,
$$
 108(s-7)/\rho < 2s(s-1).
$$
The same comparison at 54 gives $108\cdot47/\rho<5724$. For $s=36$, use $b_2\le2$ and $72\cdot29/\rho<2520$. At $s=42$ use the actual $U(30)=169609703$ and $V(16)=28290024$, giving $108w_5/C<3079$ against $4P(42)=3444$. At 48 with at most three size-two classes, $108\cdot41/\rho<4512$.

Only $(2,2,2,2)$ at $s=48$ needs any savings from the true continuations. Its 120 within-six pairs cost at most $52C$ per continuation. Its 144 eligible marks each cost $U(16)+36C+w_6$. Its $36\binom42\cdot2^2=864$ different-class choices each leave two even sixes and a forty, costing $2U(6)+40C$. Using $U(6)=17751950$ and $U(16)=95231401$, the ratio to the account is at most
$$
 \frac{120(52C)+144[U(16)+36C+w_6]+864[2U(6)+40C]}{56C\,P(48)}
 =\frac{311492120455}{338388170288}<0.921.
$$
In that computation the source's new receipt is protected when pricing its new reward. The two old-continuation daughters are both exterior to the *previous* receipt. This distinction accounts for $V(16)$ inside the reward and $U(16)$ in the same draw's continuation.

As a check, I summed the four-class formulas with exact rational arithmetic over all sorted positive triples $(a,b,c)$ at $s=36,42,48,54,60,66,72$, both externally and with every possible protected six. Within-six doubles were charged at the full next-size envelope. The largest exterior ratio was the $0.920518$ upper rounding above. The largest protected ratio was below $0.733587$, at width 36 and classes $(2,2,1,1)$.

The preceding estimates apply whenever such a whole table occurs, including entrances from another history. On the other tables the previous bills suffice. The earlier catalogue's marked widths end at 28. The [finite width-22 plans](../price/three.cpp) inspect at most three further four-name increases, and the [width-26 plans](../review/large/score.py) have maximum size 34 among nodes that actually inspect another payment, including the extra-service variant. A larger terminal node uses the ordinary continuation price just proved. Thus the previously chosen cheaper plans never silently omit a reward at width 36 or above. For any fixed number of services the resulting induction is finite. Increasing that number gives the all-time expected bound by nonnegativity. Since $w_n$ has a positive lower bound, the extension also preserves the probability-zero conclusion for an unlimited line whose causal links all stay in the enlarged class.
