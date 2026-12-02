# A growth law that lays implied knots, against the law that refuses them

`TAKE-UP-20261202-001`, on the coordinator's pick of 2 December 2026 (the advisor's direction 2 after PAIR-TOWER;
G18). An exploratory study, not frozen. Results are in `decision.md`, proofs in `proof.md`.

## The question

Under the co-knotted-pair rule (GROW-COUNT-20261111-001, rule "free"), a birth is refused once the stage implies a
relation that no knot holds. The 343-law three-layer stage of the substitution tower cannot be grown that way
(PAIR-TOWER: 48 sets of eight laws in which any seven imply the eighth). The rival law: when the laws present imply a
relation no knot holds, a knot is laid on it. Does it reach the three-layer stage, and every height? Is the result
empty, trivial, or about a scaffold? How often does it grow layers from one knot?

## The law, and every choice in it

**The laying rule** (`takeup.py`, `gate`; rule id `take`). Births are the pair rule's: a knot on a pair of distinctions
that an existing knot holds, its third distinction old or the next new one. After a birth the new stage is read exactly
(`Reader`: words seen on sampled states, every unseen word decided by SAT; it agrees with the registered gate on 982
stages and with brute force on 500, `check_reader.py`). The birth is kept if some state is allowed, no pair is tied,
and every triple of free pairs that misses a word without being a knot misses exactly 000 and 111. A knot is laid on
each such triple, an **implied knot**. Otherwise the birth is refused.

The study ID keeps the first name ("take up"); the words were changed on the advisor's advice, because "take" already
names a birth that holds a distinction with two holders (A338).

| Choice (scaffold) | Simplest form (used) | Other form tested | Result about |
| --- | --- | --- | --- |
| Which implied relations count | Three-place relations of the knot's own shape (missing 000 and 111) | Not run: laying knots on bonds of another shape would need signed knots, a different law | Not tested |
| In what order implied knots are laid | Immaterial | Proved: the implied relations depend only on the allowed states, which laying does not change (proof.md, Lemma 2) | The model |
| All at once | Every implied knot of a birth is laid at once | **Bounded forms**: at most k per birth (`take1`, k = 1, the second form) | The scaffold at height 4 and up (proof.md, section 6) |
| Which knots offer pairs to later births | Every knot, born or implied | Born knots only (`born`; the "tolerating" arm: the same states, implied relations left unheld) | Rates only |
| The tower tested | T7 substituted into itself, along supplied orders | T7 without one law (no top binding); K27, all 27 laws across the groups (a trivial tower) | Faithfulness, not towers |

## What is run

- **Reach** (`reach.py`, `peel1.py`). The tower S_h from one knot and from S_(h−1)'s copy, under the rules: the
  breadth-first pair order; a seeded forward greedy order; and for the second form a backward search for an order
  (`peel1.py`), replayed forwards with the fast gate. Checks on the way: the exact reader against the fast gate, the
  registered gate after each birth's implied knots, each implied knot implied by the born laws alone (an independent
  solver), and the allowed states before and after by brute force on stages of at most 22 distinctions.
- **Every height** (`proof.md`, `faith.py`). Hand proofs that the laying rule grows S_h for every h, given T7 faithful;
  S_2 to S_4 checked directly (S_4: 2,401 laws, 243 distinctions, every triple read).
- **The budget a birth needs** (`robust.py`, proof.md section 6). The largest sets of laws that imply themselves with
  k + 1 of them missing, at heights 2 to 5 and on the controls.
- **Controls** (`controls.py`, `controls_exact` in `out/`). T7 without one law (laws 0, 3 and 6 leave it connected by
  shared pairs; 1, 2, 4 and 5 do not), and K27, each substituted to heights 1 to 3 (K27 to 2): readings, laws implied by
  the others, laws needed at the top, growth under both rules with the fast gate and, on four cases, with the exact gate.
- **Advisor's checks** (`checks.py`, `born_strict.py`). Theorem 5's extension at height 2; the born-law reading of
  "needed"; whether eight-law sets explain every implied knot; the PAIR-TOWER referee's strict-subset search rerun
  without its connectivity cuts.
- **Rates** (`rates.py`, `rates_job.py` under the shared runner, `summarize.py`). PAIR-TOWER's weighting W_pair(b) from
  one knot, b in {0.3, 0.6, 0.9}, 300 runs each, to 49 births, with PAIR-TOWER's seeds. A history that lays no implied
  knot is the refusing rule's history with the same seed: it is checked against PAIR-TOWER's stored final stage and
  takes PAIR-TOWER's readings. A history that lays one is read here with all its knots and with its born knots only.
  The first full-reading job (`out/run_rates_take_v1`, 65 cases) checks that shortcut: its 64 histories without an
  implied knot gave PAIR-TOWER's stages and readings exactly. Every seed's history under the four rules (refusing,
  laying, laying with born knots alone offering pairs, the second form) is computed without readings by
  `growth_all.py`. **Cut, recorded before the fold-in:** the reading jobs were stopped at about two hours
  (`out/run_rates_take`: 212 cases read, 5 timed out at an hour each; `out/run_rates_take_born`: 70 read, 1 timed out;
  the second form's reading job `out/run_rates_take1_all` was stopped after 59 cases, its histories compared by
  `growth_all.py` instead). What was not read is reported as not run.

## Commands

```sh
cd research/TAKE-UP-20261202-001
../../.venv/bin/python -B check_reader.py
for h in 1 2 3 4; do ../../.venv/bin/python -B faith.py $h 1024; done
../../.venv/bin/python -B reach.py 3 take knot bfs 0 10    # also: take below; refuse knot/below; take1 knot/below bfs and greedy
../../.venv/bin/python -B reach.py 4 take knot bfs 0 300
../../.venv/bin/python -B peel1.py 3 knot 0 3; ../../.venv/bin/python -B peel1.py 3 below 0 3; ../../.venv/bin/python -B peel1.py 4 knot 0 3
for a in "2 0" "3 0" "3 1" "4 0" "4 1" "4 2" "5 2" "5 3"; do ../../.venv/bin/python -B robust.py $a; done
for a in "1 0 K27" "1 1 K27" "1 2 K27" "2 2 K27" "2 1 T7-0" "3 0 T7-0" "3 1 T7-0" "3 0 T7-3" "3 0 T7-6" "3 0 N7"; do
  ../../.venv/bin/python -B robust.py $a; done
for p in T7 T7-0 T7-1 T7-2 T7-3 T7-4 T7-5 T7-6 N7; do for h in 1 2 3; do ../../.venv/bin/python -B controls.py $p $h; done; done
for h in 1 2; do ../../.venv/bin/python -B controls.py K27 $h; done
../../.venv/bin/python -B controls_exact.py
for c in t5 born eight starts; do ../../.venv/bin/python -B checks.py $c; done
../../.venv/bin/python -B growth_all.py
../../.venv/bin/python -B born_strict.py 5000
cd ../..; for a in "take all" "take1 all" "take born"; do set -- $a; .venv/bin/python -B scripts/longrun.py launch \
  research/TAKE-UP-20261202-001/rates_job.py --out research/TAKE-UP-20261202-001/out/run_rates_$1_$2 ...; done
```
