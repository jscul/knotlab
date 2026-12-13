# Keeping a separately readable six for each actual decision

**Standard statement.** From one independent mixed-even six, a single prescribed continuation admits any finite or infinite sequence of choices between disjoint, mutually excluding births. At every decision two identical further writes produce a new continuing six $V$ and a separate six $W$ recording which birth was taken. After arbitrarily many later decisions, the choice at any specified earlier index can still be read by two disjoint proposals entirely on fresh descendants of its own $W$. Every finite list of earlier records can be queried together, and each earlier record can be refreshed infinitely often on one legal history. The odd sectors of the records and continuing six have one joint restriction, given below.

**Nearest known result.** The [first strict transfer](proof.md) retained the distinction between two alternatives through any number of later writes. Here the continuing six supplies another pair of *genuinely competing* births at every level, even when it can be odd. The [two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything) proves the exact joint sector counts used for the separate records.

## One actual choice makes two outputs

Fix an exterior at which the input six has all mixed words of parity $q$. In particular $q=0$ at every supported exterior of the independent starting six. Fix all input positions before either decision; uppercase letters denote groups from specific births. The first double leaves $G=(G_1,\ldots,G_4)$ on the original six and makes $H$. Write $K=(H_1,H_2)$, $L=(H_3,K_1)$, $M=(K_2,L_1)$ and $N=(K_3,L_2)$. The three original $H$ survivors are $R=(H_4,H_5,H_6)$. On their current names $K$ has three places $K_4,K_5,K_6$, and $L$ has four.

The alternatives are $X=(K_4,G_1)$ and $Y=(K_5,M_1)$. After taking either one, make **both** $V=(G_2,G_3)$ and $W=(R_1,R_2)$. These are the very same input pairs in the two histories, with identical fresh names assigned by their producing pair and position. No private name or decision output is an input to either write.

With $v=p(V)$ and $w=p(W)$, the exact attainable pairs are

$$
\begin{array}{c|l}
 X & w=0,\qquad v\le q,\\
 Y & vw\le q .
\end{array} \tag{1}
$$

For every admitted sector, a local exterior exists at which **all** mixed words of those two parities occur in every combination. Here and below products in inequalities are ordinary products of bits, and parity sums are modulo two.

To derive (1), let $h$ be the parity of the first fresh $H$ before its names were used and write $g=p(G)$. The first double leaves

$$ g+h=q+1,\qquad M(G)\ \text{or}\ h=0. $$

After the $H$ double and its first cross, the three survivors $R$ must be mixed unless $h=1$. Indeed a constant $R$ has a backward orientation making the previous four survivors constant. Their fresh six in that orientation must be even, requiring $h=1$ by total parity. Conversely at $h=1$ a constant four has even parity and demands precisely that even output. The other five and the fresh six are mixed. The two further crosses on those groups require only that their successive remainders be mixed. Immediately before the alternatives the exact additional conditions are

$$ M(K_{4:6})M(L_{3:6})M(M)M(N),\qquad M(R)\ \text{or}\ h=1,
 \qquad h=p(R)+p(K_{4:6})+p(L_{3:6})+p(M)+p(N). $$

Taking $X$ toggles $h$ and $G_1$ together. The other two $K$ letters must be opposite, and $R$ must be mixed. The other three $G$ letters must be mixed unless $q=1$: if all three equal, one orientation makes $G$ constant, hence $g=0,h=q+1$, and that orientation is allowed only at $h=0$. This condition also suffices for both orientations. Thus doubling two of the three $R$ letters forces $w=0$. Doubling two of the three $G$ survivors forces $v=0$ if $q=0$. These are all the restrictions on $v,w$. With an opposite $K$ pair and the stated mixing elsewhere, the remaining total is fitted by the parity of the mixed decision output, which can be even or odd.

Taking $Y$ instead toggles two bits within the descendants of $H$, so $h$ is unchanged between its two backward orientations. Its two remaining $K$ letters are opposite, and $M_{2:6}$ must be mixed. Now $G$ still has four letters before the $V$ double. Write $\gamma=G_1+G_4$ for the parity of the pair left there. Then $g=1+v+\gamma$ and the requirements on the $G,R$ doubles become

$$ \gamma=q+v+h,\qquad \gamma=1\ \text{or}\ v=0\ \text{or}\ h=0,\qquad w\le h. \tag{2} $$

The first disjunction says that the remaining $G$ pair is opposite, the two consumed $G$ inputs must be opposite, or the old table allows $G$ constant. The $R$ double leaves only one $R$ name, so an equal input pair is possible only if $h=1$. For sufficiency of (2), choose the $G$ survivors of the indicated parity and the $K$ pair opposite. The free parity of the mixed decision output can fit any prescribed $h$ in the remaining total. Thus $v=h=1$ requires $q=1$, and for every $vw\le q$ taking $h=w$ suffices. All requirements concern $V,W$ only through mixing and their parities, proving the full-sector assertion. These supported results certify each preparatory and selected birth at each entrance. $X,Y$ can never be taken together: their independent flips set $K_4,K_5$ to match $K_6$ in one combination, contrary to $M(K_{4:6})$.

