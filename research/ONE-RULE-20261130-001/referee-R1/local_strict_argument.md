# Equal strict majorities on a connected system with a loose distinction

Let a finite connected system consist of not-all-equal laws, each on at least three distinct places. Each distinction has one or two holders, and at least one distinction has a single holder. Choose three pairwise disjoint blocks of three distinctions. Suppose each knot contains at most one member of each block. **There is an allowed state with all three majorities 0 and another with all three majorities 1.** This rules out a strict bound triple at every ordinary connected grown stage with these properties.

The argument uses an exact finite enumeration, independent of the number of knots or distinctions. The six-knot fixed positive control is closed. Its success under the same strict condition provides a check on the loose-distinction hypothesis. [Fixed controls](local_controls.json)

## Eliminating the unread distinctions

Fix the nine read values. To track the remaining variables, use the ordinary graph of their holders. Each shared unread distinction joins its two knots. Each loose unread distinction occurs at one knot. Consider each connected part separately.

1. **An unread loose distinction suffices to extend any fixing.** Choose that distinction for the last knot to settle. Choose a tree of shared unread distinctions reaching all knots in the part, and assign any other unread distinctions arbitrarily. Settle knots from the ends of the tree inward. At each knot its last free distinction can take the opposite of a value already present. At the last knot its chosen loose distinction is still free.
2. **A cycle of shared unread distinctions also suffices.** Keep one cycle and a tree reaching it from every remaining knot. Assign any other unread distinctions arbitrarily, then settle the attached knots inward. An even cycle admits alternating values. In an odd cycle, choose one knot where the two consecutive values will agree and alternate around the rest. That knot has at least one further place with an assigned value. Give the two agreeing distinctions its opposite. This includes the even cycle made by two knots sharing two unread distinctions.
3. **The remaining part is a tree with no loose unread distinction.** Give its knots two alternating signs. Complement every occurrence at the knots of one sign, which preserves every NAE law. The two occurrences of each shared unread distinction now have opposite signs. For nonempty lists `P,Q`, eliminating `t` from `NAE(t,P)` and `NAE(¬t,Q)` leaves exactly `NAE(P,Q)`. Indeed there is no extension precisely when every entry of both lists has the same value. Successive elimination leaves one signed NAE on this part's read occurrences. Every connected group of `v` contracted knots has at least `3v−2(v−1)=v+2` remaining occurrences, so the lists being joined are nonempty. Opposite occurrences of one read variable make this constraint automatically true. Repeated occurrences with the same sign give one literal and consume two of that distinction's holders.

Thus constraints from different parts act together only on the nine read distinctions. There are 64 raw words giving three zero majorities, since each block contains either zero ones or one of three possible ones. Excluding all 64 would require a collection of signed constraints whose excluded words cover them all.

## Why a loose read occurrence is necessary for such a cover

Suppose there is a cover and choose an inclusion-minimal one. All unread places of its constituent trees already have two holders within the chosen knots. If every read distinction occurring there also had two holders there, these knots would form a closed part of the original system. Connectedness would make it the entire system, contradicting the loose distinction. Some read distinction therefore occurs exactly once among the chosen parts. Call it `x0`, in the first block. Its one part is essential. It excludes a word `w` among the 64 that every other chosen part allows. By construction all other parts omit `x0`.

To check that such a collection is impossible, list possible signed constraints. For a tree with `p` knots of one sign and `q` of the other, let `r,s` count read occurrences on the respective sides, counting a repeated literal twice. A single knot contributes exactly one distinction from each block. For a tree with more knots, `p,q ≥ 1` and the following bounds hold.

- The tree has `p+q−1` shared unread distinctions. Each contributes one occurrence per side. Thus `3p ≤ p+q−1+r`, `3q ≤ p+q−1+s`, and `p+q ≤ r+s−2`.
- Count the occurrences of one block on a given side. Strictness bounds that count by the number of knots on the side.
- Each read distinction occurs at most twice overall. Only one occurrence of `x0` is available to the selected constraints.

Those are necessary conditions, which suffices here. The enumeration allows every signed constraint meeting them, including every permitted distribution of repeated literals. For the same signed support it keeps the minimal repeat counts. Reducing a repeat count keeps the excluded words and uses fewer holders. Complementing all its signs also leaves a constraint unchanged. Constraints excluding none of the 64 words can be discarded.

Up to permuting distinctions within blocks and exchanging the last two blocks, there are **nine** possibilities for the critical word `w`. In the first block its one is absent, at `x0` or at a different member. Among the remaining two blocks, zero, one or two contain a one. The first six cases are immediate. With the other two first-block members 0, flipping `x0` keeps the majority 0, repairs its one signed constraint and preserves every other one. The conflicting signed constraint has at least two distinct variables. A tree giving a constraint on a single variable would have at most two read occurrences, fewer than the minimum `v+2`.

## Exact check of the nine cases

For each critical word, the distinguished constraint must contain `x0` exactly once and exclude that word. Every other constraint must admit that word and omit `x0`. Within either class a choice can be replaced by a constraint excluding a superset of its words and using no more of any distinction. This retains the distinguished constraint's role, preserves the cover, and allows all capacities to hold.

Two enumerations agree entry by entry on **9,418** signed-constraint and multiplicity records. One uses cardinality constraints on the nine holder counts and solves the resulting finite Boolean formula. The other directly chooses a constraint covering a remaining word, tracks the spent holder counts and explores every admissible choice until a word is uncovered or all 64 are covered. For the three cases in which the first block's one is at a different member from `x0`, the direct enumeration visited **3,933, 3,164 and 3,134** calls respectively. None admits a cover. Flipping all distinctions in a constructed or guaranteed state interchanges the two equal-majority words. [Boolean check](local_unread.json) · [Direct enumeration](local_unread_verify.json) · [Exact catalogue comparison and small truth-table controls](local_crosscheck.json)

A smaller check uses only the nine read distinctions and takes every law directly on one place from each block. There are 27 possible supports. Among 15,246 nonempty sets satisfying the two-holder bound, the inclusion-minimal covers are 54 sets of four laws and 432 sets of six. Every distinction used by those sets has both holders in the set. The six-law fixed example appears in the reduced catalogue and covers all 64 words, with each law essential. [Fixed-family enumeration](local_strict.json)

From the repository root, run the scripts below. The pilot for the direct check uses one of the three cases that requires branching. The original Boolean check takes under ten seconds on the recorded configuration.

```sh
ulimit -v 2000000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
d=research/ONE-RULE-20261130-001/referee-R1
for check in local_strict local_unread local_unread_verify
do
    .venv/bin/python -B "$d/$check.py" --pilot
    .venv/bin/python -B "$d/$check.py"
done
```
