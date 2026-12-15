# An upper bound on the entropy of the opening sizes

For the uniform eligible-name, uniform-partner drawing from the single seed, let \(C_n(v)\) count all permission parts of size at least \(v\) at deterministic rank \(n\). With the ordinary exponent \(\alpha=0.87382233467\ldots\), there is an absolute constant \(C\) such that for \(v\ge1\),
\[
   {\mathbb E} C_n(v)\le C(n+2)v^{-1/\alpha},\qquad
   H(B_n)=O\big((n+2)^{\alpha/(1+\alpha)}\big).
\]
Here \(B_n\) is the whole unordered size multiset, and entropy is in bits. In particular the second bound is an upper bound on information shared by the opening sizes with any observation. The [conditional lower bound](proof.md) concerns information in the full opening *given* all these sizes and is a separate quantity.

To bound the count put \(x=v/[2(n+2)^\alpha]\). Every displayed part is either on the seed's largest-child succession or on a distinct succession begun at a nonlargest child. For launches in \(j\in[h,2h)\), \(h\ge1\), the chance that a launch of size \(a\) qualifies at \(n\) is at most \(C x^{-2}(h+2)^{-2\alpha}(a^2+a)\), by testing whether any descendant ever exceeds \(x(r+2)^\alpha\). The sum of the initial squared sizes plus sizes of these launches has expectation \(O(h+1)\), since this holds even for all launches through \(2h\). Their total expected count qualifying at \(n\) is therefore at most \(Cx^{-2} h^{1-2\alpha}\). The looser test which counts a crossing by any descendant is valid because every actual final part has just one continuing succession at that rank. [Squared-size count](../visits/mass.md) · [Conditional family estimate](../../ONE-COMMON-LOSS-20261214-001/unmarked/estimates.md#when-a-new-family-is-small)

When \(q=(n+2)v^{-1/\alpha}\ge1\), take \(b=\max(1,\lfloor q\rfloor)\). At most \(C(b+1)\) successions start by \(b\), including the seed. The remaining intervals with \(h=b,2b,\ldots\) have total bound \(Cx^{-2}b^{1-2\alpha}=O(q)\), using \(2\alpha>1\). For \(q<1\), include all intervals starting at \(h=1,2,4,\ldots\). The seed's own succession has probability at most \(Cx^{-2}\) of qualifying, by the same crossing bound with initial size eight. Thus the expectation is \(O(x^{-2})=O(q^{2\alpha})=O(q)\) in this range too.

For a nonnegative integer count of mean \(\mu\), its entropy in bits is at most
\[
 g(\mu)=(1+\mu)\log_2(1+\mu)-\mu\log_2\mu,\qquad g(0)=0.
\]
This follows from nonnegative relative entropy with respect to a geometric variable of the same mean. The function is increasing and concave. In each dyadic size interval \(d\le v<2d\), \(d=1,2,4,\ldots\), record the \(d\) multiplicities, padding impossible sizes with zeros. Their combined mean count is at most \(C(n+2)d^{-1/\alpha}\). Subadditivity and concavity give an entropy contribution at most \(d\,g(C(n+2)d^{-1-1/\alpha})\), regardless of dependence between multiplicities or intervals.

Write \(p=1+1/\alpha\) and \(J=(C(n+2))^{1/p}\). For \(d\le J\) use \(g(y)\le C'(1+\log y)\) at \(y=(J/d)^p\ge1\). The dyadic sum is bounded by \(C''\sum_{d\le J}d(1+\log(J/d))=O(J)\). For \(d>J\), use \(g(y)\le C'y(1+\log(1/y))\) at \(0<y<1\). This gives a sum of \(O(J)\) because the terms are at most \(C''J(d/J)^{1-p}(1+\log(d/J))\), and \(p>1\). These multiplicities determine exactly \(B_n\), which proves the entropy bound. The proof gives no matching lower bound on \(H(B_n)\).
