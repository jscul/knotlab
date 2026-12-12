# Independent review of a choice carried to another six

At the deferred stage of either registered branch, any two of the three trials can be taken in either order at the earlier-cross preparation. Whichever trial is last is refused with both its names still available. The earlier-double preparation admits all three in every order. A common exterior gives exactly 13 missing words at the even original entrance and 14 at an odd one. The calculation also gives an arbitrary finite number of pending trials along a prescribed route. [Registered choices](../instrument.md) · [Proof under review](../criterion/proof.md)

## Two calculations on the actual sixes

I used the two-completion rule, which requires a mixed fresh six and both old orientations of the spent pair at the same exterior. Let \(t\) be the parity supplied by an intact mixed six. In the five preparatory births on it, let \(b,d\) be the parities of its two direct children \(B,D\), \(c,e\) the parities of \(C,E\), and \(r\) the parity of the two remaining \(A\) names. Every fresh group is mixed. The constraints are

\[
 r+b+c+d+e=1+t,\qquad
 (r=1\ \lor\ c=0\ \lor\ e=0),\qquad
 (t=1\ \lor\ b=0\ \lor\ d=0).
\]

In particular, \(b=d=1\) forces \(t=1\) at every exterior. Fix the two remaining \(A\) letters opposite, \(C\) mixed odd and \(E\) mixed even. Now \(b+d=1+t\), and every mixed \(B,D\) pair with those parities is admitted. This same choice works with either \(B\) or \(D\) designated first. [Fixed-parent calculation](../../FIXED-PARENTS-20261212-001/criterion/proof.md#the-exact-lists-after-both-births)

Next consider the four prescribed preparatory births on a group of parity \(u\). Let \(i\) be its one remaining original letter and \(L\) the three survivors of its first child \(P\). The two watched groups \(S,T\) and the latest \(W\) are mixed. The extra conditions are

\[
 i+p(L)+p(S)+p(T)+p(W)=u,\qquad
 M(L)\ \lor\ p(T)=0,\qquad
 u=1\ \lor\ p(S)=0.
\]

Thus taking the trial on the designated letters of \(S,T\) requires \(u=1\) everywhere. At \(u=0\) flipping both letters would change the required even parity of \(S\). For a future test on \(S\) itself, \(p(S)=1\) likewise forces \(u=1\) whether or not any trial has been taken. These implications still apply when the later writes are undone through their actual two-completion conditions. [Four-birth calculation](../../LOSS-DEPENDENCE-20261212-001/criterion/proof.md#what-the-last-four-births-test)

At the original even entrance the first two trials can therefore be taken separately. Taking either forces the other side's group even. Its intact \(S\) then supplies exactly a mixed-even six at every supported exterior. The original odd entrance admits both first trials together. If the selected trial alone is taken, the two preparations still have even and odd support respectively on the opposite \(S\) at suitable original settings. To see this, in the displayed fixed setting take the selected side odd. Its sibling parity is then the incoming \(t\). In the sibling's four-birth calculation choose \(L\) mixed, \(T,W\) mixed even and \(i=p(L)\). This gives \(p(S)=t\) and admits every mixed \(S\) of that parity. It transfers the needed source after either first choice, and after either subsequent choice by the same argument.

## A common exterior and all six orders

For each of the three pending trials write \(\alpha,\beta\) for the first letters of its \(S,T\). Fix the other five letters of each group to a mixed even word. Keep \(W\) mixed even, \(L\) mixed and \(i=p(L)\). The four-birth equations now say exactly that an even incoming parity gives the pair \(00\), while an odd incoming parity gives \(01\) and \(10\). On the untested intermediate block whose entire \(S\) is used for the next preparation, use the preceding choice that transmits its incoming parity unchanged to \(S\). These assignments are on disjoint names and fix all surviving internal letters outside the six tested names. Complete them by an original exterior supporting the chosen entrance \(s\). The even and odd original entrances require different original exteriors.

Let \(x,y,z\) be the incoming parities for the three watched trials. If \(u\) is the incoming parity on the side followed for the nested preparation, then \(x+u=1+s\), and \(y+z=1+u\). Thus \(x+y+z=s\). Every triple of that parity is realized at the one exterior just described. At \(s=0\) there is the single all-\(00\) word and there are four words for each choice of two odd sites, giving \(1+3\cdot4=13\). At \(s=1\) the three ways to choose one odd site contribute six words, and the three odd sites contribute eight more. Each pair of simultaneous trials has all four required orientations at one setting, with a mixed even fresh output available for each write.

Absence of a joint third trial holds beyond this particular exterior. If the two nested trials are both taken, both nested sources must be odd. This forces their parent \(S\) odd, hence its source \(u\) odd. Taking \(X\) would require the other original source \(x\) odd, impossible when \(s=0\). Thus any two original-even trials succeed and the third fails in all six orders. At \(s=1\) the full eight orientations at the fixed exterior permit all three. At \(s=0\) one exterior supports every pair of trials, but the missing words differ by pair. Even at a different exterior, a single missing word cannot support individual flips of all three pairs, since its source parities would again have to be all odd. Projecting the allowed relation onto the six names before fixing the exterior gives all 64 words by K2. [Six-input raw-clause check](../exterior/check.py)

Postponing \(X\) preserves its two physical inputs. The thirteen nested writes use only the other branch's \(S\) and its actual descendants. With fresh names identified by producing birth and position, \(X\) commutes past those writes, including at the level of the full unordered physical knots. The nested witnesses prove all intervening prefixes legal by pullback. The nested preparation spends **all six** names of that other \(S\), including the name required by the old alternative to \(X\). Only \(X,Y,Z\) are still available for the three-way comparison. A refusal of the last of these three and the consumption of an old alternative have different physical witnesses.

The physical replay reserves six fresh labels for \(X\) in both orderings and verifies the same 34 knots and full relation on 140 available names when \(X\) is taken. The separate raw-clause check numbers the nested births consecutively with \(X\) withheld. Its nested groups are consequently shifted by six relative to the replay. Identifying their producers and within-group positions leaves every earlier name fixed. Its exterior uses \(r=1,c=0,e=1\), which gives the same relation \(b+d=1+t\) as my independent choice above. For both possible first sides its six checked cases give 13 words at either preparation's even entrance and 14 at the earlier-double preparation's odd entrance. I checked the written proof's elimination of the intermediate parity against these named outcomes. [Replay on both branches](../replay/results.json) · [Independent six-input assignments](../exterior/check.md)

## A finite number of postponed trials

Fix \(k\ge2\). Make \(k-1\) successive thirteen-birth preparations. At each nonterminal stage, retain a designated trial \(X_i\) as pending and use the second group \(S\) on the other side for the next preparation. Retain both trials at the last stage. All \(k\) input pairs are disjoint and still present. This construction works for either selection at every stage.

Use the same assignments as above at every occurrence. At a nonterminal stage of incoming parity \(s_i\), the pending site and the next stage satisfy \(x_i+s_{i+1}=1+s_i\). The last two sites satisfy \(x_{k-1}+x_k=1+s_{k-1}\). Every arrangement allowed by these equations is realized because the five-birth constraints at an even entrance permit both complementary pairs, while at an odd entrance they permit either equal pair in the chosen setting. The exact missing set on the \(2k\) tested names is therefore

\[
 \left\{(w_1,\ldots,w_k)\in\{00,01,10\}^k:
 \sum_i {\bf1}_{w_i\ne00}\equiv s+k-1\pmod 2\right\}.
\]

Its size is \((3^k-(-1)^s)/2\), from the two values of \((1+2z)^k\) at \(z=1,-1\). At \(s=0\), for any proper subset of proposed trials choose a single site outside it to be even and all others odd. All orientations on the chosen subset are then present at this one exterior. Each ordering of the corresponding writes is legal. All \(k\) jointly are impossible at every exterior. Both last sites odd force their input odd, and on the route back each odd carried \(S\) together with the odd deferred sibling forces the preceding input odd. This contradicts \(s=0\). At \(s=1\) the all-odd assignment supplies every orientation for all \(k\) trials.

Thus in each of the \(k!\) orders of the prepared trials, at even entrance exactly the first \(k-1\) are written and the last is refused, with its inputs still present. At odd entrance all \(k\) are written in every order. At even entrance taking all \(k-2\) selected earlier trials makes the final two exclude each other. For \(k\ge3\), withholding any single one lets both final trials be taken together with the other \(k-3\) earlier ones. Taking a selected earlier trial immediately after it becomes available gives the same relation at the matched stage as delaying it across all later preparations on the prescribed opposite sides. The commuting argument applies successively because those preparations never use the selected trial's inputs or outputs. [Finite-route proof](../criterion/proof.md#corollary-for-any-fixed-finite-route)

The conditional sizes above are maximal for the declared inputs at their respective entrances. Fix any complete exterior. Each incoming site parity equals the sum of its two marked bits plus a fixed constant. The total fixes the parity of the vector of these site parities. An even site has at most one orientation because its \(S\) parity is fixed, and an odd site has at most two. The parity class containing the all-odd tuple has capacity \((3^k+1)/2\), of which \(2^k\) belongs to that tuple. At the original even entrance this tuple is impossible. The other class has capacity \((3^k-1)/2\), attained above. At an odd entrance the larger class is attained.

Each finite route and its order of preparation, choice of branch and position within a fresh six are supplied. The proof concerns exact meeting permissions with all other names present. The registered physical replay ends at the second choice.

## Comparison of the two six-bit indicators

There are two different tensor comparisons for the displayed 13- and 14-word sets. Group each tested pair into one four-dimensional rational factor. Let \(v_0=e_{00}\) and \(v_1=e_{01}+e_{10}\). The indicator is the sum of \(v_x\otimes v_y\otimes v_z\) over triples of the indicated parity. On one factor interchange \(v_0,v_1\) and fix \(e_{11},e_{01}-e_{10}\). These four vectors are a basis. The invertible rational map interchanges the two indicators, even though it sends one physical word vector to a sum of two.

With six individual bit factors, put the three first bits on the rows of a matrix and the three second bits on the columns. Index each side by the subset of positions carrying a one. The entry at \((A,B)\) is one exactly when \(A\cap B=\varnothing\) and \(|A|+|B|\) has the selected parity. For the 13-word set the even–even block has rank two because all size-two rows select only the empty column and the empty row selects everything. The odd–odd block has rank three. On singletons it is the invertible three-by-three matrix of ones off the diagonal, and the triple row and column vanish. The total rank is **five**. For the 14-word set the even–odd block has rank four. Its three size-two rows select distinct complementary singletons, and its empty row also selects the triple. Together with its transpose this gives rank **eight**.

There are four unordered splits with one bit from each pair on each side. For each of the other 27 nontrivial splits, a whole pair stays on one side. Applying the grouped map on that pair gives an invertible row or column operation, so the two ranks agree. A balanced split of this latter type has an entire pair on each side. Each whole pair occupies only the span of \(v_0,v_1\), giving matrix rank at most four. Thus the maximum balanced ranks are five and eight even after arbitrary permutations of the six bit factors. This rules out equivalence by independent invertible bit maps and permutations while permitting the grouped map above. These ranks describe the two fixed-exterior indicators. The legality of the physical choices follows from their named missing words. [All 31 split ranks](../comparison/results.json)
