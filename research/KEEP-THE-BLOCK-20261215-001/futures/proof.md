# What a single unrestricted continuation determines

Start with a complete reachable missing relation on a finite roster of \(N\) names. Any alternative starts on a roster matched by one fixed bijection. Match subsequent births by the paid names and the positions in the new six. Draw an eligible first name uniformly and a legal partner uniformly. The result covers arbitrary reachable alternatives, including ones with different starting permissions.

**Theorem.** From a complete one-seed state, the observed payments since the opening determine the entire current missing relation at a finite identifiable rank almost surely. Every still-viable comparison from a whole one-seed state then agrees in full. The rule and its stopping test are independent of the opening relation. They remain correct on every subsequent legal continuation. The observer keeps the original correspondence and records every birth. The result leaves the identity of the actual opening and its older history unresolved. [Drawing and observation](../plan/futures.md) · [Decisive whole-state count](count.md) · [Probability and finite-rank bounds](likelihood.md)

## Reducing the observed payments to original input sums

For each finite tape, join two payments if one pays a name issued by the other, taking connected components of these joins. Each component \(C\) has a set of original inputs and a set of currently unspent names. An originally unused name is its own component. The original input sets partition the opening roster. Call these sets and their physical descendants the *pieces* of this tape. They can be computed without the opening missing relation. A new payment either works inside one piece or joins two pieces for good.

Write \(p\) for binary sum. For terminal word \(z_C\) let \(G_C(z_C)\) mean that every backward filling obeying the odd local eight-name equations keeps every newly issued six mixed. When it is good, the original input words in its fillings are exactly one complete parity class, with sum

$$
q_C(z_C)=p(z_C)+\#\{\text{payments in }C\}\pmod 2.
$$

