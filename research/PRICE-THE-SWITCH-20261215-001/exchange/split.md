# Which old parts can separate together on one payment

Take a reachable whole state and a legal pair \(a,b\). Write \(V=E\setminus\{a,b\}\) for the surviving old names and \(W\) for the new six. Write \(M\) for the old minimum matroid of rank \(k\). Other old permission parts continue independently. The following procedure classifies all simultaneous separations in the paying part under the literal birth law. It also gives a necessary bound on how much each newly separate old part could exchange with its exterior before the birth. [Exchange and uniform-tree presentation](proof.md)

## Cut the opposite-payer path

On the surviving names define the family

\[
 \mathcal C=\{S\subset V:\ S+a,\ S+b\text{ are both old bases}\}.
\]

This opposite-payer sector is nonempty by the prepayment meeting theorem. In the laminar presentation, an old quota \([l,u]\) on \(X\) gives the quota on \(X\cap V\)

\[
 [\,l-\min(\mathbf1_{a\in X},\mathbf1_{b\in X}),
     \ u-\max(\mathbf1_{a\in X},\mathbf1_{b\in X})\,].
\]

This intersection of the two requirements shows directly that \(\mathcal C\) forms a matroid of rank \(k-1\), including any fixed coordinates. Its connected components can be calculated before the draw. In the reduced uniform tree of the old paying part there is also a local description. Between the paying leaves all path incidences switch when going from \(S+a\) to \(S+b\); every other incidence is unchanged because the number of chosen names on its side is unchanged. Each traversed local node consequently has one selected path port in both orientations. The \(d-2\) off-path ports at a node of old local rank \(q\) must select \(q-1\). Conversely all such assignments extend in *both* opposite payer orientations, by propagation along this path. Off-path nodes retain their old requirements. Fixed new incidences may be substituted recursively.

## Reattach to the new six

There are two kinds of minimum after the draw, of weight \(k+1\) globally. A word with two selected members of \(W\) has surviving old support in \(\mathcal C\). A word with only one selected member of \(W\) has an old support \(D\) of weight \(k\). Let \(\mathcal D\) be the family of such old supports. It can be tested with the old complete missing table by requiring \(D\) and \(D+a+b\) there, with \(a,b\) otherwise unselected in \(D\). Mixing is automatic for one or two selected fresh members. For a larger fresh weight the reverse orientation with the smaller number of payer ones would yield an old missing word below weight \(k\). Thus these cases suffice. No calculation reconstructing the \(11\)-sector from the old bases is needed for this proof. The previous complete reconstruction is one available way to test it. [Old minimum and both payer orientations](../../KEEP-THE-BLOCK-20261215-001/scale/minimum.md)

For each component \(Q\) of \(\mathcal C\) let \(r_Q\) be its fixed basis count. Call \(Q\) exposed when some \(D\in\mathcal D\) satisfies \(|D\cap Q|=r_Q+1\). Then the post-payment parts are exactly:

* one part containing all six fresh names and every exposed \(Q\);
* a separate part consisting of each individual unexposed \(Q\).

This includes pre-existing independent parts, which stay unexposed. The acting part can leave many daughters. It can never unite two different \(\mathcal C\)-components in a daughter that omits \(W\).

For the proof contract a specified member of \(W\) in the new minimum matroid, retain one other member \(p\), and delete the other four. There are bases using the contracted member and \(p\), since \(\mathcal C\ne\varnothing\). Hence the rank stays \(k\) in this minor \(K\). Its bases using \(p\) are \(S+p\), \(S\in\mathcal C\), and its bases avoiding \(p\) are \(\mathcal D\). For any \(D\in\mathcal D\), the nonloop \(p\) can replace some \(y\in D\) in a basis. For example exchange \(p\) from a basis containing it toward \(D\) by symmetric exchange. Thus \(D-y\in\mathcal C\). Exactly one component of \(\mathcal C\) has an extra member in \(D\), the component of \(y\). An overfull \(D\) for \(Q\) gives a direct exchange \(p\leftrightarrow y\in Q\). This exchange lifts to \(W\leftrightarrow y\) by keeping the contracted fresh member selected.

