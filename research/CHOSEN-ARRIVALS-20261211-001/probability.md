# Uniform draws among present physical pairs

**Proposition.** In each version, under equal weight on distinct offered physical pairs at each birth, with conditional probabilities given by the current pattern, the order is fair almost surely. Consequently the fair-order results apply. This uses the interpretation, availability and single-target results in the [growth proof](proof/proof.md). No independence of later choices from earlier ones is assumed. No rate of a particular arrival winning is asserted.

This weighting is supplied. Fairness here is about a continuously available pair. It does not guarantee that each alternative for the same target gets written.

## Count ordinary choices separately

After the five or six initial knots there are only finitely many assignments of initial roles, bounded by a constant. For any finite history its compatible assignments form a decreasing nonempty family. At a stage with n additional knots put in O any offered pair that implements an ordinary action in **at least one** current assignment. Include all finishes in O. Let D consist of the remaining pairs. All members of D implement a revised meeting in any assignment that admits them. This partition uses the present, with no choice of a future surviving assignment.

There is a constant C with

    |O| ≤ C(n+1).

Indeed each completed production has a bounded number of ordinary advance partners and ordinary meeting partners in each assignment. There are finitely many kinds, at most one label for each kind and pair of counts, one advancing helper when prescribed, and the disjoint supply intervals bound the ordinary H helpers. There is at most one finish per pending claim. The number of names is linear in n. Summing over the bounded number of assignments is an upper bound. This argument gives no such linear estimate for all possible pairs in D.

On **any finite prefix**, the number of D steps is at most the number of O steps plus one. Read the whole prefix in a compatible assignment. Each D step must have been a revised claim there because that assignment was present when the pair was chosen. Before a second such claim, the earlier target must finish. A later pulse needs the completed product, and a second claim on the same target cannot be made. Each intervening finish belongs to O. In particular there are infinitely many O steps on every infinite history.

## No persistent pair is missed

Fix a pair, an initial assignment and a deterministic starting stage. Consider only histories that retain that assignment and always offer the pair in it but do not use it. Treat the loss of the assignment, the offer or the pair as the end of this event.

If it is an ordinary action in the assignment, the pair is in O as long as the event continues. Decide first between O and D in proportion to their sizes, then uniformly within the selected class. This is exactly the stipulated draw. Immediately before the jth O step there were at most j D steps, so conditional on choosing O the chance to take the pair is at least 1/(2Cj), increasing C if necessary. This holds for each possible past, including all intervening D choices. Multiplying the corresponding upper bounds on avoiding the pair through successive O steps gives zero in the limit, since the harmonic series diverges. The argument uses the conditional draw inside O, without conditioning on survival of the event into the future.

If the pair is a revised claim, every D step ends the event. It either loses the specified assignment or takes a claim on its sole current revised target. The pair itself might belong to O because of another assignment. Even then the conditional probability of ending the event is at least

    max(1, |D|) / (|O| + |D|) ≥ 1 / (C(n+1) + 1).

The product bound again tends to zero. An unclaimed physical pair cannot change its action inside a fixed compatible assignment because its inputs and the makers of its inputs stay fixed.

Finally the finite set of surviving assignments stabilizes along each history, and the availability of each action in a surviving assignment persists until it is spent or its target claimed. More explicitly, for a pair offered forever after some stage, some surviving assignment offers it infinitely often. In that assignment the inputs are already present, their interpretation is fixed, and a lost target never reopens. It therefore offers it continuously from some stage. Taking the countable union over starting stages, assignments and pairs (names can be numbered on introduction for this proof) proves the result. The numbering supplies no input to the growth rule.
