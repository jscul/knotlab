# Each name eventually closes under uniform paying pairs

The local rule reads exactly the same unordered knots as its predecessor. Every singly held pair can write with one fresh name. Every reachable old closing uses two singly held pairs and the outer pair is absent. The all-three final is unreachable, since all triples whose pairs have already met are already written. Consequently a fresh write has exactly one paying key and an old write exactly two. Counting keys changes no finite admissible roster or finite admissible sequence. In particular every schedule can continue and has infinitely many distinct names. [Finite-state induction](../ROUGH-WEAVE-20261206-001/referee/retirement.md)

Suppose a specified finite sequence of physical writes has k old closings. At its successive pre-states write F for the number of fresh writes and C for the number of distinct old closings. Its probability under uniform payers divided by its probability under uniform written knots is

\[
  2^k\prod_{\text{pre-states}}\frac{F+C}{F+2C}.
\]

Every factor is positive. The almost-sure behavior of an infinite sample requires its own argument.

At n written knots, let N be the number of singly held pairs. We have N≤n+2 and C≤N. Thus the complete menu has M=N+2C≤3(n+2) paying keys. At most eight slots touch one open name x. Two are fresh writes. An old closing that includes x is centered at x or one of its two singly held partners. Each of these three possible closings has two paying keys. For a set D of open names, at most 8|D| keys touch D.

Suppose a prescribed move stays available until a write touches D, and the move touches D. Before the first touch, its chance at that step is w/M, where w is one for a fresh write or two for an old closing, while the probability of any touch is at most 8|D|/M. A touch occurs almost surely because its per-step conditional hazard is at least 1/[3(n+2)], whose sum diverges. Summing over the possible times of the first touch, its chance to be the prescribed move is therefore at least w/(8|D|).

Start with any open name x. If its incident count is even, prescribe a fresh write on either of its singly held pairs, protecting x. Now x has an odd count. Call its two current singleton partners a,b. Prescribe fresh z on xa while protecting x, then fresh w on xb while protecting x,z. Now z and w have no common co-knotted neighbor other than x and do not meet each other. The incident count at x is odd and at least three. Prescribe the old zxw while protecting x,z,w. It stays available until one of these three names is touched. Counting both possible payments of the old closing, the chance of all prescribed outcomes is at least

\[
 \frac18\cdot\frac18\cdot\frac1{16}\cdot\frac2{24}=\frac1{12,288}.
\]

The first factor is omitted if x already has odd count. Each trial takes only finitely many steps almost surely. After a failed trial either x has closed or another trial starts. Conditional failure for j trials has probability at most (1−1/12,288)ʲ. Every individual x therefore closes at finite age almost surely. Applying this at each successive birth, all names close almost surely; all resulting links are finite rings and every co-knotted pair is eventually held twice.

For a finite set S of names, take a stage after all have closed. The surviving selvage is a connected cycle disjoint from S. All future names attach to that cycle or to its descendants on further selvages. They lie in its component after deleting S, and only finitely many earlier names remain outside that component. This proves one end under the new weighting. The previous three-color construction then supplies a whole allowed assignment at which each name can be flipped by a finite change, since every name has finite final degree. This proof makes no assertion about exponential or polynomial step-ball growth. [Underlying finite-change construction](../ROUGH-WEAVE-20261206-001/referee/retirement.md)
