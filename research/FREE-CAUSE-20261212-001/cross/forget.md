# When a crossing can affect a proposal on wholly different names

**Standard statement.** Suppose a paid row \(e\) takes one name from each of two different mixed groups in the *same tracked parity collection*. In a subsequent common history leave the receipt of \(e\) alone. As long as each of the original remainders has been used only one name at a time, or by spending its final opposite pair, every finite proposal and continuation avoiding the two original remainders has identical legality with \(e\) paid or withheld. This includes joint permissions tested on wholly fresh names. After both remainders have been spent this covers all common names. Under either unrestricted weighting the conditional chance of escaping this obstruction before the receipt is used is at most \(4/11\) per such crossing. Distinct bookkeeping collections in the *same physical permission part* can violate the obstruction.

**Nearest result.** A separate [four-birth calculation](../../LOSS-DEPENDENCE-20261212-001/criterion/proof.md#what-the-last-four-births-test) makes an old entrance parity affect later meetings. Here two deleted inputs contribute only through one parity, and we keep all the outside names and every subsequent common row. The [collection identity](../../RANDOM-WIDTH-20261211-001/tracking/proof.md#exact-description-of-the-missing-words) supplies the hypothesis. Membership in a physical complete menu by itself gives a weaker condition.

## One exterior table suffices in both replays

Write \(\alpha,\beta\) for the two spent names, \(R,S\) for their respective old-group remainders, \(U\) for the new six, and \(z\) for all other common names. Put all unchanged tests and the effect of the other groups of this same collection in a single predicate \(P(z,k)\). Immediately on paying \(e\), the two exact missing tables have the following forms:

\[
\begin{array}{ll}
\text{paid}&M(U)M(R)M(S)\ P(z,1+p(U)+p(R)+p(S)),\\
\text{withheld}&M(\alpha,R)M(\beta,S)\
                     P(z,\alpha+\beta+p(R)+p(S)).
\end{array}
\]

Keep an emptied remainder's parity zero and drop its mixing test in **both** rows, retaining the restored input in the second row's parity. The same forms, with one common updated \(P\), survive the following operations.

1. A birth using only \(z\) applies its two-completion update to \(P\) at each fixed \(k\).
2. A common birth from one remainder to a member \(v\) of \(z\) makes that remainder shorter. In both backward orientations its own guard requires mixing on the shorter list, including the restored input in the withheld history. With fresh output \(V\), conjoin the two old values of \(P\) at \((v,k_{\rm old})=(1+p(V)+t,k_{\rm new}+t)\), \(t=0,1\), and require \(M(V)\). This is the same update to \(P\) in both rows. A paid remainder of size two could not make such a cross, since it is already an independent opposite pair.
3. A cross between the two remainders shortens both and shifts the common \(k\) argument by \(1+p(V)\), again requiring \(M(V)\).
4. Spend a final two-letter remainder together. In the paid history the two old letters have to be opposite. In the withheld history the third, restored letter is fixed in both backward orientations; equal old pairs would allow all three to coincide. Thus the fresh six must be mixed even in both histories. In each, put \(1+k_{\rm new}\) in the old parity argument and remove the old guard on this group. The restored letter still occurs in the withheld parity argument.

At any such cut all present nonempty paid remainders have size at least two and may be chosen mixed. For either value of \(k\) make those choices and fit \(k\) using \(p(U)\) on the paid side and \(\alpha+\beta\) on the withheld side. These are assignments to genuine unused letters. Fixing them gives precisely the same table \(P(z,k)\) in both histories. All subsequent births on \(z\) and their descendants act *at a fixed \(k\)*. Hence the two replays have identical legal finite lists on those names, even when a list needs a common setting of all the unused names for all its backward orientations. A mere equality of existential projections on \(z\) would not prove that compatibility.

Consequently a differential loss on exclusively outside names under a literal omission requires, before its observation, a double within one original remainder while its size is at least three. Alternatively the receipt may have been used, in which case the literal omission on retained inputs is undefined. The theorem still allows an old remainder name to lose meetings with outsiders. That is how the [crossing calculation](proof.md) works.

## A bound before the receipt is spent

Consider one original remainder \(R\) of size \(s\le5\). Until its first nonterminal internal double or shrinkage to a pair, it shares a tracked collection with all six receipt names. This persists through arbitrary outside work. A crossing that uses one \(R\) name and preserves viability shrinks \(s\) by one; a different-collection cross with an outsider can enlarge that common collection. Write \(p_s\) for a uniform upper bound on seeing such a nonterminal internal double before any receipt use. Put \(p_2=0\). At a possible first touch of \(R\cup U\), let \(z\) count the outside names in their physical permission component. Conditional on a touching draw, all touching pairs in that one complete component are uniform under either global weighting. An internal \(R\) pair succeeds, and at most \(sz\) other pairs can keep the attempt viable at size \(s-1\). Other outside work can change \(z\) before the first touch. The following bound holds for every value and sums over that wait:

\[
 p_s\ \le\ \sup_{z\ge0}
 \frac{\binom{s}{2}+sz\,p_{s-1}}
      {\binom{s+6}{2}+(s+6)z}
 \ \le\ \max\!\left\{\frac{\binom{s}{2}}{\binom{s+6}{2}},
                   \frac{s}{s+6}p_{s-1}\right\}.
\]

If a marked name from outside the tracked groups is involved, \(R\) can still only shrink. An indefinitely unserved attempt yields no success. The resulting bounds for \(s=3,4,5\) are \(1/12,2/15,2/11\). Sum the two possible source bounds to get \(4/11\), without independent races. At any observed starting birth the inequality conditions on the history *there*. It consequently bounds an adapted sequence of completed attempts, each needing such an outside-name differential by its next chosen cut, by \((4/11)^h\) for \(h\) successes. A continuation can select the cut while it runs. If the possibilities instead branch through many later qualifying births, picking an arbitrary line after observing the full future requires a further count of those alternatives. The [first-touch bound](draws.md) provides such a count for particular crossing relays.

## A physical part where one common parity does not suffice

Start with a separate mixed-even six, available from the seed by four crosses between the seed-double groups and redemption of an opposite pair. Its three disjoint doubles produce \(A,B,C\), each mixed, with exactly one odd group. Indeed at least one old pair must be opposite and \(0=1+p(A)+p(B)+p(C)\). The three groups share a physical part: for a flip in any two, hold the third even and interchange which of the first two is odd. But their constraints do not reduce to one parity of the union.

Pay \(e=(A_1,B_1)\). The two required old orientations toggle both group parities, forcing \(C\) even. In the history withholding \(e\), \(C\) can still be odd with \(A,B\) both even. Completely replace \(C\) by three common doubles, making \(D,E,F\). Their parities give its original parity \(1+p(D)+p(E)+p(F)\) with the all-odd row forbidden. In the paid history exactly one is odd; in the omitted history the old odd-\(C\) slice allows every even-sum row. Before \(f=(D_1,E_1)\), \(F_1,D_2\) can meet in both histories. After \(f\) it is impossible on the paid side, since \(F\) must now be even. In the omitted odd-\(C\) slice the two old orientations of \(D_1,E_1\) preserve the even sum and both are allowed. Mixed tails on \(D,E\) and mixed \(F\) then permit \(F_1,D_2\) to meet as before. As a control \(D_2,E_2\) still meet in both. Omitting \(f\) alone or both rows leaves the watched meeting. No intermediate row has touched either of \(e\)'s old remainders or its receipt.

One may also spend all five remaining names of \(A\) and all five of \(B\) before \(f\), with the same rows in both histories. Use the [three births on a mixed five](../../MOVE-CHOICES-20261212-001/third/proof.md) separately. At either desired old five parity, that substitution guarantees the old five is mixed in every backward orientation. Thus in the withheld history choose restored \(\alpha,\beta\) to give the original \(A,B\) even independently, leaving \(C\) odd. In the paid history use either five parities and fit the old continuing total with the still-unused receipt of \(e\). The fresh five replacements change neither witness nor refusal. At \(f\) every pre-\(e\) name of this original three-group part has then been spent in the actual history. Names in other seed factors need not have been serviced. This isolates the single-parity hypothesis; it does not turn this three-double construction into a stochastic infinite line.