## Exact record after any sequence

Take $n$ specified choices and always continue on the $V$ just produced. Let $w_j$ denote the parity of the corresponding untouched record $W_j$, $s$ the parity of the final $V$, and $q_1$ the original supporting exterior's entrance. The full attained sector support on these groups is exactly

$$ w_j=0\quad (j\text{ chosen }X),\qquad
             s\prod_{j\text{ chosen }Y}w_j\le q_1. \tag{3} $$

The empty product is one. Let $q_{j+1}$ stand for the continuing parity after choice $j$. At $X$, (1) gives $q_{j+1}\le q_j$ and $w_j=0$. At $Y$ it gives $w_jq_{j+1}\le q_j$. These imply (3). Conversely work backward from $s$, setting $q_j=q_{j+1}$ at $X$ and $q_j=w_jq_{j+1}$ at $Y$ for $j>1$. Inequality (3) meets the remaining condition at the prescribed $q_1$. Full mixed sector independence from (1) lets the words and local exterior witnesses be joined at every level. No same exterior is asserted for *different* vectors of parities.

At the initial even entrance, $W_j$ is even-only exactly when the $j$th choice was $X$. Any $W_j$ for a $Y$ choice can be odd regardless of the other *choices*, past or future. In fact when $s=0$ the $Y$-record parities can be set in every combination, including all odd at once. The continuing $V$ is even-only exactly when every choice so far was $X$. If any $Y$ was taken it permits either parity, but an odd final $V$ requires at least one even $Y$ record. These qualifications give the exact dependence; multiplying the individual lists without them would admit a forbidden joint sector. The word “record” refers to the particular six at a supplied index and its true descendants. No identifier for that index is reconstructed from an unmarked current list.

## Reading only fresh descendants and refreshing records

To query an intact group $D$, double its three disjoint pairs to make fresh sixes $A,B,C$. For input parity $d$ and fresh parities $a,b,c$, the exact condition besides mixing is

$$a+b+c=d+1,\qquad (a,b,c)\ne(1,1,1).$$

All three old pairs having equal orientations could make $D$ constant; an opposite pair prevents that in every orientation. Propose $(A_1,B_1)$ and $(B_2,C_1)$. Each is singly permitted at either entrance. Their two independent flips span all four parity triples of the fixed total. Hence both work, in either order, exactly when $d=1$. For a positive witness keep mixed residual words on $A,B,C$ and fit any starting parity triple; for a single first trial at $d=0$ assign the unmarked group's parity zero. The two proposals use four different names, all made by the three common writes. No original letter of $D$ remains.

At any given finite archive, run this preparation on as many named records as desired, including the continuing six if desired. For each mark $\delta_j=1$ when *both* test births at that record are requested and $\delta_j=0$ when at most one is requested. Define $\delta_*$ similarly for the continuing six, using zero for an untested group. Their exact joint gate is

$$ \delta_j=0\quad (j\text{ chosen }X),\qquad
       \delta_*\prod_{j\text{ chosen }Y}\delta_j\le q_1. \tag{4} $$

Necessity follows from the preceding single-group test. Sufficiency follows from (3) by assigning the requested demand bits as the parities and using its simultaneous sectors. Distinct groups' tests then have independent orientations at those parities. Once the preparations are finished every permitted subset can be taken in every order. At $q_1=0$, testing both births on the continuing group and both on every $Y$ record gives a minimal forbidden set of elementary births: omitting even one of its births removes one required odd sector. Separately, both births at any single $X$ record are always forbidden. If the continuing six is left alone, all $Y$ records can give their positive joint answer at once.

A permission question leaves its trial inputs available. To **refresh** rather than finish a positive test, take just one of its two proposals, identically in all histories, and keep the untouched opposite six. If the first proposal is taken, $C$ is untouched. At $d=0$ the toggling $a,b$ force $c=0$; at $d=1$, each value of $c$ has both required $a,b$ orientations. The same holds for $A$ after the second proposal. Thus the retained six admits all mixed words of exactly the parities $d'\le d$, in the corresponding sector sense. Relation (3) is downward closed in each $w_j$ and $s$. Substituting $d'\le d$ and eliminating $d$ consequently gives **the identical relation (3)** on the refreshed and untouched groups: lowering an entry preserves it, and $d=d'$ gives the converse. This remains true after any number of refreshes, including refreshes on the continuing six before a new decision. No destructive positive read of *both* trials is needed for persistence.

Finally fix one infinite sequence of initial $X,Y$ decisions. After decision $n$, refresh each of the first $n$ record groups once, always retaining its prescribed opposite six; continue on the current $V$. Each stage has finitely many actual births, each is legal by (1)–(4), and each previously recorded choice is brought to a fresh-only test infinitely many times on this single infinite order. The same positions and refresh schedule work across all choice histories. This proves indefinite named storage and reuse under prescribed births, with both individual and collective reading gates. It supplies neither frequencies for unscheduled histories nor a way to spend all other live names.
