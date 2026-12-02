# Copying with repair

`COPY-REPAIR-20261202-001`, on the coordinator's go-ahead of 2 December 2026 (the advisor's direction 1 after
COPY-COVER). An exploratory study, not frozen, kept to one bounded question. Results in `decision.md`.

## The question

COPY-COVER showed that a rule in which each knot copies the cover it lies in never lays a law the first cover lacks
(its Proposition 2): deletion by the gate is the only change between rounds. Here a knot that lost part of its copy, or
whose crossing is left unbound, offers further laws on its own three new blocks, and its children copy the result. Does
a repaired cover appear that the first cover lacked and that binds with every law needed? If so, does it then keep
changing or settle? Or does repair only return parts of the first cover, or unbound covers?

## The rule and its pieces (scaffolds)

The **repair rule** (`repair.py`) is COPY-COVER's copying rule with refused births left out, plus a repair after each
round's copies, parent by parent in the order the round read them. The repairing knot offers the slot triples on its
own three new blocks that its cover did not hold, in a uniformly random order (seed); each is kept if it meets a held
distinction and the registered gate admits it.

| Piece | Arm A | Arm B |
| --- | --- | --- |
| Trigger | One of the knot's copied laws was refused | The knot's crossing (the majorities of its three new blocks) is not bound by the stage after its copy |
| Stop | The first law kept | The crossing bound, or every triple offered |

Other choices, each a scaffold: the order of offers (uniform, seeded, one pass: a triple that meets nothing held at its
turn is dropped, so round-1 repair under arm B is not COPY-COVER's W_offer, which rescans; the founder's first covers
differ on seeds 4, 7, 9 and 10, and W_offer's are least on seeds 4 and 7, the one-pass ones on none; the referee's
check); repairs done after all the round's copies, parent by parent in
birth order on one random stream; round 1 repaired like any later round; the triples offered are those the read cover
lacked (refused copies are not offered again); the block record (made from whom, slot), as in COPY-COVER. Arm A's
trigger is any proposed law absent after the copy (a birth never legal included). Arm B reads the block majorities
inside the rule, in the whole stage, which the readings also use; the census reads each cover alone. The counters
`births`, `refused and skipped` and `first refusal` mix copy and repair trials. "New" is by name against the told
start: a cover counts as new while it still holds a law absent from the told start.

## Starts

| Group | Starts | Why |
| --- | --- | --- |
| `least8` | The eight gate-picked first covers with every law needed that COPY-COVER found refused at round 2 | Where the copy loses laws |
| `spare30` | The 30 bound spare-law classes refused at round 2 | Controls with spare laws |
| `notower` | T7, N7, P6-3 (top free), K27, Q4 | Starts where no tower should arise |
| `strict` | P6, F5 | Repair should never fire |
| `founder` | The founder alone | No first cover told; arm A cannot fire |

## Commands

```sh
cd research/COPY-REPAIR-20261202-001
for g in strict notower least8 founder spare30; do for a in A B; do ../../.venv/bin/python -B batch.py $g $a 2 10 8; done; done
bash out/run_r3.sh      # the round-2 runs that laid a new least binding cover, to round 3
../../.venv/bin/python -B out/u6.py      # the unheld-slot class repair laid once at round 3, told to the copying rule
```

The batch files were written before `repair.py`'s census gained the key "new least binding classes" (the round-3 logs
have it); the other keys agree (one run compared by the advisor). In the batch JSON the key `runs` holds the list of
runs (the count is its length).
