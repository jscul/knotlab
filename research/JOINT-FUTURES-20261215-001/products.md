# Which present questions determine all future payments?

**Standard statement.** Fix an even number \(q\ge4\) of fresh names per payment and the odd-or-constant rule on two payers and those \(q\) names. On finite binary relations with nonempty missing set and full one-letter erasures, the registered questions characterize the entire set of executable finite, named payment sequences. In fact inclusion of all positive answers under one specified matching of names is equivalent to inclusion of the sequence sets under that matching. Each question has a single finite sequence, chosen before seeing the relation, which succeeds exactly when the answer is yes.

**Nearest known result.** The earlier composition calculation gives the exact two-payer update. The ancestral converse implements a single complete class with unspecified parity. Here several classes must coexist with independent changes at one exterior, some even-sized groups may require even parity, and every sequence must have a present test in return. The proof allows additional missing words at the same exterior and arbitrary missing words elsewhere. [Frozen question](principle.md) · [Local update](../EIGHT-MAKERS-20261211-001/proof/identities.md) · [Composition without fixed old parity](../WHY-EIGHT-20261215-001/composition.md) · [Single ancestral class](../ANCESTRAL-USE-20261215-001/converse.md)

## One payment

Write \(\pi\) for the sum modulo two. A question specifies disjoint groups of at least two names. Each group has either a free parity, chosen once, or a required even parity, permitted only for an even-sized group. The answer is yes if at one setting of the ungrouped names **every combination** of words of those group parities belongs to the missing set \(H\). The empty family asks whether \(H\) contains a word. No setting or chosen sign is included in the answer.

Let \(P\) consist of the two distinct payers, \(s\) denote the surviving old letters, and \(y\) denote the fresh word. In the incoming allowed list a mixed \(y\), meaning one containing both letters, admits exactly the input pairs of parity \(1+\pi(y)\). A constant \(y\) admits three input pairs, because \(q\) is even. At any fixed \(s\), old K2 allows at most two missing pairs and forbids any one-letter change between them. A successor word is missing exactly when every locally allowed input filling is old missing. Hence

\[
 (s,y)\in H' \quad\Longleftrightarrow\quad
 y\text{ is mixed and }(s,p)\in H\text{ for both }p\text{ of parity }1+\pi(y).
 \tag{1}
\]

The successor has K2. Two missing words differing only on an old survivor would contradict old K2 at a common input filling. Two differing only on a fresh letter would require all four input fillings at the same survivor setting. Thus the new allowed list is nonempty and all its one-letter erasures are full. The starting arity of at least three persists, so an attempted payment succeeds exactly when \(H'\ne\varnothing\). We can use (1) to calculate a candidate \(H'\) even on refusal. Once empty, the missing set stays empty under that calculation.

## Pulling an entire question back

Take a question on the candidate successor. Keep all its wholly old groups with their indicated parity conditions. Write each group containing both old and fresh names as \(A_j\cup D_j\), with nonempty old part \(A_j\), nonempty fresh part \(D_j\), and sign \(h_j\), free or required zero. Form one old group

\[
                             W=P\ \cup\ \bigcup_j A_j .
\]

Among the wholly fresh groups, leave aside the required-even ones. List the wholly fresh free groups and the unused fresh singletons as pieces \(1,\ldots,d\). A singleton's sign is its fixed letter in the exterior of the successor question. Write \(c\) for the vector of these piece signs and \(t\) for the vector of their sizes modulo two.

At fixed signs the proposed product contains only mixed fresh words exactly when

\[
                                c\notin\{0,t\}.                 \tag{2}
\]

To check this, a wholly fresh required-even group admits both constant words since its size is even. In a mixed group either constant assignment to its fresh part, indeed any assignment, can be fitted by assigning the nonempty old part to obtain \(h_j\). On all the remaining pieces the zero word can occur together exactly when \(c=0\), and the one word exactly when \(c=t\). Either would violate (1). This test includes the case of no pieces.

For signs passing (2), the union of **all** old fillings required by (1), as the successor product varies, is exactly one product at the old exterior. Its groups are the retained wholly old groups and \(W\), whose sign is

\[
                       \pi(W)=1+\sum_j h_j+\pi(c).              \tag{3}
\]

Indeed \(\pi(D_j)=h_j+\pi(A_j)\), and the wholly fresh required-even groups contribute zero. This proves one inclusion. In the other direction, choose any word of the old product with the displayed sign on \(W\). Fill each nonempty \(D_j\) to parity \(h_j+\pi(A_j)\), and independently fill every wholly fresh group to its chosen sign. Keep the fixed singleton bits. Condition (2) guarantees mixing, and (3) makes the already specified payer filling one of the two in (1). Thus every old word in the claimed product is required. Conversely its containment in \(H\) supplies both payer fillings at every word of the successor product. The same ungrouped old letters and the same signs work throughout. No equality between \(H\) and the tested product is used.

The possibilities in (2) are exhaustive.

