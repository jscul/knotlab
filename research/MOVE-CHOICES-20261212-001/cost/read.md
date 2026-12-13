# The cost of reading complete component counts

Fix a completed cleanup at raw input \(n\) in the two-length construction, including its enlarged opening. Supply \(n\) and the unordered list
\[
                  (W_P,C_P)=\bigl(|P|,\ |\pi_P H|\bigr)
\]
for each physical permission component \(P\). Here \(H\) is the missing relation and the count is the number of **distinct** words in its projection. Set \(N=\sum_P W_P\). All \(n\) raw bits can be recovered in \(O(N^2)\) elementary bit operations and \(O(N)\) bits of storage using ordinary integer arithmetic. In literal binary form the supplied list has \(\Theta(N)\) bits. The same bounds hold just after the public payment and before its cleanup, when every separated record is again at a complete age, including age zero for the newest one. [Present-state theorem](../lengths/present.md) · [Exact local count](../lengths/count.md)

## Identifying the records

Discard the unique largest component. The enlarged opening keeps it larger than every separated record and ordinary detached part. For each remaining width \(W\), divide out every factor of three, writing \(W=3^h b\). The ordinary detached families have reduced base widths among \(2,4,10,22,34\). Every raw position \(i\) supplies one separated record with
\[
      b=62+48m,\qquad m=\lceil\sqrt i\rceil\ge1,\qquad s=d+e=12m+12 .
\]
This \(b\) is at least 110 and is congruent to two modulo three. Hence the widths identify which rows to read as raw records, their complete ages \(h\) and their sums \(s\). Several records can have the same width. Their list order carries no information.

At age zero use the integer matrices and vector in equation (2) of the local count proof. At positive age start from \((E,O)=(30,32)\) and apply \((E,O)\mapsto(3E^2O,E^3+3EO^2)\) \(h-1\) times. Use the resulting \(L,v,B\) in its equation (4). In both cases compute
\[
                  F_h(d,e)=(L^d v)^{\mathsf T}B(L^e v).
\]
This counts the full words of the separated component because it can be filled independently of its exterior. The two arms' effective parities are determined by the visible word, so adding the counts for their possible parities counts each word once. For fixed \(h,s\) the count is strictly decreasing in \(d\) for \(1\le d\le4m-2<s/2,\ e=s-d\). The strictness can be checked in the two-dimensional formula: both eigenvalues \(\lambda_+>\lambda_->0\) and both coefficients of \(v\) in the displayed eigenbasis are positive. The mixed term has positive coefficient \(B_{00}\) times their product and depends on the division through \(\lambda_+^d\lambda_-^e+\lambda_-^d\lambda_+^e\). This strictly increases when one unit moves from the shorter arm to the longer. At positive age the needed inequalities reduce to \(3(O/E)^2>1\), preserved by \(z\mapsto z+1/(3z)\) from \(z=16/15\). The decoding itself uses only integers. [Transfer and strictness](../lengths/count.md#strictness)

Find the unique \(d\) for which \(F_h(d,s-d)=C_P\). A linear scan suffices. Put
\[
        v_{\rm side}=(d-1)\bmod 2,\qquad
        i=(m-1)^2+1+\left\lfloor\frac{d-1}{2}\right\rfloor .
\]
Write \(1-v_{\rm side}\) into output position \(i\). Indeed the disabled side has label \(1-x_i\) and its shorter length is \(2(i-(m-1)^2-1)+1+v_{\rm side}\). The construction has precisely one row for every position. This resolves every tie of widths without matching names, reconstructing arm memberships or supplying past reports. This conclusion uses complete ages. A partial turn has a different reading in the present-state theorem.

## Bit length and work

A binary width uses \(O(\log(W_P+1))\) bits. A positive count at that width uses at most \(W_P+1\) bits, even with a length prefix of \(O(\log(W_P+2))\) bits. Summing bounds the literal input length by \(O(N)\), including record boundaries. For the converse, the first raw record after cleanup \(n\) has width
\[
 W_1=110\cdot3^{1+\lfloor\log_2((n+2)/3)\rfloor}
       =\Theta(n^{\log_2 3})=\Theta(N).
\]
At positive complete age all its current groups are mixed sixes and the other restrictions involve only their parities. Choose any supported vector of parities. An even mixed six admits 30 words and an odd one 32. Hence \(C_{P_1}\ge30^{W_1/6}\). Even this single count occupies \(\Theta(N)\) bits in literal binary. At the pre-cleanup cut use the age attained at \(n-1\), which has the same asymptotic size. This size statement concerns literal integers. It does not require every algorithm with random access to inspect every bit.

