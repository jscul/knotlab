# Pricing the first original double at any time

In the actual sixteen let \(D\) count how many of its two original fives ever pay a double before reaching their terminal opposite pair by single uses. Each five counts once. There is no cutoff on the actual family, waiting times, outside work or successive opportunities. Under uniform eligible first name then uniform legal partner,
\[
 \Pr(D>0)\le 0.43956258,\qquad \mathbb E D\le0.65157682.
\]
Thus with probability at least \(0.56043742\) no direct J return through the sixteen can ever occur, by the [original-double theorem](old.md). These prices bound entry to the necessary condition. A successful entry can have many distinct direct targets.

## What stays in the part

Mark either or both original fives. Also retain up to eight auxiliary ordinary mixed groups. Initially the auxiliary list is \(5,6\) for one marked five, or \(6\) for both. The full missing test takes the form of mixing on each retained group and an exterior predicate reading all those groups only through their common aggregate sum. It starts that way. Outside work preserves this form. For a single from a group the two orientations require mixing on its remainder, and the newly issued mixed six feeds the same aggregate. In a cross with an untracked outside name the rest of the test is the intersection of its two old sections; the aggregate enters these sections through the new issue's sum plus all the other retained letters. A cross between two retained groups gives the same update for both remainders. A remainder of size two is independently opposite and is retired. If an auxiliary group doubles, forget its issue and the whole remainder, leaving their predicate in the exterior. The initially marked groups persist until their first own double or retirement. When there are more than eight auxiliary groups keep only the eight largest. Dropped groups are ordinary actual competitors.