| Pieces with signs \(c\) | Available \(\pi(c)\) |
|---|---|
| None, or one odd-sized piece | No choice of \(c\) |
| One even-sized piece, or two odd-sized pieces | \(\{1\}\) |
| All other cases | Both zero and one |

In the second row the only sign for one piece is \(1\), and for two odd pieces the possibilities are \(01,10\). For two pieces in the last row at least one size is even. If both are even, only \(00\) is excluded. If one is odd, \(00\) and the unit vector at that piece are excluded, leaving opposite parities. With at least three pieces, each parity initially has at least four vectors and at most two vectors in total are excluded.

The first row makes the question always false. Otherwise (3) makes \(W\) free unless the second row applies and every \(h_j\) is required zero, including the case of no mixed groups. Then \(W\) requires even parity. In this last case \(|A_j|\equiv|D_j|\pmod 2\) since each mixed group has even size. The sum of the piece sizes is even in either case of the second row, the wholly fresh required-even sizes are even, and \(q\) is even. It follows that \(\sum_j|D_j|\) and hence \(|W|\) are even. Thus the old requirement belongs to exactly the registered question family. Whenever (3) allows either sign, choose \(c,h_j\) to match the actual sign witnessing the old question. This establishes both truth directions with the existential choices in their stated order.

For example, if the successor asks nothing about any fresh slot, there are \(q\) unused singleton pieces. The backward question simply adds a free pair \(P\) alongside the wholly old groups. In particular testing only nonemptiness after a single payment gives precisely the usual pair permission for \(q\ge4\). An always-false question remains false at every earlier step.

## Implementing a question by actual payments

Prescribe the following first payment and subsequent question using the groups alone. Carry every unselected group, with its sign condition, into that question. At each step the preceding calculation says that the later question holds on the candidate successor exactly when the former one held before the payment.

| Chosen old group \(T\) | Prescribed payment and question on the resulting list |
|---|---|
| Free, size two | Spend the pair and omit this group. All fresh slots are unused. |
| Free, size \(n\ge3\) | Spend two of its names. Put the other \(n-2\) names and one fresh slot in a free group. Leave the other \(q-1\) slots unused. |
| Required even, size two | Spend the pair. Put the whole issue in one free group. |
| Required even, size \(n\ge4\) | Spend two of its names. Split the \(n-2\) others into two nonempty odd-sized sets, for example of sizes \(1,n-3\). Give each set one fresh slot and require even parity on each resulting group. Put the other \(q-2\) fresh slots in a single free group. |

In the first two rows the backward group is the original free \(T\). There are at least three unused fresh slots in the second row. In the third and fourth rows the sole piece is an even-sized free group, forcing its sign to one. All mixed-group signs, if present, are zero. Formula (3) recovers the required even \(T\). At \(q=4\), the free group in the last row has size two and its odd class consists of the two mixed words \(01,10\). The two new required-even groups each have size at least two. Nothing in these equivalences demands particular answers or words on any spectator group.

