# Hold a whole crossing with every tower law still needed

`HOLD-STRICT-20261203-001`, on the coordinator's go-ahead of 3 December 2026 for the question HELD-READING's referee left.
An exploratory study, not frozen. Results in `decision.md`.

## The question

The surroundings can hold a whole crossing of the strict tower P6^h under the registered gate (the referee's 184 births
at P6^3) but the tower then needs only 144 of its 216 laws. Can every law stay needed, and how few must be lost? Does the
knot laid on the held crossing need the tower's laws? Does any of it arise under sampling?

## Choices (scaffolds; A358)

| Choice | Used | Tested against |
| --- | --- | --- |
| The crossing | layer 2 of P6^3, (0, 3, 6) | the proof covers any layer-2 C block |
| The holding | the referee's parts; chains through the tower's own pairs | fresh pairs (control) |
| Lists of the chains | the referee's two lists; two lists over 18 pairs | — |
| Towers for the knot one layer up | three separate P6^2 | holdings with fresh pairs |

## Commands

```sh
cd research/HOLD-STRICT-20261203-001
../../.venv/bin/python -B lost.py out/lost.json        # the referee's stage: which laws are spare
../../.venv/bin/python -B parts.py out/parts.json      # its pieces and what each costs
../../.venv/bin/python -B through.py out/through.json  # holding C through the tower's own pairs
../../.venv/bin/python -B upper.py out/upper.json      # a knot on the held C tops of three towers
```
