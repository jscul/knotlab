# What that one line makes other names do

**The same repeated obligation occurs under a rule with no letters or missing words.** With probability one in the eight-name law, on one continuing line there are infinitely many times when the other payer comes from a birth with exactly three members left. From some point onward, every such payment leaves two siblings who must next pay together when either pays. Encounters with four left also recur infinitely often. From some point onward the three remaining siblings in these cases first pay one at a time, meaning exactly one at their first subsequent use. The [living-sibling law](../WHY-EIGHT-20261215-001/design.md) gives the same result. A single permanent part in which everyone can meet gives probability zero to this combined event.

[Registered test](test.md) · [One continuing line](line.md) · [Exact short comparisons](children.json)

## One observation for the three laws

Start with eight. The record contains two unordered payer origins per payment. An origin is the payment that issued the name, with 0 for the seed. Track every possible starting payment. Follow the first subsequent payment using a member of its six. Two members used together end the trial. One member used with an outsider continues the trial with that very payment's new six. This specifies the whole trial even if other payments intervene. There is no step at which the reader chooses between several products or directs a payment.

An encounter with three means the *other* payer had exactly two living siblings immediately before the payment. The next payment using that older origin has that origin twice or once. This is observable because no new members are added to an old origin. Likewise with four, examine the very next use of the remaining three. The partner's birth need not precede the issue being followed. Both exist before their joint payment. Pending checks may overlap later meetings on the line. No hidden letter, location in a permission part, analytical collection or indication of future success is reported. In particular, encountering four can give rise to the very trio encountered next.

## Why the responses recur

