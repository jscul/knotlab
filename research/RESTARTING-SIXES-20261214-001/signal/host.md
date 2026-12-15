# Comparing the newest sixes in one unmarked present

The comparisons use one seed, one actual drawing and the same unmarked whole relation, including all earlier discarded parts. We vary **which issue comes last** in each of \(n\) preparations. Mark only the last \(n\) issues, all alike. The parameter to recover is the *number* of the first role among them. Neither identity nor order within those \(n\) marks is needed. [Count test](../plan/count.md) · [Present marks test](../plan/live.md)

## Three roles

Use the [common preparation](../../ESCAPING-CAUSES-20261214-001/sharp/common.md) from one separate mixed-even six. This is a finite history from the seed, including the [earlier entrance](../supply/proof.md). Make \(m\ge3\) mixed sixes with exactly one odd. Three original doubles give three such sixes. A [seven-payment expansion](../../OFFERED-RETURNS-20261214-001/positive/proof.md#physical-opening-and-return) adds one. It leaves all its discarded parts in the free drawing. Keep \(\ell\ge2\) intact spares. Each other original six in this group has an entrance parity \(d\) and every mixed word of that parity.

* In one six per comparison use the cited common preparation with even \(K\ge8\). Change just the number of additional crosses in the body to \(2i\), with \(i=\lfloor\sqrt K\rfloor\) in the growing family of comparisons. The earlier calculation is unchanged since the offset only needs even parity. The main names consist of the guarded issue \(G\), \(V\) of size \(v=16+8i\), and ordinary groups of total size \(b=12K-14\) including the issue \(Q\). All their groups must mix. On the main set \(A\) there is the extra condition \(p(G)=0\) or \(p(V)=0\). There is also an issue \(J\) of six. The only other conditions are mixing on \(J\), \(p(A)+p(J)=d\), and \(d=1\) or \(p(J)=0\). Here \(p\) means parity, sums are modulo two. The prescribed order uses \(3K+2+2i\) payments: \(3K-3\) for the first supply, three for the guard, \(2i\) further crosses and two final payments. The entire roster has \(s+6\) members where \(s=6+v+b\). At \(d=0\), \(A\) has even total, independent of the separate even \(J\). In \(A\) the ordinary collection of size \(b\) begins with \(\sum(|S|-2)=6K-6\).
* For the comparison of \(G\) with \(Q\), interchange their two disjoint final payments. Use \(m=n+\ell\). For the comparison of \(X\) with \(Q\), use \(m=2n+\ell\), finish \(G\) in advance and give each comparison one more original six with its own \(d'\). Double one pair of this additional six for \(X\). At \(d'=0\) the four survivors \(R\) and \(X\) mix at total one. At \(d'=1\) the total is zero, \(X\) mixes, and \(R\) is free. Indeed the required condition besides the total and mixing of \(X\) is \(M(R)\) or \(p(X)=0\). A constant \(R\) can occur only at odd entrance. Interchange this last payment issuing \(X\) with the one issuing \(Q\).

The complete host consists of \(t=n(s+6)+6\ell\) names in the first comparison, and an additional \(10n\) in the second. It is **one** permission part. For \(G,V\), the ordinary stock and \(J\), flip any member with a spare by changing \(d\), as in the cited proof. Keep \(G\) even for a body flip or \(V\) even for a \(G\) flip. Fit the required total on another group. For the new ten, start at \(d'=0\), hold both tails mixed, and flip the tested member and the odd spare together, moving to \(d'=1\). Thus every name meets the same spare, with the other letters fixed at suitable values in each test. The menu is complete. Earlier divisions could never have rejoined, and the final table pulls back through every prescribed payment. These facts check the whole preparation for both entrance parities and both orders.

For each of the \(2^n\) settings make the first of the two last payments in each comparison in one sweep, then the second in the same order, using consecutive global births. Match roles and receipt slots once throughout. All unmarked tests agree by this matching. Each named payment has probability \(2/[N_j(t_j-1)]\) at global size \(N_j\) and current host size \(t_j\). The orders have equal prices. Earlier preparations also have positive price, with the same formula using each current paying part. There is no claim of a uniform cost as \(n,K,\ell\) grow. Replacing a marked \(Q\) by an older intact full ordinary six of the same stock just permutes the whole relation. Both mark rules below commute with that permutation.

## Free release and the first touches

At the first free host service, two distinct spares pay with probability
\[
                  p_*=\frac{36\ell(\ell-1)}{t(t-1)}.
\]
At the two backward orientations the two paying spare parities toggle. Every nonpaying entrance is therefore even. Conversely every such section extends. This gives exactly the independent full comparisons at even entrance just described. Count every failure of this release as a possible error. At fixed \(K,n\) the error tends to zero as \(\ell\) grows. All outside work is included. The first host service has auxiliary waiting time exponential of rate \(t\), independent of its pair. The chance of this release on the *next global birth* would have an extra factor \(t/N_0\). We never discard exterior draws.

Two estimates after release will be used. Track the ordinary groups outside \(G,V\) and put \(L=4K\). By the [ordinary supply bound](../../AFTER-RESET-20261214-001/successor/proof.md#a-lower-bound-from-the-ordinary-six-through-every-possible-wait), the chance \(Q\) fails to make four singles followed by its compulsory payment, or the collection falls below \(L\) before then, is at most
\[
       \epsilon_K=2^{-(6K-6-L+1)/2}+14/(3L-7).
\]
On the good event \(Q\) cannot become a separate untouched six first. All four singles meet unmarked partners, leaving an opposite pair and then one independent mixed-even issue. The first use of \(Q\) has rate at most 12, as each of its six pays with hazard two.

For \(G\), set \(d_*=v+6\). With probability at least
\[
  1-2^{-(6K-6-L+1)/2}-(d_*-1)/(3L+d_*-1)-6/d_*,
\]
the first hit of \(G\cup V\) pays one member of \(V\) with an outside member. This is the [first-touch calculation](../../AFTER-RESET-20261214-001/successor/guarded.md#all-first-touches-compete) with this ordinary stock. Up to the hit the body and guard remain in the common part except on charged exit. Toggling the body forces the untouched \(G\) even and independent. The waiting time to the hit is bounded by the first time one of these \(d_*\) names is itself drawn first, of rate \(d_*\). Since \(v\) tends to infinity and \(v/K\) tends to zero, this isolation occurs in time tending to zero in probability. The error estimates include all possible earlier waits. No turns in the marked parts are preferred.
