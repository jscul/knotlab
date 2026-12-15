# How many different roles appear on a single freely drawn succession?

Start at the first birth from one knot. Mark the new six. At the physical payment that spends the last of those six, move the mark to its six. Continue without changing a draw. Use uniform eligible first name then uniform legal partner.

For each fixed \(k\ge4\), call the \(k\) [specific matched roles](roles.md) a comparison. We credit a comparison only when **every** role occurs, each at some observed generation. At these visits the whole unmarked local part agrees up to renaming and the marked future distributions differ. The rest of the world may have grown during the comparison. Each role can also have been reached at the same physical time in matched alternatives from the same start. We do not condition the history on having occurred by a deadline.

**On one continuing succession**, almost surely the largest credited comparison by generation \(d\) is at least
\[
       c\sqrt{\frac{\log d}{\log\log d}}
\]
for all sufficiently large \(d\), for some fixed \(c>0\). In particular every fixed comparison occurs infinitely often. This growth concerns the largest comparison seen so far. It does not say that information about any fixed origin lasts, that each successive birth adds another independent bit, or that the free draw has discovered an order for a specific intended effect.

## Proof

Every two-generation transition has a uniform conditional probability at least \(\delta=32/765765\) of entering a fresh independent mixed even six at its end. This is the [local return bound](passive.md). The next two generations have a specified finite sequence of \(L=k^2+8k-3\) family payments reaching any designated one of those \(k\) roles. There is no requirement on how long service takes against the exterior. Even charging the entire six's family, a specific payment at index \(t\) starting at zero costs at least \(2/[(6+4t)(5+4t)]\). All competing choices are included. Thus a block of four observed generations from **any** history reaches that role at its end with probability at least
\[
 b_k=\delta\prod_{0\le t<L}\frac{2}{(6+4t)(5+4t)}
      \ \ge\ \exp[-(4+o(1))k^2\log k].
\]
For the inequality one can use the smallest factor in every position. This lower bound has no effect on the actual draws. In particular, it is not a prediction of how often a generic difference occurs.

On each successive disjoint four-generation block the same lower bound applies conditional on the entire past. For \(d=2^j\) the chance at least one role has not occurred by \(d\) is at most
\(k\exp[-\lfloor d/4\rfloor b_k]\).
Take \(k=\lfloor\eta\sqrt{\log d/\log\log d}\rfloor\) with \(0<2\eta^2<1\). Then \(b_k\ge d^{-2\eta^2-o(1)}\) and the failure bounds sum to a finite number over \(j\). Their tails tend to zero, so almost surely only finitely many failures occur. Monotonicity between consecutive powers of two gives the result. For a fixed role at a fixed \(k\), repeat the argument from every fixed generation. No independence across trials is required.

## Which clock?

Use the [independent exponential clocks for the uniform first-name drawing](../../PASS-THE-ODDS-20261214-001/free/proof.md#how-many-trials-happen-on-one-drawn-history). They are a proof device only. A live name is spent at rate two, one as first and one via its partners. Its chance of surviving another time \(t\) while it remains available is \(e^{-2t}\). Thus the duration \(D\) of any observed generation satisfies
\[
 e^{-2t}\le\Pr(D>t\mid\text{past})\le \min(1,6e^{-2t}).
\]
These bounds require no independence between the six names. The conditional mean of \(e^D\) is at most seven and that of \(e^{-D}\) at most \(2/3\), by integrating the tails. Iterating these bounds and applying the first-moment inequality gives exponentially summable bounds for total duration through \(d\) exceeding \(3d\) or falling below \(d/4\). Thus the number of observed generations through auxiliary time \(t\) is of order \(t\), almost surely. Through physical draw \(n\), auxiliary time is \((1/4+o(1))\log n\). On **this** line the guaranteed lower scale by physical birth is therefore only
\(\sqrt{\log\log n/\log\log\log n}\), up to a constant.

## Looking across different starts

Allow observations on **all** the separately supplied independent sixes in the same freely drawn world. The [reserve-family proof](../../PASS-THE-ODDS-20261214-001/free/proof.md#how-many-trials-happen-on-one-drawn-history) supplies some deterministic \(\rho>1,T<\infty\) and eventually at least \(\rho^j/2\) fresh independent trial starts by time \(t_0+jT\) at generation \(j\) of its selection. Conditional on the selection, their separate internal trials are independent. The proof uses neither prior selection of a successful trial nor information about the trial's future.

Use the same named sequence in each trial. Its time is independent of its order and has mean \(\sum_{t<L}1/(6+4t)=O(\log k)\). Put \(k_j=\lfloor\eta\sqrt{j/\log j}\rfloor\) for \(0<2\eta^2<\log\rho\). Each trial reaches any one specified role within time \(j\) with probability at least \(\frac12\exp[-(2\eta^2+o(1))j]\) for large \(j\). The bound on missing at least one of the \(k_j\) roles by \(t_0+j(T+1)\) is at most
\[
 k_j\exp\left[-\tfrac14\rho^j\exp\{-(2\eta^2+o(1))j\}\right].
\]
Again the sum is finite. Taking \(j=\lfloor\log n/[8(T+1)]\rfloor\) gives the larger lower scale \(\sqrt{\log n/\log\log n}\) by physical birth \(n\). This is a comparison across different trial origins. No conclusion about a continuing cause follows from this second estimate.
