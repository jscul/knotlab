# Every name closes in finite time

Start with one ternary knot. A pair is singly held if it occurs in exactly one written knot. A fresh write is available on every singly held pair. An old write at \(x\) takes its two singly held partners \(a,b\) when \(x\) belongs to an odd number of knots at least three, \(a,b\) have never been co-knotted, and their only common co-knotted name is \(x\). The separate permission for an unwritten triple with all three pairs singly held requires the count test at all three names. The weighting is uniform on distinct eligible written triples. The proof concerns this law on actual names.

## Finite rosters and their possible words

At the seed, the singly held pairs form one simple cycle. A fresh write on \(ab\) puts a new name between \(a,b\) on this cycle. An old write on \(ax,xb\) replaces those two pairs by the previously absent \(ab\), removing \(x\) from the cycle. The other incidence lists are preserved. The link of a name records the pair of other names in each of its incident knots. It is a simple path until the name leaves the cycle, at which point its link becomes a simple cycle. Future writes use only names on the singly held cycle and fresh names. In the literature these two operations grow a triangulated disk. This invariant follows by gluing one new triangle along one boundary edge or along two consecutive boundary edges with the third absent.

Every triple whose three pairs occur is written. Initially this holds. The one new name of a fresh write has exactly two neighbors at its birth. An ordinary old write adds just one previously absent pair \(ab\), and its only common neighbor is \(x\). These checks account for every newly formed three-clique. Consequently the all-three-singly-held permission always finds its triple already written. The cycle survives at every finite age. In particular there is always a fresh offer.

The seed admits a proper coloring by three colors. A fresh name takes the color absent on its paying pair. At an ordinary old write the link path at \(x\) has as many links as \(x\) has incident knots. The two colors other than that of \(x\) alternate along this path. Its odd length makes its endpoints different colors, so the added knot preserves the coloring. This constructs one coloring on the union with no later recoloring.

Each written triple has exactly the six mixed binary words satisfying not-all-equal. Each unwritten triple has all eight words. With three distinct colors, each mixed word extends by assigning a bit to each entire color. For a triple using one or two colors, free the repeated color name by name and put opposite bits on the other two colors. Choose the singleton's color to match its bit if present. For an unwritten triple using all three colors, choose two names whose pair is absent. Assign their two entire colors 1 except for these two names, which take 0. Give the third color 0. Every written knot has a 0 from the third color and at least one 1 since the exceptional pair is absent. This realizes the word \(000\), and complementation gives \(111\). The assignments apply to the entire union. This is the signed extension argument in the [nine-value weave proof](../../../proofs/WEAVE-MEMORY-20261206-001P/WEAVE-MEMORY-20261206-001P-P001_nine_values/proof.md).

## Uniform chance of closing a specified name

Write \(n\) for the current number of knots and \(L\) for the number of singly held pairs. Each step changes \(L\) by one and initially \(L=3,n=1\). There are exactly \(L\) fresh writes and at most \(L\) old writes. Thus the total menu has at most \(2L\le 2(n+2)\) entries.

An open name belongs to at most five offers. Two are fresh writes on its two single pairs. Any old write that uses it is centered there or at one of its two neighbors on the singly held cycle. Closed names belong to no offers.

Suppose that a designated write is available and remains available until some write touches a protected set \(D\) of at most three names. Suppose also that the designated write touches \(D\). At every step before a touch its selection probability is \(1/M\), where \(M\) is the current menu size. The probability of any touch is at most \(5|D|/M\). A touch occurs almost surely, since its stepwise conditional hazard is at least \(1/[2(n+2)]\) and these bounds have divergent sum. Summing the two probabilities over the possible times of the first touch proves that the designated action wins the race with conditional probability at least \(1/(5|D|)\). This argument allows arbitrary intervening writes away from \(D\).

Start a trial with an open name \(x\).

1. If its incident count is even, prescribe one fresh write on either of its two single pairs, protecting \(x\). Its count is now odd.
2. Call the two current single partners \(a,b\). Prescribe a fresh \(z\) on \(xa\), protecting \(x\).
3. Prescribe a fresh \(w\) on \(xb\), protecting \(x,z\).
4. Prescribe the old write \(zxw\), protecting \(x,z,w\).

After the two opposite-side fresh writes, the neighbors of \(z\) are exactly \(x,a\), those of \(w\) are \(x,b\), and \(a\ne b\). Their pair is absent, the sole common neighbor is \(x\), and \(x\)'s count is odd and at least three. The requested fresh action is always the one on its specified payer with a new name at the actual step. Each designated action remains available until a protected name is touched. Which side is designated first belongs only to the proof.

A trial with at most four races closes \(x\) with probability at least \(15^{-4}\) conditional on its starting roster. A failed trial ends at its first undesired touch. If that touch has already closed \(x\), the desired outcome holds. Otherwise start another trial immediately. Each race lasts finitely many writes almost surely. The probability of \(j\) unsuccessful trials is at most \((1-15^{-4})^j\). Thus \(x\) closes after finitely many writes almost surely. Apply this to the countably many successive names, conditionally at their birth. Every name has a finite even incident count at closure and a finite link in the union. Every pair that appears is eventually held twice. All finite-radius co-knotted balls are finite.

## One end and finite changes of a whole state

There are infinitely many names, since each finite roster has a fresh offer and \(L=3+F-C\ge3\) for \(F\) fresh writes and \(C\) old writes after the seed. For a finite set of names \(S\), take a stage after every member has closed. Its singly held cycle misses \(S\) and is connected. Every subsequently appearing name attaches to that cycle or its descendants. All names born later therefore lie in the component of this cycle after deleting \(S\). Only finitely many names lie outside this component. This proves one end of the co-knotted graph almost surely.

An explicit solution also witnesses finite variability at each name. Assign two color classes \(A,C\) the value 0 and \(B\) the value 1. An individual \(A\) or \(C\) can switch alone, since the two other colors already disagree in each of its incident knots. For an individual \(B\), switch all of its finitely many \(C\)-neighbors to 1, then switch that \(B\) to 0. The first change preserves every knot because its \(A,B\) values are opposite. At the second change each knot touching this \(B\) has \(A=0,C=1\). This supplies the finite-source condition at this one solution on the infinite union.

The almost-sure claims use the specified weighting. A permitted order can keep adding fresh names to one side of a chosen name indefinitely. The pair-based growth rule also supplies the disk invariant. The random metric growth asks an additional question about this law.
