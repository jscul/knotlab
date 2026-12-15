# The later permission for every finite number of contributions

**Confirmed.** For every finite \(k\geq 3\), all payments before the probe in the [specified construction](../instrument.md) are legal in each of the \(2^k\) matched histories. The probe is legal exactly when at least one contribution took way A. The calculation below starts from the eight-place primitive and describes the whole missing relation immediately before the probe.

## Two consequences of the primitive

Each copy of the rule accepts an odd number of ones or either constant word. An exterior word gives values to the unpaid names. It is missing if no filling of the paid names satisfies all copies. Write \(p\) for parity and call a word *mixed* if it contains both letters. All parity sums below are modulo two.

1. **A missing word at the last cut certifies earlier permissions.** The seed's missing words have even parity. Suppose old missing words have parity \(h\). A new mixed six \(S\) permits precisely the two old input assignments of parity \(1+p(S)\). The new word is missing exactly when both old assignments are missing. A constant six admits a third assignment, and fixed old parity prevents all three from being missing. Thus new missing words have parity \(h+1\). Conversely, any two old missing words differing exactly on the proposed names extend this calculation by choosing a mixed six of the required parity. A proposed payment is legal exactly when its successor has a missing word. If an earlier proposal failed, every later missing set on that prescribed tape would be empty. This argument can be applied to the list of proposed payments before knowing their legality.
2. **Testing one constant copy.** Regard two copies as joined whenever they share a paid name. In any connected collection of \(d\) copies, the requirements that all \(d\) take odd words are soluble exactly when the sum of the letters exposed to the collection is \(d\) modulo two. A shared letter occurs twice in this sum of equations. For sufficiency choose a spanning tree of shared names, set the other internal letters to zero, and work from its ends toward one root, using the remaining name at each copy to solve that copy's equation. The total guarantees the last equation.

   The entire collection is connected. A missing exterior word must consequently have parity \(m-1\) for \(m\) physical copies. To test a filling with one copy fixed constant \(b\) and all others odd, its unpaid letters must all equal \(b\). Delete that copy. In each remaining connected component \(D\) the condition is

   \[
   p(w_D)=|D|+r_D b ,
   \]

   where \(w_D\) is the word on its unpaid names and \(r_D\) counts shared names from the deleted copy to \(D\). Under total parity \(m-1\), if every component but one satisfies its equation, the last equation follows. This uses the even arity eight of the deleted copy. In particular, if the remaining copies are connected and all unpaid letters of the deleted copy agree, the exterior word has a filling.

## The exact missing words before the probe

Use one-based names \(s_1,\ldots,s_6\) within each issued six. The prelude makes three initial sixes and then expands one of its remaining sixes \(k-3\) times. Its seed and the \(k-3\) expanded copies each retain two unpaid names. The other \(k\) copies issue the contributions. Take these prelude copies together with the \(k\) joins. After deleting any one of them, all the others are still connected. For an expanded copy or the seed, each remaining branch of the prelude contains a contribution, and the cyclic order of joins connects all the contributions. Deleting one contribution leaves the other prelude copies connected and its two joins each attached at their other contribution. Deleting one join leaves the whole prelude connected. This verifies connectivity even when the oldest remaining sixes are expanded in a different order or the contributions are put in any one cyclic order.

The private children of a contribution and the later children of a join attach to this collection through their own issuing copy. For a join write \(U,V,T\) for its first three children, born on \((s_1,s_2),(s_3,s_4),(s_5,U_1)\). A finished join also has a fourth child \(D\), born on \((s_6,V_1)\). The probe proposes this fourth payment at the first join. In expressions such as \(p(U,T)\), only the names still unpaid in those children count.

For the A/B histories, require a mixed word on the unpaid names of every private child and every child of a join. At the cut in question each such child retains five or six names. Deleting any one such child leaves the remaining copies connected. In particular, when two children share a name, each is also joined directly to their issuing copy. The one-constant test therefore proves that the mixing requirement on each child is necessary.

The following are all the other local requirements. Parity offered means parity on all unpaid names in the indicated group, including its children.

| Group | When its issuing copy could be constant with the rest odd | Required in a missing word | Parity offered |
| --- | --- | --- | --- |
| Seed or expanded prelude copy | Its two retained names agree | Its two retained names differ | 1 |
| A contribution | Both of its private sixes have odd parity | At least one private six has even parity | 0 or 1 |
| B contribution | Its sole unpaid name \(c=u_4\) equals its private children's combined parity \(x\) | \(c\ne x\) | 1 |
| Finished join | \(x=p(U,T)\) equals \(z=p(V,D)\) | \(x\ne z\) | 1 |
| Join awaiting the probe | \(c=s_6\) equals \(x=p(U,T)\), and \(y=p(V)=1\) | \(c\ne x\) or \(y=0\) | 0 or 1 |

For the first row, deletion leaves one component. For A, deleting the contribution separates two one-copy children, each attached through two names. Their component equations each say that the child's parity is one, regardless of the constant \(b\). For B the two children stay joined through \(v_1\). Together they contain two copies and attach to their issuing copy through three names. Their equation is \(x=b\), and the surviving name requires \(b=c\). Each of a finished join's two child groups likewise has two copies and three attachments, giving \(x=b=z\). Before the fourth payment, the second group is the single child \(V\) with two attachments, giving \(y=1\), and \(s_6\) requires \(b=c\). In each row the other component contains the rest of the prelude and joins. Its equation follows from the total. Whenever the listed test for a constant succeeds, one constant and all other copies odd give an actual allowed filling.

