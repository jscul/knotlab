# The pair rule's grown two layers: which laws, how often, and a third layer

`PAIR-TOWER-20261202-001`, on the coordinator's pick of 2 December 2026 (the advisor's direction 1 with its direction 4).
An exploratory check, not frozen.

## The rule and the tower

- **The rule** (GROW-COUNT-20261111-001, rule "free"; a scaffold choice of law). From the founder knot (0,1,2), each
  birth is a knot on a pair of distinctions an existing knot holds, its third distinction old or the next new one. It
  is kept only while the not-all-equal law reads the stage faithfully: no frozen distinction, no tie, and three-place
  bonds exactly the knots. The test is KNOTS-ALONE's `read_law_sat`, hash-checked (`tower.py`).
- **The tower** (`tower.py`). T7 is the seven-law first layer the rule grows from its founder, recorded by the TWO-STACK
  referee (`referee-R1/growth_notes.md`, "Single-founder controls"). At height h the stage is T7 substituted into
  itself h − 1 times: 7^h laws on 3^(h+1) distinctions. A law is a word of T7 laws, and in each group its distinction's
  base-3 digits are the word's slots. Blocks are triples of distinctions agreeing in all but the last digit, read layer
  by layer by majority.

## What is done

- **Height 2 rerun** under the registered gate: a pair order from the founder, every prefix tested
  (`out/tower_h2.json`). The advisor's renaming of the grown first layer onto T7 is checked.
- **The readings** at heights 1 to 3: the top's words, the crossing triples at each layer (with the within-block triples
  as a control), and which laws are needed at the top (`readings` in `tower.py`).
- **What the 49 laws do** (`spare.py`, part A). For each law: is it needed at the top, needed for its own crossing
  triple, and does the stage stay faithful without it?
- **A smaller stage with every law needed?** (`spare.py`, part B). Randomised greedy deletion from the 49, keeping every
  read distinction held and the top bound (not the middle layer), down to least sets: 3,000 seed outcomes, 2,498
  distinct subsets. Each is tested for every block in a bound crossing
  triple, a pair order, and the gate on every prefix. Seeds 0 to 2,999.
- **How often** (`rates.py`). The weighting is the written free rule as implemented here: a held pair uniformly, the
  third distinction old with probability b (uniform over held distinctions) or new; retried until kept; a stall after
  400 refusals. It is not GROW-COUNT's `census.py`, which keeps a refused fresh name (the referee). The stored field
  `two layers` means "a crossing binding on free readings was found", whatever the number of distinctions.
  300 runs from the founder at each b in {0.3, 0.6, 0.9} (GROW-COUNT's biases), to 49 knots, read every seventh knot:
  - one layer, with the exact strict reader of ONE-BLOCK/EVERY-TAKE (`wide_reader.read_stage`);
  - two layers, with the seeded binding search (`screen_seeded.seeded`) when a sign pair exists.
  The seeded search reads crossing triples on free readings. It needs 27 distinctions for a full reading, so a binding
  on a stage with fewer is not a two-layer reading of that stage.
- **The weight of the one known order** (`order_weight.py`): a lower bound under W_pair(b), the product of each birth's
  proposal chance.
- **Height 3** (`order2.py`, `peelorder.py`). The registered gate on 343 laws is slow, so an exact fast form is used.
  The whole stage passes the registered gate. A part of a faithful stage fails it exactly when it forces one of the
  stage's laws it lacks, on distinctions it holds (proof in `order2.py`). The fast gate agrees with the registered one on
  the first 79 prefixes of the breadth-first height-3 order; the referee adds 21 comparisons. The order search runs backwards from the whole stage. Implication only weakens as laws are
  removed, so a backward removal order exists exactly when a forward birth order does.
- **The variant** (scaffold test). Under GROW-COUNT's rule "open", a pair may sit in at most two knots. The height-2
  stage has pairs in four knots (`tower.py` counts). Under the meeting rule (one take per birth), T7 already exceeds the
  take count (LAY-TWO's Lemma 1).

## Commands

```sh
cd research/PAIR-TOWER-20261202-001
../../.venv/bin/python -B tower.py check 2; ../../.venv/bin/python -B tower.py check 3
../../.venv/bin/python -B spare.py 3000
for b in 0.3 0.6 0.9; do for f in 0 100 200; do ../../.venv/bin/python -B rates.py $b 100 49 $f; done; done
../../.venv/bin/python -B order_weight.py 2
../../.venv/bin/python -B peelorder.py 3 0
```
