# Selecting successive nine-birth losses after the draws

All counts here concern physical births on the full history. The [nine-birth calculation](proof.md) gives an allowed order with arbitrarily many linked losses. Here are the consequences of the two unrestricted weightings, including a bound allowing both protected outputs and retrospective matching.

## Finite blocks on unrestricted draws

From the single eight-name seed a separated mixed-even six is physically reachable. For instance, double two names, cross the two mixed sixes on distinct pairs four times, then spend the two remaining names of the first six, which form a separate opposite pair. Their write makes \(E_6\). A specified finite continuation from there has positive probability under either full-support weighting. [Seed and release identities](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

Under uniform eligible first name followed by uniform partner, one history almost surely produces infinitely many sibling \(E_6\) families whose projected draws are independent conditional on their parent's local choices. Register all releases as they occur, never selecting a child on its own later draws. Each finite local prefix of a registered child is served almost surely. For any fixed binary word of length \(k\), request that the first \(9k\) draws of the child's **entire descendant family** be precisely its nine-birth sequence. Its conditional probability is at least

\[
                     \prod_{a=0}^{9k-1}\frac{2}{(6+4a)(5+4a)}>0.
\]

The two orderings of the prescribed pair already give this bound. Choices of which physical family is served interleave its draws with unrelated births but do not alter the local conditional law. The common lower bound on independent child trials gives infinitely many occurrences of this particular word almost surely. Take a countable intersection over all words. At any located occurrence, every birth interleaved from outside this registered family remains in the same Cartesian factor under any of its tested omissions or switches. Thus the literal comparison can retain the actual full physical suffix through the measured loss. [Conditional sibling sequences](../../EIGHT-MAKERS-20261211-001/names/proof.md#passing-production-to-the-next-family) · [Projection to the whole family](../../MOVE-CHOICES-20261212-001/free/occurrences.md#an-exact-restart-under-uniform-first-names)

There is also one actual descent containing blocks of increasing length. When an all-high block of the requested length first finishes in a registered sibling, its just-released \(D\) is visibly intact and independently \(E_6\). Conditional on this finite stopping stage, start the release search inside its descendants and require the next length there. Each search finishes almost surely; intersect over the countably many searches. This proves actual descent between successive finite blocks. It proves the individual omission tests **within** each block. The intervening search can use an earlier receipt or mask its effect. Continued necessity across different searches requires a separate argument.

## Counting every possible strict successor

For this count allow relabelling of the named slots, intervening draws, and retrospective assignment of roles. A **strict high** is an observed high of the following physical form.

- All six original names of the splitter \(Q\) were used in three internal doubles with outputs \(B,C,D\).
- Two internal doubles on the six of \(B\) issued \(P,S\). Two original \(P\) names issued \(T\). The cross \(W\) paid one original \(B\) and one original \(P\), and \(J\) paid one original name each of \(T,W\).
- The decisive birth \(X\) paid one original name each of \(S,P\). Immediately before it \(S\) was intact and exactly three original \(P\) names remained. \(C,D\) were both intact and the high made both separate mixed-even sixes, as in an actual loss in the nine-birth example.

Independent preparations may have interleaved in any order consistent with these tests at the high. They are conditions on a finite observed prefix. Every high on the all-high word qualifies; some interrupted histories can qualify as well. Discarding additional qualifying occurrences because their literal counterfactual fails only reduces the count.

Count an arrow from \(X\) to any qualifying later high whose splitter is \(C\), \(D\), or **any** later producer anywhere in either entire separated family, and for which no original name issued by \(X\) has yet been used through the later high. The latter condition is necessary to retain every actual later birth in a literal omission of \(X\). The arrow definition already permits all of both families' descendants and imposes no bound on the number or order of intervening draws.

A qualifying \(X\) has a unique splitter and unordered pair of untouched siblings. Its two input makers have the same unique direct maker \(B\), since both are children of doubles in \(B\). The double which made \(B\) identifies \(Q\), whose family of three original doubles is unique. The two untouched siblings cannot be exchanged for a touched one. Several watched slot pairs at the same high all point to the same two continuing families. Even the role of \(P\) is identifiable at \(X\) from its spent originals.

Distinct qualifying highs have distinct \(Q\)'s and distinct \(B\)'s. For a given \(Q\), after the first strict high on one choice of \(B\), that \(B\) cannot be an intact sibling at a subsequent high using a different one. For a fixed \(B\), \(W\) spent an original \(B\) name across makers, so at most two \(B\)-internal doubles can ever occur. Their children \(P,S\) would therefore be the same two for every high. Immediately after the first high both have been touched and neither can be the required intact \(S\) for a second high. Finally no \(B\) can serve as another qualifying \(Q\), since \(Q\) used every original name internally.

Charge seven actual births to each qualifying successor: its three \(Q\)-doubles, its two \(B\)-doubles, \(W\), and the decisive \(X\). The doubles are disjoint charges by the preceding facts. The two types of cross are disjoint since \(W\) has inputs from a parent and its double child, and \(X\) from two different double children of a common parent. The makers of \(W\) determine its older \(B\), so it cannot be charged by two different successors. The \(X\)'s themselves are distinct births. All seven charges occur in the watched descendants **after** the preceding high, even when the next splitter is one of its very two intact releases. This leaves \(T,J\) uncharged and needs no bound on how often an uncharged birth might be reused elsewhere.

## Uniform first names

Condition at any observed qualifying \(X\). Start with the two newly separate families of \(C,D\), containing \(s=12\) names together. Until the first use of any of the six original output names of \(X\), the two families are closed and disjoint from those names. If they have had \(a\) births between them, they contain \(m_a=s+4a\) eligible names. Under this law each available name has partners, and each separated family is serviced by selecting its own first name. With \(N\) eligible names in the whole process, the conditional chance of a local draw is \(m_a/N\); that of first touching the receipt is at least \(6/N\), just from selecting one of its names first. A receipt touch is never a local draw. Summing this pointwise comparison over histories still waiting for the next local draw or receipt touch shows that the probability the next such draw is local is at most \(m_a/(m_a+6)\). This is valid also if waiting were to continue forever. [Eligibility and complete menus](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

For \(K\) the total local draws before first receipt touch, put

\[
 u_0=1,\qquad u_{a+1}=u_a\frac{s+4a}{s+4a+6}.
\]

Then \(\Pr(K\ge a\mid\mathcal F_X)\le u_a\). Let \(b_a=(s+4a)u_a/2\); cancellation gives \(b_a-b_{a+1}=u_{a+1}\). Telescoping the nonnegative terms yields \(\mathbb E(K\mid\mathcal F_X)\le s/2=6\). By the disjoint charging argument there are at most \(\lfloor K/7\rfloor\) candidate successor births through both families. Their expected count is at most \(6/7\), uniformly conditional on the observed past.

The advisor's six-charge variant works as well. Drop \(W\) from the charge and let \(K^*\) have tails \(u_a\), so \(K\) is dominated by \(K^*\). Since \(u_1-u_2=2/11\), the mass at \(K^*=1\) alone gives \(\mathbb E\lfloor K/6\rfloor\le(6-2/11)/6=32/33\). Using the seventh distinct birth avoids needing the floor correction.

For clarity, count all paths of \(h\) arrows from a given qualifying physical birth \(t\). The event that \(u>t\) qualifies as its successor is measurable by \(u\), including the receipt and carrier tests. Conditional at \(u\), the same uniform bound applies there whether or not some other candidate was also counted. Summing over \(u\) and using successive conditional expectations bounds the conditional expected number of such paths by \((6/7)^h\). This imposes no independence between siblings or successive candidates and no commitment to an eventual path. An infinite path would give a positive path count at every \(h\). Let \(h\) increase and take the countable union over \(t\). Almost surely there is **no** infinite such chain under uniform first names, although chains of all finite lengths occur on one history.

## Uniform unordered pairs

Under uniform unordered legal pairs, only finitely many physical producers ever give even two internal doubles almost surely. This holds with arbitrary gaps and alternative assignments of the slots. Every strict high has a different splitter \(Q\) with three internal doubles. Hence almost surely only finitely many strict highs occur globally under this weighting. This conclusion coexists with positive probability of every specified finite word and no deterministic uniform ceiling. [Two internal doubles in the whole history](../../MOVE-CHOICES-20261212-001/free/occurrences.md#two-hits-on-the-same-producer-under-uniform-pairs)

These two bounds price specific physical requirements. They leave open other ways of making a renewed, genuinely necessary choice, including carriage in a larger still-coupled part with no two newly separated sixes.