The ordered pair of integers consisting of the sum of squared required-even group sizes and the sum of free group sizes decreases lexicographically. In a split the two new required-even sizes are positive and sum to \(n\), decreasing the first integer. Removing a required-even pair also decreases it. Each free-group step decreases the second integer while preserving the first. Thus recursion ends at the empty family. The resulting sequence is fixed in full before testing \(H\). At an accepted starting state the empty sequence implements the empty family. For a nonempty sequence, truth of the successor question implies \(H'\ne\varnothing\), so the first payment is legal. If it fails, the entire sequence fails. If it succeeds, the same argument applies along the sequence. This proves implementation by accepted payments under K1–K3, including the last one.

There is an explicit length for this construction. A free size \(n\) takes \(n-1\) payments. A required-even size \(n=2k\) splits \(k-1\) times before processing \(k\) required-even pairs. This leaves \(k-1\) free groups of size \(q-2\) and \(k\) of size \(q\). The total is \((q-1)n-q+2\). The lengths add over the original groups. This counts one implementation and makes no minimal-length assertion.

## Future sequences and their prices

Conversely, fix any syntactically valid finite sequence of named pairs. From its end, start with the empty-family question and pull it back at every proposed payment. The result is either always false or one present question. Nonemptiness after the full raw sequence is equivalent to acceptance of every step, since an empty missing set stays empty. This incorporates a refusal at any earlier prefix. A proposal reusing a spent name, repeating one name as both payers, or referring to an unissued slot is invalid independently of the relation.

Consequently, under a single bijection of current names, with its extension matching slots of each corresponding issue, inclusion of true present questions implies inclusion of executable sequences. In the reverse direction, take an implementing sequence for any given question and transport all its choices by that same matching. Its success in the other relation proves truth of the transported question. Equality in both directions gives the claimed characterization. The assumption of a nonempty starting missing set matters for the empty question. If an empty missing set were admitted as an initial state, it and an isolated missing word would permit only the empty sequence, while their empty-family answers differ.

**A bounded distinguishing sequence.** If the finite languages differ under the specified matching on \(N\) names, pulling back any difference gives a question on which the answers differ. It has at least one group, since both starts have nonempty \(H\). The implementing sequence above witnesses the same direction of difference in at most \((q-1)N-(q-2)\) payments. Indeed either kind of group of size \(n\ge2\) costs at most \((q-1)n-(q-2)\), and their sizes sum to at most \(N\). This bounds the length of one witness. Finding which question differs and deciding its whole-product containment can require additional work.

At every reachable prefix the set of allowed one-step extensions gives the entire legal pair menu. Under the weighting that first chooses uniformly among the \(e\) eligible names and next uniformly among the first name's \(d_i\) partners, an unordered legal pair \(i,j\) has probability \(e^{-1}(d_i^{-1}+d_j^{-1})\). A state with \(e=0\) stops. Equal languages under one matching therefore give equal prices of all matched finite records by successive conditioning, including terminal records. Projection to a common anonymous observation also gives equal distributions. A disagreement for one fixed naming does not settle equivalence after renaming or distinguishability in an anonymous observation. Permission to take a sequence also differs from recovering its initial witnesses after erasure. The questions supply no letters or thresholds to growth, and they need not be an economical description of the current relation.

## What changes with the size or the local table?

**Two fresh names.** For \(q=2\), (1) leaves \(y=01,10\) only, both requiring even payer fillings. At a payment the missing set factors into this odd fresh pair and the set of exteriors admitting both even old fillings. A pair using one of these fresh names and an outsider cannot change, and the fresh pair itself has only the odd class, so it cannot pay. Every later legal payment acts elsewhere and preserves this factor by (1). Precisely the sequences of disjoint initial pairs whose full product of **even** classes fits at one exterior can be executed. This follows by iterating the same formula. On three initial names, missing \(\{010,100\}\) and missing \(\{010\}\) both give an empty menu. Only the first permits the free-class question on the first two names. Thus this size loses a registered distinction.

**Three fresh names.** For odd \(q\) the all-one word on the \(q+2\) names already has odd parity. At \(q=3\) the update is (1) with \(y\ne000\) as the sole fresh-word restriction. Consider three old names \(a,b,c\) whose entire missing list has parity \(h\). Flipping every letter interchanges \(h=0,1\) and preserves every registered answer under the identity on names. It preserves all required even signs because those groups have even size, and carries the chosen free signs and exterior to another valid choice. Nevertheless the named tape

\[
              (1,2),\ (3,4),\ (5,6),\ (7,8),\ (9,13)
\]

works exactly for \(h=0\). Here \(a,b,c\) are \(1,2,3\) and each issue receives the next three names in slot order. After spending \(a,b\) for \(y\) and \(c,y_1\) for \(v\), the conditions are \((y_2,y_3)\ne00,\ v\ne000,\ \pi(v)=h+y_2+y_3\). Indeed changing the two orientations of \(c,y_1\) tests \(y\ne000\) also at \(y_1=0\). Spending \(y_2,y_3\) now requires their odd class, leaving \(\pi(v)=1+h,\ v\ne000\), together with a separate nonzero even issue. If \(h=1\), paying \(v_1,v_2\) can succeed only at \(v_3=1\), since at \(v_3=0\) the old section has only \(11\). The final pair using \(v_3\) is refused. If \(h=0\), all odd \(v\) are present. After paying \(v_1,v_2\) for a new issue \(z\), the requirements there are \(z\ne000,\ \pi(z)=v_3\). At \(z_2=1,z_3=0\), reversing \(z_1\) and \(v_3\) preserves both conditions. The incoming table realizes both input classes, so this final pair pays. Thus evenness of the issue size does real work for the specified reading.

**The table matters through its usable sections.** With binary K2 on both sides, a locally allowed input section can fit inside an old missing section only if both are the same complete class. This follows by changing each input bit separately, as in the local composition proof. Thus any fixed local table with the same complete input sections at the same fresh words produces exactly the same updates from a common admissible start. Enlarging each constant fresh word's allowed section from three to all four pairs, while keeping the mixed sections, is one example. All its missing words have even total, so it still has K2. The characterization does depend on which sections are usable. With a pure odd law at the same even \(q\), every fresh word supplies the input class of parity \(1+\pi(y)\), including both constants. From an entire missing class of total parity \(h\), every pair can pay and the resulting missing class has total \(1+h\). Thus entire even and odd missing classes on four initial names have identical future menus after every corresponding sequence, yet disagree on the registered required-even question on all four names.

The theorem covers both prepared relations and every stage reached by the specified rule. A difference between preparations can establish a boundary in the former class. Showing that a particular kind of question is necessary within the reached class requires two reached lists agreeing on all the retained questions under one matching. The theorem characterizes what these operations can test and supplies no physical interpretation. [Prepared and reached comparisons](controls.md) · [Exact question checks](questions.py) · [Size and table controls](boundaries.py)