Conversely, take any word of the required total parity satisfying all the mixing and row conditions. In any proposed filling every child is already mixed and must be odd. The child component equations just derived then prohibit a constant at each contribution and each join, whatever any other issuing copy does. The retained mixed pair prohibits a constant at each remaining prelude copy. A filling would therefore require all \(m\) copies odd, contrary to the total parity \(m-1\). This proves the description exact, including the possibility that several copies might otherwise take constants together.

Every listed parity is attained. Mixed words of five or six letters realize either parity. An A contribution can use private parities \((0,0)\) or \((0,1)\). A B contribution can use \(c=1,x=0\). A finished join can use \(x=0,z=1\). The first join can realize either parity with \(y=0\), by choosing \(c=x\) or \(c\ne x\). Choices on different rows meet only in the one equation for total parity. The requirement for a prelude pair to differ was proved **after the joins**. It can fail at an earlier cut. For example, just after the three prelude payments at \(k=3\), the two remaining seed letters can both be zero in a missing word with mixed sixes of weights \(2,2,1\).

## The probe and every payment before it

Before the probe there are \(2k-3\) prelude payments, \(2k\) private payments, \(k\) joins, \(4(k-1)\) payments at finished joins and three at the first join. This totals \(9k-4\) payments beyond the seed. The required total missing parity is therefore \(k\) modulo two. Since the first join offers both parities and every other row has an allowed choice, each prescribed history has a missing word here. The first primitive calculation proves that every earlier payment was legal, including the payments that distinguish A and B.

Write \(q=c+x+y\) for the parity of the first join's unpaid names and its children. At all-B, the \(k-2\) retained pairs, \(k\) contributions and \(k-1\) finished joins each contribute one. The total outside the first join is \(k-1\) modulo two. It follows that \(q=1\). At that parity the local condition is exactly

\[
 y=0,\qquad c+x=1.
\]

Thus the mixed even words of the six \(V\) form a separate factor of the whole missing relation. The probe would flip \(c\) and \(V_1\), giving \(y=1\) in a factor that requires \(y=0\). The two names cannot meet.

If any contribution took A, its two available parities let the other rows accommodate either choice of \(q\). At \(q=0\), take \(c=0\), give \(U\)'s five remaining names the word \(10001\), give \(T\)'s six names the word \(110000\), and give \(V\) the word \(011000\), with \(V_1\) first. Then \(x=0,y=0\). Flipping \(c,V_1\) gives \(c=1\) and \(V=111000\), so \(x=0,y=1\). Both rows satisfy the local condition, both have \(q=0\), and every other name stays fixed. These two missing words witness the proposed payment. At \(q=1\) the same factorization forbids the flip even in an A history. Hence the permission is exactly the disjunction of the choices of A. Each individual comparison changes the permission precisely when all the other contributions took B.

As an independent arithmetic check on the whole relation, the numbers of local words of even and odd parity are \((0,2)\) for a retained pair, \((900,1920)\) for A, \((0,1860)\) for B, \((0,1729800)\) for a finished join, and \((115320,55800)\) for the join awaiting the probe. For instance a mixed six admits 30 even and 32 odd words, while a mixed five admits 15 of either parity. Multiply the counts over the independent groups and retain the terms for total parity \(k\). For all eight histories at \(k=3\) and all sixteen at \(k=4\), the resulting integers equal the entire pre-probe missing-word counts obtained by conjoining the physical primitive and forgetting paid names on the saved tapes. At \(k=3\), all-B gives \(2\,148\,794\,149\,113\,753\,984\,000\,000\,000\) missing words on 100 names. Changing one B to A gives \(4\,366\,904\,238\,521\,500\,032\,000\,000\,000\). [Primitive decision-diagram implementation](../../SELF-ORGANIZE-20261214-001/referee-R1/literal_histories.py) · [Saved tapes](../results/tree_ref_B_3_4_5_6_7_8.json)

## The spare and variation C

The [earlier common-sequence lemma](../../PRODUCTIVE-CHOICES-20261214-001/binding/common.md) requires an untouched, ordinary mixed group of at least three whose parity can balance the queried factor. The \(k-2\) prelude pairs retain only two names each and each has odd parity. Some private sixes keep five or six unpaid names, but in the all-B comparison their parity is tied to the other names of a contribution or finished join. Their combined outside parity is fixed. A child of the queried join enters its own local condition. The explicit factor \(p(V)=0\) shows why even a mixed six in the queried join cannot supply the missing flip. An untouched independent spare with freely adjustable outside parity would allow a \(q=0\) witness at all-B. The computed outside parity rules it out.

For C the second private payment is on \((v_1,v_2)\) of the first child. After the joins the issuing contribution still has \(u_3,u_4\). Choose those two letters opposite, choose its first child's four remaining letters mixed, and choose the second child's six letters mixed. All three copies are thereby forced odd in any proposed filling. Both parities of the contribution's entire unpaid word can be realized by varying the second child's mixed word. A already admits both parities. Thus in any A/C history one contribution can supply the required outside parity for the same two \(q=0\) words just exhibited. This supplies missing witnesses in every case, including a certificate for every preceding payment. The probe is legal in **all** A/C histories for every finite \(k\geq3\). The agreement of A and C proved here concerns the available parities and this permission.

The proof uses the declared eight-place law, two outward payments at each contribution, connectivity after any one prelude or join copy is deleted, and the stated local payment patterns. It permits any contribution order in the single cycle and any choice of join to receive the probe. It gives an existence result for each finite \(k\). The frequency of such orders requires a stated weighting.
