# An exact finite test of all competing losses

[Law and question](../plan/family.md) · [Why bounded lines matter](../../MANY-VISITS-20261215-001/visits/bounded.md) · [When a whole part becomes independent](../../RESTARTING-SIXES-20261214-001/positive/proof.md#what-a-fresh-payment-carries)

Fix a loss \(h\) in a reachable finite history. At every payment draw a uniform eligible name and then a uniform legal partner. For integers \(B,R\ge 1\) count every causal line from \(h\) satisfying the following two restrictions.

* Every acting part on its physical descent has size at most \(B\) just before payment. This includes \(h\) and every payment between the identified losses in the part through which the line proceeds.
* Each next loss occurs among the **first \(R\)** further payments in the whole family of the preceding loss, including all work in every part it produced and all later descendants of those parts. A loss at the last permitted payment counts.

A loss means at least one pair of surviving names can no longer meet. At each link require [one legal rival](../../MANY-VISITS-20261215-001/context.md) in the acting part of the preceding loss to save a surviving meeting of the later one. Reproduce the full later history in order with the very same inputs and issued slots. The same two names must be able to meet on both versions immediately before the tested payment and only on the changed one afterwards. A watched name may itself be issued later than the source. A missing input, a refusal and a meeting already lost all fail. The rival may differ between links. No restriction on growth itself is imposed.

**Theorem.** At fixed \(B,R\), whether the probability of an infinite such line is positive is decidable by a finite list of rational linear inequalities. The same procedure counts all eligible continuations without duplicating an outcome reached by different links. It gives a finite set of polynomial equations for the probability. There is no claimed practical size bound for the calculation.

## The record at one observation

Treat a reached payment as a possible source until its \(R\)-th subsequent family payment has been tested. An earlier link into a reached payment is settled once and for all at that payment. It need not still work after later draws. A payment made in a separate part cannot by its own replacement change the future of a part already separate before that payment. Thus the family of every later reached source lies within the family of its predecessor. Families of any two paid sources at a given time are disjoint or nested in the physical history. Even if their current rosters coincide, order them by the earlier payment containing the later one.

Start with \(h\) reached and the entire output of \(h\) unused. If its input part exceeds the cap, return zero. In the general record let \(a\) be an oldest unexpired reached payment, so no earlier unexpired payment in the record contains it. Keep

1. the complete prepayment relation in the actual part of \(a\) and the actual chosen pair,
2. the actual list of subsequent payments in its whole family with names and issue slots, and
3. flags for **all** reached payments still in that family, including ones reached by bypassing \(a\).

There is no charge for a flag from the distant past. Its current age is the number of subsequent payments in its own family in the list. Its possible rivals are precisely the alternatives at its birth, tested from that point. Changing the older discovery of the flag is never part of this replay. The list gives the full prepayment relation at each flagged birth. In particular all younger flags inside a record are at ages strictly below the age of \(a\). At entry that age is less than \(R\). A reached payment can have several explanations. One flag suffices, since all give the same actual relation, family and future rivals.

Two observations are the same for this calculation if there is one matching of the complete stored data, including the original relation, paid pair, later tape, issued slots and flags. One can instead just use the literal tables with initial names enumerated in a fixed order and fresh slots in list order, transporting all records accordingly. There are at most \(B+4+4R\) current names through a trial, and at most \(B+6(R+1)\) different names ever needed in this record including spent names. Rival payments also use only these slots. No previous outside labels are needed.

## From a record to the next records

Continue until the age of \(a\) is \(R\). With \(v\) names in its current family give each legal unordered pair in a part of size \(s\) probability \(2/[v(s-1)]\). With outside names present, this is exactly the next family payment conditional on its being next within the family, regardless of its global rank. Independent first-name clocks justify the calculation and give a finite global rank to every finite family step almost surely. Here and below parts are actual complete permission parts. A rival can have a different division.

For every new actual loss, try **every** unexpired reached source containing its acting part. Count this step in the age of each such source. Check the size limit along the actual descent from that source, the age including this draw, and each of that source's legal rivals. For a given rival replay everything in the source family up to the tested payment. Its family includes siblings that do not carry the watch. The rival may keep the siblings coupled. Work in a part already separate at the source is unchanged on both versions, so deleting just that exterior work from the calculation loses no test. Mark the new loss reached exactly when at least one comparison succeeds. In particular a payment in a part larger than \(B\) still advances all applicable counts, even if its descent can no longer carry this link.

Retire \(a\) **after** testing the last payment. Among the remaining reached payments retain the oldest in each maximal family under historical containment. Output one record for each such family, complete with all its younger flags and all the work since its oldest payment. Drop everything outside these families. If none remain, the trial has no children. This includes a case with many actual losses but no eligible success. Keeping an older flag while deleting its nested flags fails if a later link needs one of the latter after the older one expires. Counting them as independent children instead would use the same future twice.

## Why the recursion is exact

At retirement no remaining candidate can use \(a\) again. For each new record its own initial replacement, and all replacements at flags inside it, started when the rest of the present records were already outside the acting part of that replacement. Every payment required to evaluate any of those changes belongs to the retained family or is identically reproducible outside it. No condition on a comparison made earlier to establish an incoming flag remains. Distinct output records therefore have independent internal futures given the past. Their global interleaving does not enter any future family count. These assertions can equivalently be applied at each actual stopping time on independent clocks within the parent. They do not condition a retained history on a later success.

Iterating gives a process of independent families with finitely many possible records. All its one-step distributions are rational, by exhaustive enumeration up to the retirement. Every kept payment really is reached on the original draw, by induction. A line never runs out of records until it ends, since its next payment arrives before its predecessor retires. Conversely an infinite succession of retirements stores infinitely many distinct reached losses, each reached by a finite chain. Each source can have at most \(R\) direct successors. In the tree of chains, repeatedly take a child with infinitely many descendants. This gives an infinite causal line, even if the successive oldest records were **not** themselves joined by direct links.

These statements apply to the physical draws on one history. No observer has been given the power to insist that a selected family acts next. See [the finite inequalities](test.md).
