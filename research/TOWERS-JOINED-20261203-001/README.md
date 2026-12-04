# Towers joined by knots on their held tops

`TOWERS-JOINED-20261203-001`, on the coordinator's go-ahead of 3 December 2026 for the advisor's direction 1 after
`HOLD-STRICT-20261203-001`. An exploratory study, not frozen. Results in `decision.md`.

Three P6^2 with their C tops held through their own pairs, joined by one knot on the held readings, need all 108 tower
laws. Here: nine and 27 towers joined by a P6 or P6^2 pattern of knots on the held tops, the upper C top held the same
way; another tower pattern (S6) and another upper pattern (S6); the chance of the 19 holding births under W_one(b) and
W_pair(b), and a sampled run with 40 outside births (a budget that can contain them).

## Commands

```sh
cd research/TOWERS-JOINED-20261203-001
../../.venv/bin/python -B joined.py 9 P6 P6 out/nine_P6_P6.json     # also 9 S6 P6, 9 P6 S6, 27 P6 P6
../../.venv/bin/python -B spare27.py out/spare27.json                # which tower laws the upper holding makes spare; the S6 tie
../../.venv/bin/python -B prefix27.py out/prefix27.json              # the 27-tower upper prefixes (about 30 minutes)
../../.venv/bin/python -B chance.py out/chance.json                  # the 19 births' chance
../../.venv/bin/python -B budget.py 1000 out/budget_one_0.3.jsonl one:0.3   # and the other three weightings
```
