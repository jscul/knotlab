# The first retirement reveals something about the role just spent

There are two reachable histories with the **same complete unmarked present**, the same number of names in the paying part, and the same opportunity to spend a member of the newest six. Draw every subsequent birth freely, uniformly among eligible first names and then legal partners. At the payment of the last name of the original six, keep only the issue and its current part. The probability that they form one separate mixed even six differs strictly between the two histories. The test uses neither the previous mark nor the number or order of payments. [Predeclared observation](design.md)

## A common starting relation

Pay one seed pair. Its remaining six and its fresh six mix and have an odd joint total. Three disjoint crosses between two ordinary mixed sixes leave two mixed triples and issue three whole mixed sixes. With any even \(K\ge 8\), repeat this expansion to get \(K\) whole sixes and \(2(K-2)\) triples, all mixed at a single total parity. In one of the sixes take two disjoint doubles and cross between their issues. The two unused original names \(T\) now satisfy \(p(T)=1\) or \(p(V)=0\), where \(V\) consists of two mixed fives and a mixed six. Within \(V\) perform \(3K\) further crosses, alternating a cross of the two fives with a cross of the two resulting sixes. This leaves \(3K\) fours, two fives and a six. Each cross toggles the parity offset in the condition on \(T\). Their even total returns the offset to zero. These formulas and the seed construction follow from testing both old assignments at each birth. [Guard calculation](../../CROSSED-RETURN-20261214-001/marked/proof.md#constructing-one-common-relation)

Take two last payments in either order. One redeems \(T\), issuing \(G\). The other crosses a member of each of two other ordinary full sixes, issuing \(Q\). Match their receipts by payer and slot. Even the physical collections of eight-name knots match under this renaming. The complete missing relation now has overall fixed parity, mixing on every ordinary group and on \(G\), and the single additional condition

\[
                          p(G)=0\quad\text{or}\quad p(V)=0.
\]

The substitution is \(p(T)=1+p(G)\). The ordinary groups outside \(G\cup V\) form a set \(B\) including \(Q\), the two shortened fives, \(K-3\) remaining whole sixes, and the \(2(K-2)\) triples. The sizes are

\[
                  v=|V|=12K+16,\qquad b=|B|=12K-14,\qquad s=6+v+b=24K+8.
\]

All names are in one permission part. Each can flip with an ambient triple name by keeping the unaffected part of each queried mixing group mixed, setting \(G\) even for a flip in \(V\) or setting \(V\) even for a flip in \(G\), and fitting the total on a spare ordinary group. The physical menu theorem then gives every pair. Every earlier prefix is legal by pulling back a final missing word, and remains one part since physical parts cannot rejoin. The seed-to-cut tape uses \(6K\) payments and costs \(\prod_{j=0}^{6K-1}2/[(8+4j)(7+4j)]\) for any single specified ordering of the slots and groups. The two last-birth orders cost the same. The chances that the next draw pays exactly one of the six with an older name are both \(12(s-6)/[s(s-1)]\). [Physical menus](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md)

## An upper bound for return to a separate even six from the guard

With \(G\) the initial mark, the first free draw crosses \(V\) to \(B\) with probability

\[
                          c_K=\frac{2vb}{s(s-1)}.
\]

On every one of these pairs the two backward assignments change \(p(V)\) while holding \(G\) fixed. They force \(p(G)=0\). Every mixed even choice of \(G\) can now be substituted at each viable exterior, so this **untouched** group becomes a separate mixed even six \(E_6\). A payment outside it can never intervene in its own future menu.

At its next three local draws, three disjoint doubles of its old names together have probability \(\eta=(6/45)(1/91)=2/1365\), allowing every choice of order. After the first and second payments its part sizes are 10 and 14. After the third it has three mixed sixes, with exactly one of their parities odd. These eighteen names form one complete part. The third issue is the new passive mark at the actual retirement and its part has size eighteen. [Three-double calculation and complete menus](../../CROSSED-RETURN-20261214-001/marked/passive.md#returns-from-a-separate-six-at-both-parities)

Consequently the failure probability of the primary event from \(G\) is at least \(c_K\eta\), whatever occurs on all other draws. Free service outside an independent part delays its draws and does not change the probabilities at local service.

## A lower bound from the ordinary six, through every possible wait

With \(Q\) the initial mark, track all the mixed ordinary groups in \(B\). At a given time these groups have sizes three through six. Their only interaction with the rest of their part is the total parity equation. All additional conditions fit one arbitrary predicate on the other names. Record \(W=\sum_G(|G|-2)\) over this collection and let \(g\) be its number of names, so \(g\ge3W/2\). Here \(W_0=6K-6\).

Here is the update for every actual draw. A cross of two tracked groups shortens both, requires each remainder mixed, and issues a tracked six. A two-name remainder is an independent opposite pair and contributes zero to \(W\). This cross raises \(W\) by two. A cross of a tracked group with an untracked name makes an analogous shortening and issues a tracked six, raising \(W\) by three. A double inside one group can put its remainder and receipt in the arbitrary predicate and costs at most four. All other payments preserve the tracked groups, including those occurring in other parts. The tracked groups that remain share one part because simultaneous flips in two different groups can keep their sum and mixing. When a division occurs, fix a word of any other independent factor to describe the continuing part. These are observational updates on the realized history. [Exact mixed-group updates](../../EIGHT-MAKERS-20261211-001/proof/identities.md#groups-that-can-still-meet-one-another) · [Original persistence estimate](../../EIGHT-MAKERS-20261211-001/names/proof.md#persistence-and-actual-releases)

At a draw touching the collection, the probability of an internal double in one tracked group is at most \(5/(g-1)\). Indeed a first name outside the collection can only cause a cross, while any first name in it can meet every other tracked name and has at most five partners in its own group. The same bound at a random next touch follows by summing the pointwise bound over the possible earlier draws that miss the collection. For \(W\ge L\ge32\) this chance is at most \(5/47<1/8\). At a good touch the quantity \(2^{-W/2}\) is multiplied by at most \(1/2\), and at a double by at most 4. Its conditional mean multiplier is at most \((7/8)/2+4/8=15/16\). Stop at the first crossing below \(L\). At every finite stopped index its expectation is at most \(2^{-W_0/2}\). A crossing has \(W\le L-1\), hence

\[
              \Pr(\text{ever cross below }L)\le 2^{-(W_0-L+1)/2}.       \tag{1}
\]

Until a double in its own original names, the remainder of \(Q\) is one of the tracked groups. At \(r=6,5,4,3\) remaining names, with part size \(a\), the exact chance of such a double conditional on a hit *at this cut* is

\[
                  \frac{\binom r2}{\binom r2+r(a-r)}
                  =\frac{r-1}{2a-r-1}.
\]

At any cut with \(W\ge L\) this is at most \((r-1)/(3L-7)\), since \(a\ge g\). Summing over all waits before the hit or exit bounds the chance of that double at this \(r\) before exit. Each original name is eventually spent almost surely, since its first-name chances sum to infinity over the growing global counts. On the event of no exit and no such double through the first four hits, all four are singles. Exactly the two remaining originals then form an independent opposite pair. Its eventual compulsory payment creates \(E_6\), at the passive renewal itself. Therefore

\[
       \Pr_Q(\text{first retirement outside }E_6)
       \le 2^{-(W_0-L+1)/2}+\frac{5+4+3+2}{3L-7}.                    \tag{2}
\]

The event in (1) is charged even if it occurs after the observed retirement. No restriction on outside work, the number of waiting draws, or the outside partner at a single appears in the scored event.

## A strict comparison and its scope

Choose \(K=2048,L=8192\), so \(W_0=12282\) and \(s=49160\). The bound (2) is at most \(2^{-2045}+14/24569<571/10^6\). Here \(c_K>49/100\), giving \(c_K\eta>717/10^6\). In particular

\[
               \Pr_Q(E_6)-\Pr_G(E_6)>146/10^6.
\]

All numbers in the inequalities use exact arithmetic. The finite large instance is specified by a formula and proved for every group by the updates above. The result uses no extrapolation from a computed example. At fixed \(K\) the first-role comparison has the same whole state and the same waiting hazard for each physical name. At a fixed future draw independent of the previous mark, the unmarked states can be coupled exactly. Here it is the freely attained retirement of the previous physical six that determines which issue is observed. The sole recorded observation is the local state at that issue. Permuting two ordinary fulls of \(B\) is a whole-state symmetry and couples their complete retirement laws, giving an interchangeable older control.

More generally, with \(L=4K\) the right side of (2) tends to zero as even \(K\) grows, while \(c_K\to 1/2\). Thus the limiting inferior of this one-generation difference is at least \(1/1365\). This is variation among finite preparations. In any one of them the earlier geometric forgetting bound still applies after many generations. The primary observation concerns two **different unmarked successor parts**. On the event \(E_6\) itself every name is marked, so it has a single current marked role. The separate question about conditioning on an identical complete new unmarked part requires a different test.
