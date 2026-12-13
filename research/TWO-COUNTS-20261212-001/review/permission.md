# Which meetings survive a specified birth?

The following criteria give the entire next meeting menu from the **reduced incidence description** and the pair \(i,j\) on which the birth takes place. They also exhibit a physical refusal for two old proposals whose paths share no site. The description is additional information. Deriving these decisions on unrestricted histories from the two measured matrices alone remains a separate problem. [Reduction](../reduced/question.md) · [Physical two-completion rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

At a \(C\) site of arity \(a\) the even local words are available except for \(0\) and the changing mask \(c\), which can coincide. A 1 in \(c\) indicates a port changed by global complementation. A three-place \(C\) necessarily has \(c=0\). A \(P\) site admits its full prescribed parity class. Values on a \(C\)-to-\(C\) link are opposite in the two sites' coordinates. All other links carry equal values. Every unmarked branch can be filled at either specified attachment bit. A branch leading to one marked name can be filled once so that flipping both the name and its attachment works. This follows by choosing a two-place flip at each table along the branch, matching the two orientations successively, and extending unchanged offshoots. These two orientations permit either base value at the attachment.

## A fresh and an old name

Any two of the six fresh names can meet. An old name \(k\) in a different pre-birth component cannot meet a fresh one. For \(k\) in the acting component, let \(v\) be the meeting site of the three paths from \(i,j,k\). All six fresh names can meet \(k\) unless one of the following holds.

- \(v\) is a \(C\) of arity three.
- \(v\) is a \(C\) of arity four and its one unused port changes under complementation.

Indeed a flip of \(k\) and one fresh letter changes the fresh parity. Undoing the birth needs both old \(i,j\) orientations at each of the two \(k\) settings. This requires a full four-word parity class on \(i,j,k\) at one old exterior. Conversely any such class supplies the required old co-flips. Take the other five fresh letters mixed and fit their parity. At the meeting site the required four orientations run through a full parity class on its three marked ports. A \(P\) accepts them. At a \(C\) the unmarked ports must differ from the restrictions of both holes. With no unused port this fails. With one it fails exactly when the two restrictions differ. With two or more, choose a word outside the two restrictions. Each marked arm can match either base bit and carry its flip while keeping all off-arm names unchanged. [Relation to the three-name common count](../transfer/proof.md#what-this-determines-after-one-birth)

## Two surviving old names

An old proposal on \(k,l\) survives exactly when its path and the path for \(i,j\) support both flips independently at one exterior. Endpoints here are four distinct names. An old pair already in another component is unaffected and two names in different old components cannot acquire a meeting through this birth. Work below in the same component. The part of the reduced tree spanned by the four leaves has either one four-way site or two three-way sites joined by a segment. Each offshoot disjoint from those four leaves needs only one filling at its chosen bit. [Joint-permission criterion](../../READ-THE-NEXT-SIX-20261212-001/criterion/proof.md#predicting-joint-permission-before-any-birth)

**One four-way site.** There is a refusal exactly at a \(C\) of arity four with one changing port in each proposed pair. At the central site the two pair sums can take two combinations of the prescribed total parity, and both orientations in each pair are required. With at least one unused port, choose a setting matching at most one hole on the unused ports; if the hole restrictions coincide, choose a different setting. At least one combination of pair sums survives. With no unused port at a \(C\), the pair sums must agree. The zero hole excludes the two equal-letter pairs. The other hole also excludes two opposite-letter pairs exactly when it has one changing port in each pair. All four arms can otherwise be filled at the central bits chosen. A \(P\) always permits the two independent flips.

**Two three-way sites with both paths traversing their joining segment.** The proposal survives exactly when both three-way sites pass the fresh-and-old three-port test above. At each end the two independent flips range over all four local orientations of the prescribed parity. At each interior site the two paths use the same two ports, so both act by the same local flip. Choose one admissible two-orientation witness there and propagate a base value along the segment. The accepting three-port table at the far end can fit either arriving bit. The four separate marked arms now extend independently. This construction works also with opposing coordinates on a direct \(C\)-to-\(C\) link.

**Disjoint paths.** Here the first pair turns at one three-way site and the second pair at the other. The joining segment remains unchanged in all four orientations. At either end, call its port entering this segment \(z\). The two marked ports must flip at a common setting of \(z\) and of all other ports at that site. The admissible \(z\) values are both bits except in the following cases, when only 1 works.

- The site is \(C\) of arity three.
- The site is \(C\) of arity four, \(z\) is nonchanging, and the one other unused port changes.

For a \(C\), the joint setting of \(z\) and the other unused ports must avoid the restrictions of \(0,c\). With \(z=1\) there is at most one restriction to avoid, and the three-place case has \(c=0\). At \(z=0\) the two cases listed exhaust the ways the restrictions can cover every assignment. At a \(P\) either \(z\) works.

At an unflipped interior site of this segment, **both** incident segment bits are prescribed but only a single ordinary local row is needed. Every bit pair works, except that \(00\) fails at a \(C\) of arity three or at a \(C\) of arity four whose two unused ports both change and whose two segment ports are nonchanging. At arity four there are two completions of each path setting by parity. Both can be removed only when the two distinct holes agree at the two prescribed positions and differ in both unused positions. At arity at least five there are at least four completions.

Thus disjoint paths give a refusal exactly when **both ends require 1, all links of the segment join \(C\) to \(C\), and every interior site forbids \(00\)**. Requiring 1 at the first end sends 0 across an opposite link. An interior site forbidding \(00\) must then send 1 onward. This contradicts the required 1 at the far end. If one endpoint is free, one can propagate from the other end because every interior site admits both choices of any single entry. If both ends are fixed but an interior site accepts all four pairs, propagate inward from both ends and join there. Any intervening \(P\) accepts all four. This argument covers a single opposite link with no interior site.

### A physical disjoint-path refusal

Number the seed \(U\) from 1 to 8 and the outputs of birth \(n\) from \(6n+3\). In the order shown write

\[
(1,2),(3,4),(5,6),(7,8),(21,27),(9,10),(11,12),(13,14),(45,51).
\]

The first four outputs are \(V,A,B,C\), each made from a pair of \(U\). The fifth joins \(B,C\). The next three outputs \(D,E,F\) each use a pair of \(V\). The ninth joins \(E,F\). The two exhausted knots \(U,V\) each have three invariant ports. At \(U\) the outer branches lead to \(A\) and the joined \(B,C\) part. At \(V\) they lead to \(D\) and the joined \(E,F\) part. The central two-knot block requires opposite values. Each simple outer branch has a loose six admitting both port values. Each joined branch has two loose fives at odd incidences and a loose six, so either boundary value can be fitted by the block parity. The three-port tables admit \(011,101,110\). These data give a nonempty terminal missing set, hence every physical prefix was legal by the two-completion rule. No numerical run is needed.

Propose \((15,22)\), one name from each outer branch at \(U\), and \((39,46)\), one from each at \(V\). Each proposal alone forces 1 at its own end of the middle block and can be completed. Their paths are disjoint, yet the two required 1s cannot be joined. After taking either proposal the other still has both its names and is refused.

## More than two disjoint old proposals

There is also an exact tree test for any finite family of disjoint proposals on currently available names. In each component mark their paths. At a site \(v\), let \(L_v\) be the binary span of the port-flip vectors contributed by those paths. At \(P\), keep its usual parity table. At \(C\), remove the two cosets \(L_v\) and \(c_v+L_v\) from its even table. A local base row now survives precisely when every combination of the specified flips works there. Pass the two possible boundary values up the tree, retaining a value when some surviving local row fits it and all its independent child branches. Respect opposition on \(C\)-to-\(C\) links. A root row exists exactly when all the proposals can be taken together. Indeed a global base row then realizes all prescribed combinations with fixed external settings, since each shared bit is toggled consistently throughout. Conversely every joint witness restricts to such local base rows. This test requires the incidence description and the named proposals. It does not assume that separately successful local settings can always be glued.