Conversely each unexposed \(Q\) has exactly \(r_Q\) names selected in every new basis, in both sectors. No exchange can leave \(Q\). Every internal exchange of \(\mathcal C\) is present after the actual payment, by taking the same two fresh ones. All fresh names can exchange. This proves the partition and shows that each newly detached daughter preserves exactly its opposite-sector rank. In matroid terms one can recover the new bases by substituting \(U_{2,7}\) for \(p\) in \(K\): a basis using \(p\) receives any two fresh members in its place, and a basis avoiding \(p\) receives any one. If \(p\) is a coloop, \(\mathcal D\) is empty and \(U_{2,6}\) is a separate summand. Exposing several components may require distinct \(D\)'s; no single one-on-issue basis can overfill two of them.

## A separator bound before the payment

For \(Q\) newly detached in the old connected paying part, its old variation in minimum words satisfies

\[
  1\ \le\ \max_{B\in M}|B\cap Q|-\min_{B\in M}|B\cap Q|\ \le\ 2 .
\]

Equivalently this is the old matroid connectivity \(r_M(Q)+r_M(E\setminus Q)-r_M(E)\). Treating \(Q\) as a single binary sum without checking whether two ranks could vary would miss the upper case.

To prove the upper bound, use the reduced connected old paying tree, with fixed incidences already removed. At each node of the payer path, \(d-2\) side ports are left. If \(0<q-1<d-2\), all these ports and their hanging unchanged branches form a single component of \(\mathcal C\), as follows from the path-exchange construction. This group of leaves has only the two old path ports leading to its exterior. Summing the local equations throughout it cancels both ends of every internal connection, each of which contributes exactly one. The selected leaf count is a constant minus the number selected at the two exterior ports. In the opposite sector exactly one of these is selected. In the old tree all three counts zero, one and two are possible, since \(2\le q\le d-2\) and both exterior subtrees permit either incidence bit independently conditional on the two choices at the node. Thus the old variation is exactly two, with the opposite-sector count at its midpoint.

If \(q-1=0\) or \(q-1=d-2\), each remaining port is instead fixed on that side. Enter one hanging branch through this single fixed port. If the residual requirement there is nontrivial, its remaining branches form one whole component, all leaves on the far side of that one old port. Otherwise every further port is fixed and one continues separately in each of these branches. The finite tree ends, possibly at a single old name. Each nonempty component obtained by this recursion is the old leaf set across just one incidence. Summing its local equations shows that its old selected count has variation one, since the old incidence could take both values. A path node with no side ports contributes no component. This proves the statement for each \(\mathcal C\)-component in the paying part and therefore for every detached daughter. It imposes no bound of two on a union of several daughters.

For a reachable sharp case from the seed, pay \((1,2),(3,9),(4,10),(5,11)\), issuing six consecutive names at each step starting with 9. The connected 24-name part has two mixed triples \(6,7,8\) and \(12,13,14\), and three mixed sixes at their common total. In any minimum word each group supplies one selected name and exactly one group supplies one extra. Pay \((6,12)\). The pairs \(7,8\) and \(13,14\) both become opposite and separate, with every other name in the part of the new six. Each pair had old variation two: it could have either no selected name or both. Their union had old variation **three**. This can be realized by placing both triple representatives on the two payers and the extra in a six, or by placing both representatives and the extra in the watched pairs. The one-port value occurs at the standard third loss in a separate mixed even six. In its prepayment fourteen the remaining old pair can supply either zero or one in a minimum: at equal old letters both outstanding sixes must be even, and two ones on the pair would exceed the four-name minimum. The actual cross of issues leaves this pair separate with exactly one selected name. A separate even six for the test is reached by following the preceding five-payment tape with redemption \((7,8)\). These are fully paid positive-probability histories under the stated first-name drawing.

## What a changed earlier payment must do

For the same target names and a surviving watched pair \(x,y\), check legality and the earlier pre-target meeting separately in both histories, preserving every input and fresh slot. In the actual state \(x,y\) must lie in different \(\mathcal C\)-components and at least one of these components must be unexposed. In the other state a successful rescue has just two possibilities: its opposite-payer sector already connects \(x,y\), or both of their distinct opposite components are individually exposed to its fresh six. This test concerns the whole present at each compared pre-target cut. It does not infer a historical cause from a cut size, rank variation, equal menus, or the mere availability of a different older payment. Saving a particular earlier source meeting remains an additional check.