The following coarse arithmetic bound covers even recomputing each candidate count. For one row of width \(W=(14+4s)3^h\), the \(E,O\) recurrence through level \(j\) counts words on \(6\cdot3^j\) names. Using school multiplication, the cost summed over those levels is \(O(9^h)=O(W^2)\) by geometric growth. The entries of \(L^\ell v\) have \(O((6+4\ell)3^h)\) bits for \(\ell\le s\), by their arm-count interpretation. All partial products and sums in the final nonnegative integer expression have \(O(W)\) bits. Thus a direct evaluation costs \(O((s+1)W^2)\) bit operations and \(O(W)\) scratch bits. Keep only the two current vectors, \(L,B\) and a fixed number of products. A scan over all candidates costs \(O((s+1)^2W^2)\) for the row. Strict monotonicity also permits binary search.

Put \(a=\log_2 3>3/2\). At a completed cut the \(i\)-th record satisfies
\[
       W_i\le K(n+2)^a(i+2)^{1/2-a},
       \qquad (s_i+1)^2=O(i+2)
\]
for an absolute constant \(K\), by the date \(i\mapsto2i+2\). Over the whole list the scan therefore takes at most a constant times
\[
            (n+2)^{2a}\sum_{i=1}^n(i+2)^{2-2a}=O(n^{2a})=O(N^2).
\]
The exponent in the sum is strictly below \(-1\). Two passes over the input suffice to locate the largest component and decode the other rows. Width divisions and writing bits by index fit this bound too. Storing the input, the current arithmetic and the \(n\)-bit answer takes \(O(N)\) bits. This also bounds the work of generating the required candidate integers from their structural parameters.

The input model already supplies one row per component and its projected count. With a directly addressable truth table on \(N\) named bits, one coarse way to obtain these rows is to test every two-letter flip at every missing word, then find the resulting permission components. Fix one missing word outside each component and count its extensions on that component. The product theorem makes that number its projected count. Even \(O(N^3 2^N)\) bit operations suffice with \(O(N)\)-bit index arithmetic and direct read access to the \(2^N\) entries. With only the two complete exact named measurement tables, the existing general inversion can first find a matching reachable description in \(2^{O(N\log N)}\) time and polynomial space. Enumerating words for the projected counts from that description still fits its time bound. The \(O(N^2)\) decoder prices neither of these input conversions. [Physical product theorem](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) · [Proved general inversion and its limits](../../COMBINE-CHOICES-20261212-001/cost/algorithm.md#when-only-the-measured-tables-are-supplied)

## How much width would width alone need?

An unordered list of positive component widths with total at most \(U\) is an integer partition of some \(j\le U\). The following bound covers simultaneous use of **all widths**, variable total width, and any number of components. Let \(p(j)\) count the partitions. For \(t>0\),
\[
 \sum_{j=0}^{U}p(j)
 \le e^{tU}\prod_{k\ge1}(1-e^{-tk})^{-1},\qquad
 \log\prod_{k\ge1}(1-e^{-tk})^{-1}
 =\sum_{r\ge1}\frac{1}{r(e^{tr}-1)}
 \le\frac{1}{t}\sum_{r\ge1}r^{-2}\le\frac{2}{t}.
\]
The product chooses the multiplicity of each width by a geometric series. Choosing \(t=\sqrt{2/U}\) gives at most \(\exp(2\sqrt{2U})\) observations. To distinguish every \(n\)-bit word therefore requires \(U=\Omega(n^2)\) for **any** width-only encoding. This order is sharp as a statement about integer lists: encode bit \(x_i\) by one part of size \(8i+4x_i\) and add \(n-\sum_i x_i\) parts of size four to keep the total fixed. Realizability of that example by the physical law is a separate question.

In the physical construction \(U=\Theta(n^{\log_2 3})=o(n^2)\). Its raw record width is independent of the bit on each side. Even the complete width list can distinguish only \(2^{O(n^{(\log_2 3)/2})}\) observations. Some such list is shared by at least \(2^{\,n-O(n^{(\log_2 3)/2})}\) raw words. The supplied exact counts resolve those ambiguities. For a stored summary from which the complete word must later be recovered, the sharp worst-case fixed length is \(n\) bits because all \(2^n\) words occur. If only the subsequent public answers for every future input matter, the sharp length is \(n-\max(0,\lfloor(n-2)/2\rfloor)\) bits for the pending reports. Either task still requires \(\Omega(n^2)\) total width if the **only** retained information is an unordered width list. These are bounds on observations or retained answers. They place no \(n\)-bit lower bound on temporary memory for a reader allowed to write the answer as it goes. [Pending-report inverse](proof.md#matching-the-number-of-completed-inputs-or-the-name-budget)
