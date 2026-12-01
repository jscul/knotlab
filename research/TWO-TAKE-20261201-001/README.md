# Does SHORT-TAKES with the meeting-rule take lay a two-layer stage?

`TWO-TAKE-20261201-001`, on the coordinator's go-ahead of 1 December 2026 after `LAY-TWO-20261201-001` (its direction
1). An exploratory check, not frozen: the searches run in seconds and the replay is a single deterministic run per plan.

## The law, and how far it is tuned

`pm.Law(ration, treatment='SHORT-TAKES', take='MET')`, the engine unchanged, FLOOR0 or FLOOR1, any choice:
- SHORT-TAKES is the record's treatment of a short member (definitions of `PARTS-MEET-AGAIN-20261124-001`, section 2
  item 3; A230, rule R), frozen on 24 November 2026 for another question. No group is cancelled. A short member gives
  its usable loose distinctions to its first births and, to each further birth, an eligible shared distinction it holds,
  held by no other parent of that birth.
- MET is the meeting rule's take (A336). Nothing in either was changed.
- What was chosen after seeing the target: the decision to test this combination. The LAY-TWO probes had shown that
  two takes per birth admit every layout in the FLOOR0 conditions, and the coordinator then picked the recorded setting
  that lets a birth hold two old shared distinctions. The combination's parts are recorded; the pairing is the study's.

## What is done

- **Conditions** (`roles2.py`). LAY-TWO's necessary conditions with given distinctions added. A birth gets one
  distinction from each parent: loose, or (from a short parent, in a join) a shared one that parent holds and no other
  parent holds. The giver was made in the round before and deals a loose distinction in that round. Each giver gives
  each distinction at most once in the round.
  A birth makes at most one rule take, and its fresh count is read from all inputs. `law='one'` gives LAY-TWO's model.
- **Soundness** (`ctl_true2.py`). 119 stages grown by the engine under SHORT-TAKES with the meeting rule's take (both
  fresh counts, census starts, seed 20261202; 5 to 20 knots; 48 histories made a gift, 257 gifts in all). Each is fixed to its own
  roles, rounds and givers, and must satisfy the conditions in both modes: 238 of 238 do
  (`out/controls_true_roles_short.json`).
- **Targets** (`run2.py`, `out/targets2.json`). The 16 layouts and the 24-, 27- and 36-knot carriers, both modes, both
  fresh counts, census and any start. `law='one'` reproduces LAY-TWO's 152 nones.
- **Replay** (`replay.py`, `out/replay_whole_*.json`). The four saved whole-stage witnesses are replayed in the engine. The start is
  the plan's round-0 laws. The engine forms the groups, joins, offshoots and dealing itself. The replay only answers
  the choosers (which shared distinction a short member gives, which distinction a birth takes) with the plan's choice.
  It stops at the first departure, and compares only the saved first rounds (see the referee on rounds past the first).

## Commands

```sh
cd research/TWO-TAKE-20261201-001
../../.venv/bin/python -B ctl_true2.py
../../.venv/bin/python -B run2.py
for i in 0 1 2 3; do ../../.venv/bin/python -B replay.py out/targets2.json --index $i --out out/replay_whole_$i.json; done
```