Summing the equations gives necessity. Fixing the shared values outside a spanning tree and solving up its leaves gives every such input word. Different pieces can be filled independently. The available sums \(B_C=\{q_C(z_C):G_C(z_C)\}\) include 0 on any viable tape and include both sums when the original input size is odd. The even-sum assertion holds for arbitrary internal spending. In its inductive proof one removes the first payment and chooses sums in its smaller pieces so that both constant words on the first six remain excluded. [Full parity lemma and induction](../../CROSSED-RETURN-20261214-001/relay/twotriples.md#a-parity-fact-for-a-finite-sequence-of-payments)

For any opening missing relation \(S\) define

$$
D_S=\left\{a\in\prod_C B_C:\quad
       \prod_C\{x_C:p(x_C)=a_C\}\subseteq S\right\}.
$$

The complete current missing relation consists precisely of words \(z\) with every \(G_C(z_C)\) true and \(q(z)\in D_S\). This is the two-orientation birth test iterated in reverse order. Every allowed tuple occurs because each piece can choose its terminal word independently at that sum. Thus \(D_S=\varnothing\) means a refusal somewhere in the requested tape. Equality of the two tuple sets is equivalent to equality of the full current relations. [Exact test at one birth](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

## The only possible forced signs

A viable tuple set with just one member will be called pinned. Complementing every letter of every good terminal word and original filling preserves the physical law and \(S\). If any original piece has odd size, this changes at least one tuple entry. A pinned actual tape therefore has only even-size original pieces. In fact **for any viable physical opening, an even piece with \(B_C=\{0,1\}\) cannot have its input sum forced to 0**, even if some other sum is variable.

To prove the latter, use a second physical test of the very same partition and raw sum sets, starting anew from the candidate opening. This test proves a property of \(D_S\). There is no change to the observed continuation. On three original inputs one can reduce their binary sum to a single surviving representative. Pay two for \(U\), then the third with one \(U\) name for \(V\). Four private payments require \(V\) odd, five on two of the remaining \(U\) names require equal old values, and a plain double reduces the resulting mixed triple to its last name. This name carries the original sum, both values work on free original inputs, and all other terminal factors are independent of it. Repeat within each tested class until one or two representatives remain. For odd size leave the representative free. For even size pay the two for a new six \(W_C\). Its effective input sum is \(1+p(W_C)\), and its entire mixed section is admitted at either parity on free input. To enforce \(B_C=\{0\}\), apply the four-payment odd test to this six. For \(B_C=\{0,1\}\), leave the issue untouched. These operations give exactly the same tuple set \(D_S\). Nonemptiness at the endpoint guarantees legality of every earlier payment by backward filling. [Constructive partition test with both signs](../../WHICH-SEPARATION-20261214-001/forward/partition.md)

Suppose a flexible even class were forced to zero. Its untouched issue \(W_C\) would then be a completely independent mixed odd six. At each admissible exterior its entire odd section is available, and its even section is empty. This is impossible for any untouched physical issue. In the physical reduction a holder starts at even sum with the zero row excluded and at most one other excluded row. A forced incidence sent by a holder is one and one sent by a block is zero. A holder with its six exterior names untouched cannot force a bit. If it separates from everything outside then the incidences deleted at it were all zero, leaving the even mixed six. If an incidence remains there is a legal meeting with the outside. This sign restriction concerns newly issued untouched sixes. Odd-only parts on six older surviving names are physically possible. [Proof of the sign and older-six control](../../ESCAPING-CAUSES-20261214-001/sample/check.md#controlled-guard-release-and-the-parity-of-an-untouched-issue)

It follows that the unique tuple, whenever there is one, is read off the tape itself.

$$
\xi_C=\begin{cases}1,&B_C=\{0,1\},\\0,&B_C=\{0\}.\end{cases}
$$

Membership of \(\xi\) in a relation with more than one viable tuple is a separate question.

## Why the actual relation reaches this condition

Each legal physical relation factors across its permission parts. All pairs within one part can be paid, and each part has fixed total parity. Every name is eligible. Thus if the input sum of piece \(C\) varies, its current names cannot be a union of whole permission parts. Take a current part of size \(s\) with \(x\) of the piece's names and \(s-x\) other names, both positive. Its \(x(s-x)\) crossing offers each join two original pieces. A specified unordered pair in this part has probability \(2/[N_j(s-1)]\) after \(j\) further births, where \(N_j=N+4j\) counts every name. Alternatively run all births on a clock of total rate \(N_j\). The rate of these mergers is at least

$$
\frac{2x(s-x)}{s-1}\ \ge\ 2.
$$

Private payments in independent permission parts always preserve their independence. If \(c_S\) parts were present at the opening, distinct such parts cannot merge under \(S\), giving at most \(N-c_S\) original-piece mergers. As long as the actual relation has not pinned, it either pins earlier by some payment or has an available merger at rate at least two. This gives almost sure finite pin time \(T_S\), with the explicit tails below. At pin all piece sums are fixed and the missing relation is a product over these pieces. Fixed parity in each piece prevents any cross-piece payment. [Factorization, parity and all pair prices](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

After pin, any finite legal suffix on \(S\) keeps the partition unchanged. Internal spending can only remove a raw sum from a piece, by restriction to a viable prefix. It always leaves zero available. Every previously flexible piece must keep sum one available as well, since the only prior actual tuple used one there and the suffix is actual-legal. Hence **all raw sum sets and all original tuple tests freeze on every legal suffix**. Raw good terminal words still develop according to the law. The record of the payments is enough to specify the entire new state by keeping \(\prod_C G_C\) at \(q=\xi\), as soon as pin has occurred.

For comparison of separately isolated physical entrances, this gives a trichotomy. At \(T_S\) every viable alternative \(H\) with a singleton has the very same \(\xi\), hence the same complete state. For one with several tuples the unchanged nonempty \(D_H\) makes every further \(S\)-legal suffix viable. On every such suffix there remains a variable piece on \(H\). At least one cross-piece payment is offered there, and all such payments are forbidden by \(S\).

For **whole reachable one-seed openings** the [count theorem](count.md) excludes that last possibility altogether. It also makes the exact stopping test visible from the tape. On a whole opening with \(N\) names one stops precisely when exactly \(N/4\) raw sum sets still allow both values. Every piece then necessarily has even size. The [ordinary comparison](ordinary.md) shows why locally persistent six-name examples require special care with the complete exterior.