Every retained group has at least three members. At any one admitted aggregate value, members of different retained groups can coflip, as can two of the same group. This follows by keeping opposite values in the remaining letters of each participating group in the cross case, or taking two opposite payers in the within-group case. Each test can fit the aggregate. Thus all retained groups in a current state are in one full actual payment menu, also when the exterior has split since the last touch. [Ordinary group update](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#the-outside-contribution-to-that-menu)

## Bounding a retirement before any marked double

Let \(m\) be the retained population and \(x\) the unknown number of other names in their current part. At a service touching the retained groups, each of their \(\binom m2\) internal pairs has the same weight, and each of their \(m\) names has \(x\) choices of exterior partner. Ignore services not touching a retained group, allowing the exterior to change freely between touches. Condition on the prefix just before a draw and that it touches. Its expected continuation value is a convex combination of the internal-pair mean and the outside-single mean. The smaller endpoint is a valid lower bound without knowing \(x\); the same lower holds at the first such touch by summing over its time and prefix. If \(x=0\) only the first endpoint is used. A retained name has touch hazard two, so waiting for a touch loses no probability.

Give score zero on a first double within a marked five, one on the retirement of all marked fives, and zero on exhausting 120 retained-group touches without either verdict. The [finite recurrence](retire.py) applies the minimum of those means at every state and rounds each result **down** to an integer multiple of \(10^{-8}\). Lower scores from the proper smaller time horizon suffice by induction. This bounds a genuine retirement in the unchanged drawing, even if unobserved workers continue to spend elsewhere. Symmetry makes twice the single-five failure bound an upper bound on \(\mathbb E D\); independence is unnecessary.

| Original fives that must retire | Auxiliary cap | Touches allowed for retirement | Certified lower probability |
|---|---:|---:|---:|
| One specified five | 5 | 64 | 0.66468343 |
| Both | 5 | 64 | 0.54704112 |
| One specified five | 8 | 120 | 0.67421159 |
| Both | 8 | 120 | 0.56043742 |

Run \(\texttt{python3 -B retire.py 8 120}\) in this directory. The pilot at cap two and 14 touches took 0.02 s and 12 MiB. At cap five the run took 0.24 s and 27 MiB. The final run took 2.60 s and 102 MiB under a 30 s and 1 GiB cap. No transition frequencies are fitted.

## Paying for a specified first opening and its growing alternatives

Each of the at most two first original doubles supplies one whole physical six, even when it is not yet separate. Allow any waits. Score a return from that issue when its first three services are an internal double, a second double of disjoint remaining originals, and a cross between the two issues. Stop that candidate on any earlier touch with an outside name. Conditional on an internal first touch, six originals were available. Before the second internal touch, the ten names consisting of four originals and the issue belong to one menu. This is witnessed by the standalone table at any still viable entrance parity. If the second touch is the disjoint double, all fourteen names likewise belong to one menu, at either viable parity. Following the externally attached issue requires only its \(M\) test and its aggregate at fixed exterior. External work may restrict the aggregate but cannot delete part of a viable section. Hence choosing all original and issue names uniformly at an internal touch costs \(6/45\) and \(36/91\) for the last two draws. An outside hit can only reduce this probability. The actual pretype and the old meeting can further disqualify a physical candidate; this upper count grants the opening.

An alternative at the third touch pays the last two of the original six and has probability at most \((6/45)(1/91)=2/1365\). After those three old doubles the usual seven-service construction privately forces one issue odd to produce two whole even issues. Allow branching repeatedly in this manner. If each tested new issue is still untouched when the other issue to filter is selected, at most two can be registered at that selection, with a past-measurable complete prefix. The two possible third touches of the parent are disjoint. Even if all filters are successful for free, expected potential target count per initial six is at most \((24/455)/(1-4/1365)=72/1361\) for this mechanism. More liberally register **all three** issues prospectively at their birth, with no later freshness or selection qualifications. Each starts an actual fresh-six test with any positive saved outcomes a subset. This gives \((24/455)/(1-6/1365)=8/151\). Induction first through finite depth and then increasing depth permits arbitrary correlations, intervening work and retrospectively chosen branches. Multiplying by the expected number of first original doubles bounds the latter class by
\[
                    0.65157682\,(8/151)=32578841/943750000<0.034521 .
\]
In the liberal count, on the three-double route the first two issues remain untouched up to recognition at the third row. The registration can then be simultaneous for all three; the standalone ten/fourteen menu checks apply anew. The third untouched issue might actually be used for filtering and never pay a qualifying target.

This bound includes repeated divisions paid in the one actual family and counts targets through designated first-double issues. It does not cover different private preparations of that issue, subsequent new funding from payments on the old five's remainder, or a J formed using components of several suppliers. Giving every payment a fresh-six credit merely because an original double occurred somewhere earlier would not price these cases.

## A larger class under one tenth

Count every actual payment of two originals of one of the initial fives, including a later payment of its last two after an earlier double. Each five has at most two such payments. If it never had a double before reaching its separate opposite pair by three singles, discard that pair's redemption as a source of genuine targets for the original J. The three paid originals lie in nonprivate pieces at all later tests, so the [opposite-entrance argument](old.md#what-a-five-can-do-without-its-first-original-double) works regardless of the other five's internal doubles. On a changed original double in this same five the absent name is one of the two unspent pair members, so the redemption cannot be replayed. With a restored extra name the argument forces an opposite entrance on its whole separate family. A cross rival simply permutes the common tape, and a change using exactly one \(T\) name gives no sixteen-side rescue. Hence there are at most \(2D\) **actual** starting issues that need to be priced here. Each is registered at its payment; at that time the qualifying earlier double on its own five, possibly the current payment, is already known. Grant every such issue all its physical opportunities without first testing the causal watch.

For any registered six require its first two payments to be private doubles on disjoint originals as above. Until these happen an outside touch ends that registration. At their completion write \(T_0\) for the two remaining originals and \(I,H\) for the two whole issues. At the next touch allow every internal payment among the fourteen; an external touch ends this registration. At this third payment register *the new issue*, each whole issue among \(I,H\) which remained untouched, and, if neither \(T_0\) name paid, the issue of a future payment of the two \(T_0\) names together. The latter can wait through arbitrary work; register it only if and when that actual payment happens. No second registration is made for this possibility if they instead pay separately. A physical J is scored at this third payment only if it has the exact whole prepart and paid cross. For the upper bound grant the score on every \(I,H\) cross:

| Third type | Internal choices | Max immediate J | Max later registrations |
|---|---:|---:|---:|
| \(I,H\) | 36 | 1 | 2 |
| Within one of \(I,H\) | 30 | 0 | 3 |
| \(T_0\) with one of \(I,H\) | 24 | 0 | 2 |
| Both \(T_0\) names | 1 | 0 | 3 |

The eligibility at the third touch is tested on all fourteen. Their raw table after the two disjoint doubles has all pairs in one menu at either viable original parity. A common exterior may restrict which parity is possible while they wait. It cannot alter the conditional equal prices of the internal pairs. The registration rule therefore has expected child count at most
\[
 (6/45)(36\cdot2+30\cdot3+24\cdot2+3)/91=142/455 .
\]
Its immediate score has mean at most \(24/455\). On a legitimate opening in this test, the center's two names are the original survivors \(T_0\); it is not an assertion about all possible entrances to the exact target. A later registration is used at its actual issue or at the third touch when an untouched older issue is recognized. In the latter case that issue has not behaved privately yet and its table still has full mixing at each available parity. Conditional on the physical prefix each of these registrations has the same bound, even if their futures overlap or they share a menu. One may include duplicates as extra copies just for this upper calculation; each actual scored payment is counted at most once in the claimed result. Induction at finite depth and monotone passage give at most \(24/313\) expected scores per registration. With all the original-five starting issues above the bound is
\[
                2(0.65157682)(24/313)
                =97736523/978125000
                =0.099922323833\ldots .
\]
This permits third-touch releases through an old survivor, advance preparation in each of the three intact issues following three disjoint original doubles, the next issued six at a winning cross, and eventual redemption of the crossed six's remaining pair. Every competitor is retained at every step. The bound still requires the stated *first two* touches at each newly registered six. The initial sixes available to this count are the ones made by paying two originals of the same old five. A probability of ever meeting that prerequisite does not upper-bound the total count of J returns funded elsewhere.