Use the single mark at a time from the [line proof](line.md#a-counting-argument-for-a-growing-part), on each finite launch stopped at its exit. The probability-one conclusions include one continuing launch with a last restart. The mark then advances forever by the observed prescription. There are infinitely many encounters with tracked groups of each stated size. At most finitely many of its partners are untracked, a point needed for a statement about **all but finitely many observed encounters** on this line. Countably many finite launches suffice, so this argument chooses no future-conditioned transition.

Under the logical law, just before a payment from two different tracked groups their names can all pay with one another. A single shortening requires the remaining members to be mixed, with both letters present on every missing word. In particular, two remaining members have fixed odd sum. Their two orders give the same contribution to every other requirement. Reversing them together is possible while reversing just one with any outsider is impossible. They form a separate complete pair permanently until spent. Under the living-sibling rule this same change in permission is the direct rule of division. On either law the pair must pay together at its next touch. This touch occurs at a finite rank almost surely because every particular name has next-draw chance 2/N at population N. These are actual payments. No trial that ends without a payment has been counted. [Logical update](../EIGHT-MAKERS-20261211-001/proof/identities.md#groups-that-can-still-meet-one-another) · [Why the two local responses coincide](../RELATION-GROWTH-20261215-001/models.md)

After a tracked group of four loses one payer, the remaining three stay in the large part until their next use on the continuing launch. Each earlier encounter puts at most one such triple on the list awaiting its first use. By the touch bound in the line proof that list has size at most $T_n=O_\omega(\log(n+2))$ through n physical payments, even counting earlier failed trials. With $N=8+4n$ and current part size c, a double within any of these still waiting triples has conditional chance at most

$$
\frac{6T_n}{N(c-1)} .
$$

Use these actual prices at each draw while the launch is active and zero afterwards. They have finite sum on no exit, because c eventually grows at least as a positive power of n there. The stopped occurrence argument proves there are almost surely only finitely many such doubles. Every registered triple has a first use at a finite rank. Thus all but finitely many of these first uses are single. The limiting conclusion allows a double within a triple on any given finite trial. No independence of delayed responses has been used.

## Why one permanent part fails

For this comparison deal separately with **each** trial from each possible starting birth. It ends on a double in its mark. Until that happens the same exponential bound on the number of marked touches gives at most $O_\omega(\log(n+2))$ pending pairs through rank n. Each pair is the result of some encounter with three. With one permanent part, the chance at a draw of any of these pairs paying together is at most $2T_n/[N(N-1)]$. The sum is finite. Consequently on this trial there can be only finitely many such actual paired payments. Take the countable intersection for every starting birth. A rule allowing every pair can give endless lines and indefinitely many encounters with three, yet almost surely **no** line with the stated repeated paired payments. For one waiting pair starting at size s the chance of a joint payment at its very next use is at most $1/(2s-3)$, from one favorable pair among at least that many touching it. The bound on all pending checks avoids any bias from waiting for multiple outcomes.

## Two finite records

Write each payment as its two origin numbers. Keep the original weighting of uniform eligible first name then uniform legal partner. In each row every living name is eligible and outside competitors are included.

**One use of each size on the same line.** The record

~~~
(0,0) (0,1) (1,2) (1,3) (1,4) (1,1)
~~~

uses the line from payment 2. At payment 4 the other payer comes from four, at payment 5 from three. Payment 6 spends those two remaining siblings together. A literal choice is (1,2), (3,9), (10,15), (11,21), (12,27), (13,14). The relative order of slots is unobserved. The first five payments cost 27/24035 in all three laws. The next factors and totals are

| Law | Sizes before last payment | Chance of the last pair next | Chance of the entire origin record |
| --- | --- | ---: | ---: |
| Logical | 2,26 | 1/14 | 27/336490 |
| Living siblings | 2,26 | 1/14 | 27/336490 |
| One permanent part | 28 | 1/378 | 1/336490 |

All three laws admit the record. Compulsion on eventual use does not imply a prompt payment. Seeing two siblings pay together reveals what occurred. Inferring that they had no other partner also uses the permission law.

**A separate distinction between the two successful laws.** Now take

~~~
(0,0) (1,1) (0,1) (0,1) (0,1)
~~~

The first four cost 3/836 in every model. At 24 names, two remain from origin 1. The sibling rule has already separated them. The logical rule permits the fifth pair, as does the single permanent part. The next price is 2/69 in these two, giving 1/9614 for the full record versus zero on living siblings. In literal names (5,13) follows (1,2), (9,10), (3,11), (4,12). The refusal is on two living inputs.

The initial double inside origin 1 matters. Its issue 2 is still intact. Write R for the remainder of 1. The original double permits R to be constant when issue 2 is mixed even. Keep it mixed even. In each later payment between 0 and 1, any restoration of R then meets that disjunction. Keep the surviving original names mixed and each new six mixed. The total parity can be adjusted in another fresh six. The two restorations of each pair and the proposed final reversal are thus possible at one setting of the remaining letters. This is why shortening to two need not force separation here. An observer who knows only that two survived in that birth would lose this distinction. The example uses a double. It does not prove that this distinction recurs on the particular uninterrupted line.

## Reproduce

[Forward replay](children.py) starts at the actual eight and projects the allowed extensions, finding every permitted pair by the common-setting test on missing words. It runs the ordinary mechanisms from their own starts. Each charge uses both possible first names and all still living choices of slots with the recorded origins. The three-payment pilot in both examples and every model took 0.02 s. The full check was estimated below one second and took 0.03 s at 13,892 KiB under a 512 MiB limit.

~~~sh
r=research/LOST-ORIGINS-20261215-001
prlimit --as=536870912 -- python3 -B "$r/children.py" | cmp - "$r/children.json"
~~~

**Limit.** The first meeting between families requires both old parity possibilities in the logical law and supports both on its own new issue. A carried compulsory pair is a separate consequence. Its two members cannot rejoin the line. A daughter six comes from their payment with fixed even support, independently of the earlier alternatives outside it. This follows because the pair has just 01 and 10 as missing words independently of the rest. The [two-filling rule](../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything) requires a mixed even six. Repeating the obligation therefore supplies no return of a choice along this separated part. The theorem neither stores an arbitrarily rich answer in a fresh six nor shows that the full system is unable to organize other uses.
