# Every finite cutoff has a positive chance of no return

For each fixed \(D\geq1\), there is a finite legal list after which **no continuation** can register a marked \(E_6\) of age at most \(D\) from the starting \(E_6\). In particular the [mean above one at \(D=2\)](proof.md) gives survival probability strictly between zero and one for that truncated family. Without the cutoff at least one return occurs almost surely. A single prescribed infinite order can avoid all returns.

Write \(P(h)\) for a separate part consisting of a mixed four \(A\) at age \(h\) and a mixed six \(B\) at age \(h+1\), of combined odd parity. The four are the surviving members of an earlier issue. Write \(R(h)\) for a separate part consisting of a singleton of age \(h\), a mixed five of age \(h+1\) and an unmarked mixed six, again of combined odd parity. The five are also a remainder. A first double of the original marked \(E_6\) produces exactly \(P(0)\).

## Three services of each part

From \(P(h)\), double two of \(B\) for \(I\), leaving \(B'\) of size four. Double two of \(A\) for \(U\), leaving \(T\) of size two. At this point the complete missing relation requires \(I,U\) mixed, and

\[
 t+u+p(B')+i=1,\quad (t=1\ \text{or}\ u=0),\quad (M(B')\ \text{or}\ i=0),
 \qquad t=p(T),\ u=p(U),\ i=p(I).
\]

Each guard is the internal-double identity for a mixed group. Cross one of \(T\) with one of \(U\) for \(W\). Both orientations toggle \(t,u\) together. The only two toggled entries permitted by the first guard are \(00,11\). Thus \(t=u\), and \(p(B')+i=1\). If \(i=0\), \(B'\) is odd and must mix. If \(i=1\), the guard already requires it mixed. Every mixed word on \(B',I\) at odd total works. On the paying side, with surviving singleton \(x\) and five \(U'\), both orientations of the old \(U\) require \(U'\) mixed, and \(t=u\) requires \(x+p(U')+p(W)=1\). Conversely these conditions allow both orientations and all mixed \(W\). This is an exact product of \(P(h+1)\) on \(B',I\) and \(R(h)\) on \(x,U',W\). In particular the cross was legal. Its payers have different ages, leaving \(W\) unmarked.

No intact marked issue could have separated on these three payments. At the first double the part includes every jointly mixed choice on \(A,B',I\) of the required total, so \(I\) meets older names. Before the last cross \(U\) meets \(T\), and \(I\) can flip with a member of a mixed \(B'\) at fixed \(t=u=0\). After the cross \(I\) belongs to \(P(h+1)\). The original \(B\) and the new \(U\) have already paid.

From \(R(h)\), cross the singleton with a name of its five. Their ages differ. This leaves a mixed four \(A\) at age \(h+1\), the old unmarked six and the new unmarked six, at even total. Double two of \(A\) for \(H\) at age \(h+2\). Cross a member of the remaining pair with a member of \(H\), again for an unmarked issue. The same calculation \(t=p(H)\) applies. The two unmarked sixes together have odd total and separate from the other names. What remains is exactly \(R(h+1)\). The two unmarked sixes support every needed assignment of their combined parity. \(H\) could not have registered before the legal cross used it. [Birth identities including the double guard](../../EIGHT-MAKERS-20261211-001/proof/identities.md#groups-that-can-still-meet-one-another)

## Paying the finite schedule

After the initial double and \(j\) rounds there is one \(P(j)\), there are \(j\) separate copies of \(R(j-1)\) when \(j\geq1\), and all other parts have no marks. To advance the round apply the three services in \(P(j)\) once and the three services in each pre-existing \(R(j-1)\) once. The new \(R(j)\) from \(P(j)\) waits for the next round. All actions in one part allow every action specified in every other part. Through round \(D\) this takes

\[
 L=1+3D(D+1)/2
\]

family services. Choose one legal payer pair per listed service. At family size \(6+4j\) a specific pair in a part of size \(s\) has probability \(2/[(6+4j)(s-1)]\). In particular the probability of completing the specified family order without extraneous family work is at least

\[
 \prod_{j=0}^{L-1}\frac{2}{(6+4j)(5+4j)}>0.
\]

The global drawing allows arbitrary service of unrelated families throughout. At the end every part has at most one name of age below \(D\), and no intact marked issue of age at most \(D\). Those parts can never rejoin, new marks require two equal-age payers, and ages strictly increase. This proves the permanent exclusion for this cutoff. At \(D=1\) the first four services already suffice. Grouping symmetric choices gives probability at least \((15/45)(6/91)(12/153)=8/4641\) for this first exclusion.

By adding one round at a time these same finite schedules are prefixes of one infinite legal order that never registers a marked \(E_6\). Unmarked separated families can also take any desired intervening work. The price proved above is for each finite schedule. The [almost-sure return on a freely drawn line](proof.md#fresh-independent-families-and-the-unbounded-count) gives that infinite avoidance probability zero.

The [physical replay](avoid.py) begins at the eight-name knot and redeems the starting six on the sixth seed payment. It checks the allowed menu at each listed service against the physical knot incidences and the complete missing-word description. It compares every word on each recorded four-and-six or singleton-five-and-six part with the formulas above, and checks the parts that have become wholly unmarked. The depth-one pilot took 0.04 seconds and 17,236 KiB. At depth four the 31 family services and 70,656 local word checks took 0.08 seconds and 17,620 KiB under a memory cap of 800,000 KiB. Run from the repository root with

    python3 -B research/RESTARTING-SIXES-20261214-001/supply/avoid.py --depth 4
