# A tower among neighbour knots, and two towers that touch

`TOWER-AMONG-20261203-001`, on the coordinator's go-ahead of 3 December 2026 for direction 2 of the advisor's programme
stock-take (`docs/ADVISOR_HIVEMIND.md`, 3 December 2026). An exploratory study, not frozen. Results in `decision.md`.

## The question

A347 records as untested that a supplied start sits alone: whether it survives when folded into surroundings that can
bind into it. The strict tower (TWO-STACK's six-law stock-take pattern P6 substituted into itself) grows from one knot by
births on one held distinction (ONE-HELD, A342), but always alone.

- **(a) A tower among neighbours.** Put P6^h beside k = 1 to 16 neighbour knots sampled around it under a named
  weighting, each kept only through the gate, and grow one more layer (P6^(h+1), of which P6^h is the copy under one law
  of P6). Does the tower still complete? Do the neighbours bind into it (restrict its states or readings, or take part
  in a strict core) or break it (the gate refuses the grown stage)?
- **(b) Two towers that touch.** Two copies of P6^h sharing all the distinctions of one group. Do both complete? Does
  either restrict the other, and what crosses between their readings? This is the owner's generator picture (B221:
  "underlying rules that can exist that don't destroy each other but can create things"), parked at "a pattern's own
  knots never feel another, one bit crosses".

Both kinds are reported: every knot needed (strict, A339's reading (c)) and binding with spare knots.

## Objects and readings

- **The tower.** P6^h, 6^h laws on 3 * 3^h distinctions, read by block majorities layer by layer. P6^(h+1) is six copies
  of P6^h, one under each law of P6, sharing whole blocks as their laws share slots (`among.py`, `copies`, `embed`).
- **The gate** is the registered one (KNOTS-ALONE's `read_law_sat`), read by TAKE-UP's exact reader; when the final
  stage passes, its prefixes are read by PAIR-TOWER's exact fast form. When the final stage passes and no tower law is
  implied by the rest, every order of the remaining births in which each shares a held distinction passes (ONE-HELD's Lemma 1 with the start fixed), so the
  tower completes under any cadence; when it fails, no order and no cadence completes the tower beside those
  neighbours.
- **Restricts.** A part is restricted by the rest when some state of the part extends to no state of the whole
  (TIED-COPIES' one-way reading, A348, without closure under growth): decided exactly (`among.restricts`, a
  counterexample-guided loop over the shared distinctions).
- **Binds in.** A neighbour binds into the tower when a strict core of the stage uses it: knots not needed at the top
  dropped one at a time, tower laws first, until every knot is needed; the core is then read through the gate and for
  bound crossings.
- **Readings crossing (b).** W_A, W_B: each tower's words on one layer of its own readings; W_AB the joint words; F the
  joint words if only the shared group's own readings at that layer crossed. W_AB = F: the towers meet only through
  the shared group's readings.

## Choices (scaffolds)

| Choice | Used | Tested against | Expected to be replaced by the model? |
| --- | --- | --- | --- |
| The tower | P6^h, built (a sample under A347; it has a legal growth from one knot) | the second six-law class S6 | No: a sample, tested by being possible under the law |
| Neighbours' weighting | W_one(b), b = 0.3, 0.6 (A342's) | W_pair(b), the registered proposal | Yes, by whatever weighting growth itself gives |
| When neighbours come | all before the next layer | at random points of the growth ('during') | Yes: the model has no "before" |
| The gate's cadence | after every birth (registered) | once per copy; once per layer; neighbours in one batch | Open (A342's cadence scaffold) |
| Order of births | breadth-first by shared distinctions | any order (decided by Lemma 1 where it applies) | Yes |
| The binds-in reading | thinning, tower laws dropped first | neighbours dropped first (always returns the tower) | A reading, not a scaffold of the model |
| (b) the identification | the identity on the shared group | a random place-tree automorphism; a random permutation; two groups shared; all nine role pairs | A sample |

## Commands

```sh
cd research/TOWER-AMONG-20261203-001
../../.venv/bin/python -B census.py 1 out/census_h1.jsonl; ../../.venv/bin/python -B census.py 2 out/census_h2.jsonl
../../.venv/bin/python -B census_summary.py out/census_h2.jsonl
../../.venv/bin/python -B batch_a.py 1 50 out/pilot_a_h1.jsonl; ../../.venv/bin/python -B summarize_a.py out/pilot_a_h1.jsonl
../../.venv/bin/python -B batch_a.py 1 50 out/pilot_a_h1_during.jsonl during
../../.venv/bin/python -B batch_a.py 2 10 out/pilot_a_h2.jsonl
../../.venv/bin/python -B batch_b.py out/b_grid.jsonl
```
