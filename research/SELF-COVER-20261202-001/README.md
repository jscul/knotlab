# The cover as a rule each knot applies to itself

`SELF-COVER-20261202-001`, on the coordinator's go-ahead of 2 December 2026 (the advisor's direction 1 after ONE-HELD;
B338, toward the recursion rung). An exploratory study, not frozen. Results in `decision.md`, proofs in `proof.md`.

## The question

The built strict tower has so far been supplied as a list of laws. Can one written rule, applied by every knot to
itself under the registered gate with one-distinction births, lay the cover of knots already born? Then the strict
tower would arise from one knot with no list handed in. Is a positive recursion (growth feeding its own output back in)
or repetition? What in the rule cannot be removed?

## The rule and its pieces (scaffolds)

The **self-cover rule** (`selfcover.py`): in each round every distinction gets two new members of its block, and every
knot lays the cover pattern's other laws on its distinctions' blocks. Births are one-distinction proposals under the
registered gate. Each piece is removed or changed in turn:

| Piece | Used | Changed to | Program |
| --- | --- | --- | --- |
| Cover pattern | P6 (the built tower's) | F5, P6-3 (top free), P6 with a spare law, T7, N7, four laws meeting once each | `selfcover.py base`, `ingredients.py base` |
| Order within a round | Breadth-first | Seeded random, with laws that meet nothing yet waiting | `variants.py order` |
| Synchronous rounds | Rounds | An absolute expansion depth inherited at birth and incremented when the knot expands | `async_cover.py` |
| Block members shared and matched alike | Shared | Each knot's own matching (`match`); swaps in the odd place only (`oddswap`) | `ingredients.py` |
| Group labels | Inherited | Random role order per knot (`roles`); odd place read from the shared pair (`shared`); odd group rotated by round (`rotate`) | `ingredients.py` |
| New members every round | Yes | The same members every round (`nodepth`) | `selfcover.py nodepth` |

## Commands

```sh
cd research/SELF-COVER-20261202-001
../../.venv/bin/python -B selfcover.py base 3 0 1 P6; ../../.venv/bin/python -B selfcover.py base 4 0 50 P6
for r in F5 P6-3 T7 N7; do ../../.venv/bin/python -B selfcover.py base 3 0 1 $r; done
../../.venv/bin/python -B selfcover.py nodepth 3 0 1 P6
for v in order match roles; do ../../.venv/bin/python -B variants.py $v 2 100 30; ../../.venv/bin/python -B variants.py $v 3 20 60; done
../../.venv/bin/python -B async_cover.py 2 1 1; ../../.venv/bin/python -B async_cover.py 3 1 10
../../.venv/bin/python -B ingredients.py match 2 1 100 1 P6     # also: oddswap, roles (r2, r3), shared, rotate, base+skip T7, base P6+, base Q4
```
