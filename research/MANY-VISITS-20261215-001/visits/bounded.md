# A surviving line could always be found with bounded local work

[First-turn theorem](proof.md) · [Many unused copies](growth.md)

**Corollary.** There are finite constants \(B,R\) depending only on the law and comparison such that, almost surely on survival from a fixed loss, at least one surviving line eventually has both properties below.

* Every payment along its actual succession of parts, even between the chosen losses, acts in a part of size at most \(B\).
* From each chosen loss the next chosen loss is among the first \(R\) later payments of the **entire family** left by that loss, counting every daughter.

The bounds concern the part where the line proceeds and the number of family payments until the next link. There is no bound on delay in global ranks, the whole population, or the sizes of unrelated parts. One need not know a bound on how long it takes to reach the first such loss.

For each \(f\) of the finite list in the first-turn theorem, choose a finite route to \(X_f\) with a fresh reproduction test of mean above one at fixed whole-family rank \(r_f\). Take the event \(E\) that somewhere on this **actual** history a reached payment of some such \(X_f\) starts an infinite repetition of its own rank test, always restarting from unused copies. This is measurable by intersecting the events of reaching every finite generation. It has a uniform positive conditional chance at a reached \(f\), by its fixed finite path, the [finite positive criterion](../../RESTARTING-SIXES-20261214-001/positive/proof.md#two-ways-of-counting-fresh-copies) and the finite list. By the first-turn theorem \(E\) occurs almost surely on survival. If there are no positive types the corollary is vacuous.

Choose an infinite branch of the actual finite-offspring construction. Between consecutive accepted copies each link uses a genuine causal loss of the physical family during this trial. Each resulting part of the chosen child is untouched from its payment through the registration rank. Thus when its next trial begins no uncounted payment in **its** family elapsed during the rest of the preceding trial. Within a trial, payments in the family of any intervening loss are a subset of all trial payments. The bounds therefore hold with \(R=\max_f r_f\) and \(B=\max_f(v_f+4r_f)\), where \(v_f\) is the total size immediately after the source \(X_f\) paid. External work is still real and charged by the law.

The route through \(X_f\) may be identified retrospectively. Neither constant is evaluated. A proof ruling out every finite such allowance would settle extinction. Failure below one particular cutoff would not. A one-time finite-rank witness was already equivalent to a positive survival **probability**. The new conclusion locates a bounded repetition on almost every **surviving history itself**, even one whose first apparent line wanders through larger and larger payments.
