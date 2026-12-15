# When a finite list pays for itself

[Records, ages and full probabilities](proof.md)

## Every record can come to an end

After the last payment in any reached source's family its latest issue is intact. On its six names \(S\) and other inputs \(z\) the missing words have form
\[
                 M(S) K(p(S),z),
\]
where \(M\) requires both letters and \(p\) denotes the sum modulo two. This holds even for an independent new issue, or a family with many separate parts. The issue came from that very last payment.

Pay two of \(S\) together. This is legal. The remaining four \(U\) and new six \(T\) give the table
\[
 M(T)\,[M(U)\ \text{or}\ p(T)=0]\,K(p(U)+1+p(T),z).
\]
Indeed the two fillings for the spent letters have sum \(1+p(T)\). Opposite fillings are automatically mixed on the old six. Equal fillings both pass precisely for mixed \(U\). Any previously possible meeting of surviving names has two old rows differing at just that pair. Copy their outside assignments. On the four remaining issue names choose a word mixed both before and after flipping the specified zero, one or two names. This is possible by putting opposite letters in two untouched positions. Choose the parity of \(T\) to match the old total on \(S\) in the first row. Keep the same mixed \(T\) in the second row, since the total changes by exactly the same parity on \(U\) as on \(S\). This preserves the meeting. The same choice on one row gives legality of the proposed payment. Thus there is no old loss. Repeat on the latest fresh issue as often as needed.

For a record with several flags, serve each one still live in turn in this way, using the latest issue in its **whole** family until the flag is too old. A payment in a sibling might be needed to take care of a different flag. No new flag opens. At most \(R(R+1)\) prescribed services empty the record and all its later records. Every finite prescription in this fixed family has positive probability, including all its siblings' competition. No assumption that this is what growth will choose enters the test. This also gives a direct proof that an endless line from a single source with a fixed gap cap never has probability one. It does not exclude positive probability.

## The exact decision

Enumerate the finitely many records accessible with positive probability from the initial record, with their possible lists of children. Write \(M_{ij}\) for the mean number of children of type \(j\) given a parent of type \(i\), counting multiplicity of physically separate children. Let
\[
          T_i(x)=1-\mathbb E_i\prod_{\text{children }u}(1-x_{j(u)}).
\]
These rational polynomials give the chance of at least one successful family with independent continuation probabilities \(x\). Starting with the all-ones vector, successive applications decrease to the vector \(p\) of infinite survival probabilities, by finite branching. Continuity gives \(p=T(p)\), and monotonicity makes this the largest fixed point in the unit cube.

**Criterion.** For some nonempty subset \(C\) of the accessible records, the following rational linear inequalities must be feasible, and that suffices:
\[
             z_i\ge1,\qquad \sum_{j\in C} M_{ij}z_j\ \ge z_i+1
                  \qquad(i\in C).
\]
It is enough to try the classes of mutually reachable records. All means use actual family ranks. Feasibility can, for example, eliminate one variable at a time by requiring each lower bound to be at most every upper bound.

For sufficiency put \(z=0\) outside \(C\). For sufficiently small \(\epsilon>0\) we have \(T(\epsilon z)\ge\epsilon z\): the linear excess dominates the finitely many terms of higher order. Iteration gives \(p_i>0\) on \(C\). Its accessibility supplies a positive chance from the specified beginning too.

Conversely, if \(p\ne0\), use a class \(C\) of positive entries with no exit to another positive class. An ancestor of a positive entry is positive, so the class uses the same mutual reachability as the original record list. Write \(A=M_{CC}\) and \(v=p_C\). The union bound gives \(Av\ge v\), strictly on any row with positive chance of two children in \(C\). If there were no such row, every record in the class would have at most one child there. By the finite extinction prescriptions, with a common positive probability all such children disappear within a bounded number of generations, taking the minimum over the finite class. Iteration rules out survival there. Children outside \(C\) have zero chance to supply a continuation. This contradicts positivity.

Thus \(d=Av-v\) is nonnegative and nonzero. Every row reaches a positive entry of \(d\) within \(|C|-1\) steps. For \(y=\sum_{k=0}^{|C|-1}A^k v\), we have \(Ay-y=\sum_{k=0}^{|C|-1}A^k d>0\) in every coordinate. Scale and approximate by rationals to meet the displayed test. No equality case was inferred from a positive expectation alone.

## What this decides

From one fixed beginning, the events tested at \(B=R=k\) increase with \(k\). The [bounded route theorem](../../MANY-VISITS-20261215-001/visits/bounded.md) says almost every surviving history has a line with an eventually bounded tail. Its remaining finite beginning also fits some finite common \(k\). Hence the union equals unrestricted survival up to a null event. This gives an increasing sequence of tests accounting for the whole probability, including all changes of cause. There is still no asserted cutoff at which failure of one test certifies unrestricted extinction.
