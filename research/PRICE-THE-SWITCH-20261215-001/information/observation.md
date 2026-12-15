# Which observer receives the information

At fixed deterministic rank \(n\) let \(N=8+4n\). The unknown earlier history has its ordinary unconditioned distribution from the one seed. A future tape \(F_n\) records all unrestricted subsequent paid pairs, with a consistent correspondence of names and each fresh issue's slots. The complete named partition \(\Pi_n\) gives every currently legal pair. The unlabelled histogram \(Y_n\) counts parts jointly by size and least missing-word weight, and \(W_n\) attaches each weight to the corresponding named part.

## With a matched opening partition

From \(F_n\) alone one can compute the original-input pieces and the first time exactly \(N/4\) raw sums remain flexible. At that almost surely finite time the number of such flexible pieces within each *given* original part \(P\) equals \(w(P)\). This follows by putting one 1 in each of its flexible pieces in the certified original cube, observing \(w(P)\) cannot exceed their number, and summing the two sides to \(N/4\). Therefore \(H(W_n,Y_n\mid F_n,\Pi_n)=0\). Supplying \(\Pi_n\) makes both conditional information bounds [proved here](longer.md) exact identifications with their respective conditional entropies. The tape determines an answer on this one free history. It is unnecessary to observe different possible later births on copies of the opening. [Whole-state stopping test](../../KEEP-THE-BLOCK-20261215-001/futures/count.md) · [Part-wise count](../../KEEP-THE-BLOCK-20261215-001/futures/ordinary.md)

A deterministic future horizon also suffices for the information bounds. For example observe \(\lceil N^7\rceil\) subsequent births. The [uniform waiting bound](../../KEEP-THE-BLOCK-20261215-001/scale/clock.md) gives failure probability at most

$$
 \binom{3N/4+1}{2}\prod_{i<\lceil N^7\rceil}
                  (1-2/(N+4i))=O(1/N).
$$

The product estimate follows by integrating \(2/(N+4t)\). Failure is identifiable from the tape. Given the partition the weights form a composition of \(N/4\), so on failure at most \(N/4\) further bits specify them. The remaining conditional entropy is \(O(1)\) and the stated growing lower bounds still follow. This loose horizon is an existence and pricing bound.

## Removing data from the opening observation

Let \(\Phi_n=(\Pi_n,W_n)\), a function of the complete opening relation \(S_n\). Since \(\Pi_n\) is part of \(\Phi_n\), the chain rule at the supplied bare roster \(\mathcal U_n\) gives

$$
 I(S_n;F_n\mid\mathcal U_n)\ \ge\
 I(\Phi_n;F_n\mid\mathcal U_n)
 =I(\Pi_n;F_n\mid\mathcal U_n)+I(W_n;F_n\mid\Pi_n)
 \ \ge\ c n.
$$

This conclusion receives **no opening permission information** from the observer. It concerns information between the entire named opening description and the actual matched future, and does not say the future recovers that entire description. It also holds if both openings and their later tapes are transported under a single independent uniform permutation of the \(N\) original names, with deterministic or independent matched new slots at each subsequent birth. The entropy proof can further disclose this permutation and use the original exchange classes, which agree even by physical identity. The proof with the physically named \(\Pi_n\) is stronger than one conditioned just on the opening size multiset \(B_n\).

For the *anonymous* score alone, \(H(Y_n\mid B_n)\ge H(Y_n\mid\Pi_n)\) because \(B_n\) is determined by \(\Pi_n\). This quantifies how much the mere sizes leave undetermined. Replacing the supplied matched partition by its size multiset can also remove the means of assigning the recovered flexible pieces to original parts. The conditional entropy inequality by itself does not prove \(I(Y_n;F_n\mid B_n)\) has the same growth rate.

The anonymous score permits a general sublinear upper bound. It is a multiset of integer entries with \(1\le w\le s\) and total size exactly \(N\). For \(a>0\) the number of possible histograms is at most \(e^{aN}\prod_{s\ge1}(1-e^{-as})^{-s}\), by allowing all multiplicities independently. The logarithm of this product is at most \(a^{-2}\sum_{\ell\ge1}\ell^{-3}\), since \(\sum_{s\ge1}s e^{-a\ell s}=[2\sinh(a\ell/2)]^{-2}\le (a\ell)^{-2}\). Choose \(a=N^{-1/3}\). It follows that \(H(Y_n)\le C N^{2/3}\). This distinguishes the unnamed sum readouts from the linear information possible when each minimum is assigned to its own named part. The growth order within these bounds remains open.

There is an exact obstruction to certain recovery by a reader who gets \(B_n\) and a tape with no attached opening roles or birth-order information. Every reachable whole state of size \(N=4k\) admits a cube on a perfect matching of the names, with \(k\) pairs opposite and \(k\) pairs equal. Take the same canonical physical list in which each of the \(2k\) pairs pays, and the new six of each of the \(k\) designated equal pairs receives its odd-requiring four-payment test. Under a once-uniform anonymous initial correspondence, each opening has positive probability that its matching is aligned to this fixed list and the whole list is paid. The terminal relation of all such histories agrees by identity. All their subsequent named and anonymous tape laws therefore agree on this positive common component. This proves that every two distinct values of \(Y_n\) occurring at the same \(B_n\) remain ambiguous on some future data for that observer. The growing entropy bound ensures such pairs of values occur for all sufficiently large deterministic ranks. [Exact common-cube and list proof](../../KEEP-THE-BLOCK-20261215-001/futures/decision.md)

This common-component argument proves a failure of exact recovery from anonymous data. Its event may have very small probability as \(n\) grows. It gives no uniform upper bound on the information in an anonymous tape. With absolute birth-slot identifiers and no partition, a permutation arbitrary across old names can conflict with the physical identifiers; that is a separate observation. Supplying the entire opening missing relation fixes all its ordinary future probabilities and leaves the later draws conditionally independent of the earlier growth history. Neither the small return probabilities nor the aggregate information bounds establish regeneration of an indefinitely continuing causal line.
