# Which later returns can inherit an earlier release?

Neither clock can contribute a parent, even indirectly, to a pure return of the other. Nor can a descendant of the earlier release and a pure member of the other clock be immediate parents of one birth. The two releases can have common descendants farther on. An edit of the initial source preserves every pure return in both clocks while changing the amount those returns produce and the number of common births one step after their first meeting. These statements hold for parity and not-all-equal.

## The ancestry obstruction in both directions

Use the ordinary 21-knot source. A physical birth of size \(h\) is a finite connected set of \(h\) points in the tree of nonretracing walks on the original meeting pairs, up to a change of lift preserving the original roles. Each connected deletion of one point is a parent. Thus the ancestors inside any one lift are precisely its connected subsets. In particular the ancestors of a straight interval are its consecutive subwords. This identification includes every branched intermediate birth. [Physical source and exact parents](../../GENERATORS-20261120-001/meeting.md#one-physical-source-one-reader-arbitrarily-many-releases)

At spacing \(S=8\) or \(12\), take a periodic word with \(i-1\) ordinary marks \(b_0\) and one exceptional mark \(b_1\) in each period \(Si\), \(i\ge2\). A fresh release consists of all phases of size \(2Si\). All phases continue at every larger size. The longest consecutive word shared by two different spacings is 13. Without a mark the shorter spacing allows at most seven points. At a common mark the words agree for six steps in each direction, then one reads a new marked excursion and the other a neutral one. The incident original roles also fix the direction of traversal. [Packet definition](../../GENERATORS-20261120-001/nested.md) · [Sharp overlap and its attaining unions](../../RETURN-AND-REVISION-20261212-001/rhythm/proof.md)

Let \(X\) be any phase of a fresh release of size \(u\), and \(Y\) any pure phase of the other clock of size \(h\) at its launch or afterwards. In any birth \(Z\) descended from both, lift \(X,Y\) inside \(Z\). Their intersection is an interval of at most 13 points. Hence

\[
 |Z|\ \ge\ u+h-13.
\]

Since \(u\ge32\), this excludes \(Z=Y\) and excludes every immediate child of \(Y\) from the common descendants. In the latter case \(Y\) would be one parent and a descendant of \(X\) could be another, even in a birth with three or more parents. Any proposed route through earlier mixed births is an ancestry chain from \(X\) and satisfies the same bound. Conversely, over all phases the bound is sharp. End \(X\) with the common 13-point word and start \(Y\) with it. The joined interval has two distinct actual parents, each retaining one of the two designated ancestries. Their child gives a joint output outside both pure streams. The argument applies with either spacing as sender and with any later release index as receiver.

At a common cut \(h\ge u\), even the observed separation from the foreign descendants has a lower bound. A witnessed step between two size-\(h\) births uses a common deletion parent, so their lifts can be matched on \(h-1\) points. Along \(r\) such steps at most \(r\) points of an initial copy of \(X\) can be lost. A pure \(Y\) at the end still shares at most 13, hence \(r\ge u-13\). This uses the source's actual witnessed relation. [Ordinary parent and witness identities](../../INFLUENCE-CONE-20261120-001/cones_proof.md)

There is a second obstruction within one spacing. A fresh phase contains exactly two \(b_1\)'s at consecutive exceptional occurrences, \(Si\) steps apart. In another registered period \(Si'\) every pair of consecutive exceptional occurrences has separation \(Si'\). Thus one release cannot enter a different index even on its own clock. The continuing pure copies of its own index do retain their two true end-deletion parents. A mixed descendant containing both spacings cannot enter any later pure return on either clock.

## Counts in the fixed source and under a change of preparation

For any connected representative \(C\), each unused meeting from one of its points gives one child extending it by a point. Its fresh supply is

\[
 f_H(C)=2+\sum_{x\in C}(\deg_H(x)-2).
\]

The occupied meetings use \(2(|C|-1)\) incidences. At this source the number left over funds exactly the one-point extensions. In particular the supply at a later pure return is fixed by its own word and the prepared original meeting pairs. No payment from a previously produced foreign descendant is an input to this formula. The original funds support every ordinary step, and the minimum degree is two. Holding back a required birth removes part of the prescribed growth. Under a fair serial delivery of the fully allocated parent map one may deliver either finite packet first. Its complete ancestry is finite and lacks every phase of the other release. Either prefix can then be extended in parent order. Serial positions may change, while age, counted in parent steps from the originals, and eventual paid amounts agree. [Supply formula](../../GENERATORS-20261120-001/meeting.md#the-mixed-birth-and-the-future-of-its-parents) · [Scope of serial delivery](../../ROUND-FREE-20261119-001/round_free.md)

For a matched preparation delete \(b_2\) and its two original witnesses. Give each remaining original as many loose distinctions as its remaining candidate degree. This removes one original loose distinction at each of \(s,t\), in addition to the deleted holdings and their incident distinctions. The source changes from 21 knots and 60 distinctions to 18 and 50. The surviving candidate pairs have their original multiplicities. Every pair has one witness, there is no triple of pairwise candidates, all first pairs are funded, and every live original has at least two loose names. For parity, deleting any holder leaves all remaining holders connected to the exterior of loose names. Each surviving witness reaches at least one endpoint. This gives the full parity projection at each holder. For not-all-equal, any nonconstant assignment at one live original extends across its incident witnesses using distinctions at their other endpoints. Other witnesses have disjoint places and every other live original can receive opposite values on two loose names. If a witness was pinned instead, fill the other witnesses first, then the live originals by their loose names. The same source identification applies under both laws. [Lawfulness and the unused-return comparison](../../GENERATORS-20261120-001/meeting.md)

The full holdings still identify the precise marks. Every original retains a repeated meeting, and later knots never meet a parent twice. In the reduced candidate structure \(v\) is the unique degree-four role. Its degree-three neighbors are distinguished by the doubled-witness orientations \(v\to s\) and \(t\to v\). Of their common marked neighbors, \(b_0\) receives both doubled ends and \(b_1\) receives one from \(s\) and gives one toward \(t\). The directed neutral circuit fixes the other three roles. In the witnessed end with these original multiplicities erased, swapping \(b_0,b_1\) preserves all meetings and initial loose counts, hence also transports the subsequent ends. It preserves the index-two packet by a phase shift and changes the designated higher-index packet. The full physical reader is therefore material.

The connected sets avoiding \(b_2\) correspond exactly between preparations. Indeed a choice of lift of any one point fixes the lifts of every connected list of original roles, because there is just one neighbor of each permitted role. Thus the two preparations agree on all registered phase words, their deletion parents, the ages \(16j-1,24k-1\), and every earliest common birth. In the full preparation \(v,s,t\) have degree four and all other roles have degree two. The deletion lowers just the degrees of \(s,t\) among the retained roles. A size-\(2Si\) fresh phase has \(2i(S/4)\) copies of \(v\) and \(2i\) of each of \(s,t\).

| Fresh release | Full supply per phase | Reduced supply per phase | Lost children per phase |
|---|---:|---:|---:|
| Size \(16j\), spacing eight | \(16j+2\) | \(12j+2\) | \(4j\) |
| Size \(24k\), spacing twelve | \(20k+2\) | \(16k+2\) | \(4k\) |

The lost children each used one \(b_2\) extension at an occurrence of \(s\) or \(t\). The two pure periodic extensions survive.

**A change in common births.** Put \(m=16j,\ n=24k,\ H=m+n-13\). Every first common birth is a union of two release windows on their shared 13-point interval. That interval contains \(s,t\) once each. The union contains \(2j+2k-1\) copies of each, hence it loses exactly \(4j+4k-2\) children. Conversely, a full-source common birth of size \(H+1\) missing in the reduced source must contain \(b_2\). Its two release windows already use at least \(H\) points, none of this type. They must intersect on the whole maximizing interval. The one extra point is a \(b_2\) leaf, and deleting it recovers its unique \(b_2\)-free first common parent. Thus the number of common births lost at size \(H+1\) is exactly

\[
 \big((j-1)(k-1)+1\big)(m-12)(n-12)(4j+4k-2).
\]

This difference is paid for by the changed initial preparation. Both clocks release at the same ages and through the same parents in each preparation. These results concern ordinary ancestry and paid output. They supply no mechanism for one clock to reschedule the other.

## Focused exact replay

The checker reconstructs both original marked readings from physical holdings, including after reversing holder names and recoding every distinction. It verifies the full projected parity and not-all-equal relations on every original holder and compares the first three ordinary birth rosters under both laws. The rosters have \(12,24,56\) and \(10,17,34\) births in the two preparations. The first \(v,s\) birth receives six fresh distinctions versus five, while \(v,r_1\) receives four in both. The all-phase calculations then use the identified walk representation for indices two through six of each clock. They check the full-window and one-deletion obstructions in 25 ordered pairs per direction and the within-clock obstruction for 40 further ordered pairs. The two orders of the size-32 and size-48 releases both pass an explicit end-parent check.

For \(j=k=2\), all 1,440 first common unions of size 67 were rebuilt. Adding the third mark at every available opening for it produced exactly 20,160 distinct lost common births of size 68. The enumeration compared their entire occurrence trees rooted at the unique \(b_2\), preserving the actual original roles. The pilot checked 20 first unions in 0.14 seconds. The full run took 0.77 seconds with 54,988 KiB peak memory. Run the command from the repository root and append `--pilot` for the small cut. [Runnable check](check.py) · [Exact results](results.json)

~~~sh
timeout 30s prlimit --as=268435456 --cpu=25 -- .venv/bin/python -B research/MEETINGS-AND-RETURNS-20261212-001/clocks/check.py
~~~
