# Earliest literal differences between two actual choices

The shortest individual difference occurs after seven births from the eight-name odd-or-constant seed. The shortest difference in joint permission occurs after eight births. These totals end before trying the final proposals. Both witnesses begin with `(1,2), (3,4), (5,6), (7,9)`. Every written prefix passes K1–K3 under the actual conjoin-and-forget rule. Each of the two initial alternatives is offered and leaves the other’s inputs available but refused. [Individual replay](individual.json) · [Joint replay](joint.json)

| Final test | Alternatives, in order of results | Identical continuation | Proposals on common outputs | Results |
| --- | --- | --- | --- | --- |
| One offer | `(8,15)` or `(10,21)` | `(11,12), (13,27)` | `(39,45)` | Yes / no |
| Two disjoint offers | `(8,15)` or `(21,27)` | `(10,11), (28,29), (30,31)` | `(39,45), (40,51)` | Joint yes / no |

For the second row, both proposals are individually legal after either choice. Both orders of the joint trial give the result shown. Withholding the choice leaves both legal together. Every common old input is literally the same name on the two branches. The two alternatives’ own outputs are given distinct names, and all final proposals use only outputs of common births. Fourteen common old names remain available at the final joint test. The test therefore leaves those names in the relation while restricting the reported proposals to fresh distinctions. [Joint replay](joint.json)

The fixed common correspondence already changes exact measurements. In the shortest joint example 415 of the 496 common pair entries differ. For instance $d(39,45)$ is $129/833$ after the first alternative and $11/47$ after the second, with $u(39,45)=1/2$ in both. This excludes a measured match on the fixed common names. Replaying with new numbers in reverse order transports both answers. [Exact comparisons](joint.json)

## Why the search gives a minimum

At one common birth, its six fresh names have all mixed words of some fixed parity at a supporting exterior. Up to two disjoint pairs in this six can be opposite at once, with the last two names fitting the prescribed parity. All orientations then remain mixed. Thus a single common birth cannot distinguish the proposed meetings.

After exactly two common births, the earlier output $U$ has four to six survivors and the later $V$ has six. Fix the exterior of these two groups. Undoing the second birth tests both paid orientations. When it used zero $U$ names the old $U$ stays mixed. When it used one, the remainder of $U$ must be mixed to accommodate both values of the used name. When it used two, a constant remainder can extend precisely when the used pair is opposite. In each case at any admitted pair of group parities the two groups vary independently through the resulting full or mixed parity slices. The later group is always mixed.

Two internal proposals can always be jointly prepared inside such slices. A four-name group with both pairs marked can use two opposite pairs in its even slice, or one opposite and one equal pair in its odd slice, so every orientation stays mixed. An offered cross between groups certifies a parity pair and its simultaneous reversal at one exterior. Two crosses use these same two rows, keeping at least two unmarked mixed names in each group. With one cross and one internal proposal, put opposite letters on the internal pair, keep unmarked letters in the other group mixed and fit the two parities. Thus two individually legal disjoint proposals cannot differ jointly with only two common births.

The enumeration processes total lengths in ascending order. Each common starting cut takes one representative of each reachable typed incidence tree. Available names at the same knot can permute without changing the entire missing list. We use this symmetry simultaneously for both rival pairs and for common births. Each step also checks residual multiplicities so two proposals on the same supplying knots cannot reuse a name. After the fork the two labelled incidence trees share one list of available common names. They are kept together in the search key. The common continuation enumerates every legal holder pair in their intersecting menus, and at its end tests proposals on common outputs only. The joint search tests the second proposal’s permission after taking the first, with disjointness and both individual permissions checked. The first positive case is then verified physically in both orders. [Incidence coverage](../../TWO-COUNTS-20261212-001/tree/check.md#complete-history-cover) · [Joint permission criterion](../../READ-THE-NEXT-SIX-20261212-001/criterion/proof.md#predicting-joint-permission-before-any-birth) · [Checker](check.py)

All smaller admissible totals were exhausted in each search. At the first positive totals the individual search scores 6 offer types at 2 matched endpoints and the joint search scores 11,534 joint types at 812 matched endpoints before stopping. All earlier lengths have no competing fork on the relevant starting cuts. The first positive levels are partial by design. [Individual search counts](individual.json) · [Joint search counts](joint.json)

## Released-six and older-tape controls

The six-birth opening `(1,2), (3,9), (4,10), (5,11), (6,12), (7,8)` releases the independent mixed-even six `39–44`. All 45 disjoint proposal pairs on that six coexist. Every possible first birth is equivalent under permuting the six, and on its 10 available descendants all 630 disjoint proposal pairs coexist. The first competitor in this released-six case can occur after the two preparatory births below. [Released-six replay](target.json)

| Preparation on released six | Actual alternatives | Common births | Final proposals | Joint results |
| --- | --- | --- | --- | --- |
| `(39,40), (41,45)` | `(42,46)` or `(43,51)` | `(52,53), (54,55), (47,48)` | `(63,75), (69,76)` | Yes / no |
| `(39,40), (45,46), (41,42)` | `(43,51)` or `(44,57)` | `(52,53), (54,55), (47,48)` | `(69,81), (75,82)` | No / yes |

Both controls give the same results after removing the 26 spectator names from the missing list by the verified product factorization. With both alternatives withheld, the later proposals are jointly legal. All final proposals are individually legal, and each test uses the same four reported names on both arms. [Named controls](target.json)

The advisor’s check at the first 13 births of the older 49-birth tape also passes. Taking `(4,75)` leaves `21–26` with only even mixed words, while `(76,81)` permits both parities. Triply doubling that same six gives `(93,99)` and `(100,105)` individually legal, with joint no / yes. After actually taking `(93,99)` in both histories, three more common doubles on the intact six `105–110` give `(117,123)` and `(124,129)`, again jointly no / yes. This last check uses the outputs of those new common births only. [Advisor prediction](../../../docs/ADVISOR_HIVEMIND.md#consultations) · [Physical outcomes](target.json)

## Reproduction

From the repository root with the predecessor checker’s dependencies in `.venv`:

```sh
set -eo pipefail
part=research/WHICH-CHOICE-20261212-001/search
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --pilot
timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/target.json"
for mode in individual joint; do
  timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
    .venv/bin/python -B "$part/check.py" --mode "$mode" --last-total 9 | cmp - "$part/$mode.json"
done
```

The physical pilot took 0.17 s at 44,168 KiB peak RSS. The controls took 0.99 s at 51,716 KiB, the individual search 0.24 s at 45,604 KiB and the joint search 2.69 s at 86,152 KiB. All runs used a 512 MiB address-space cap.
