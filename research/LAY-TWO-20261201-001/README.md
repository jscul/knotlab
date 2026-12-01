# Can births under the meeting rule lay a two-layer stage?

`LAY-TWO-20261201-001`, on the coordinator's go-ahead of 1 December 2026 after the stock-take consultation (the
advisor's direction 1, "what a layer costs in takes", with the backwards route as its third step). **An exploratory
check, not frozen:** the search runs in seconds, and its results were seen while the encoding was tested. Its evidence
is two hand proofs (`proof.md`) and an exhaustive search whose soundness is checked against the engine (below). The
advisor was not consulted again; the referee is the check.

## Background

Under the meeting rule a birth takes at most one distinction already held twice, so the 27- and 36-knot built two-layer
carriers lie in no grown stage (the advisor's take count, checked in `docs/ADVISOR_HIVEMIND.md`, 2026-12-01; Lemma 1 of
`proof.md`). The advisor proposed a smaller two-layer stage of 16 laws: four four-law covers on four crossing triples
that meet pairwise in one block, sharing one member per block. The caller checked that it binds. The advisor predicted
by hand that no growth lays it as a whole stage.

## The question

Does any order of births under the recorded meeting-rule forms lay the 16-law stage, first as the whole stage and then
with outside laws, or the 24-knot carrier? If an order is found, replay it through the engine. If none, state the family.

## What is searched

- **Targets** (`stages.py`). The 16-law stage in all 16 layouts. Each cover keeps either the law on its three shared
  members (the advisor's, `L16-0000`) or the law on its three private members. The layout is a choice made by hand (a
  scaffold), so every layout is searched. Also the 24-knot carrier (`C24`), and the 27- and 36-knot carriers as
  controls the take count already excludes. Every layout binds, with every law needed (`orient16.py`,
  `out/binding16.json`).
- **Law.** Taking rule MET, CANCEL-OFFSHOOT, RELEASE, no fillers, FLOOR0 or FLOOR1, any choice of take, including every
  eligible take as a branch. These are the five forms of `OUTSIDE-TAKE-20261201-001` and the branching of
  `EVERY-TAKE-20261201-001`. The start is any structure whose distinctions have one or two holders: census starts
  (at most five knots) and, separately, starts of any size.
- **Search** (`roles.py`, z3). For each target it asks for an assignment of birth rounds and holder roles (first,
  second, later) meeting the engine facts E1 to E4 of `proof.md`:
  - **out** mode allows any number of outside laws, which may hold a target distinction's first or second holding or
    meet a parent;
  - **whole** mode allows none and adds E5: a take is held by a knot meeting every parent, and a birth with no take had
    no candidate.
  The facts are necessary conditions only, so the search may admit histories the engine cannot make, never the reverse.
  So a "none" from it is exact for the family, and a solution would still need the engine's replay.
- **Soundness controls.** The engine's own roles and rounds must satisfy the model, and grown stages must be found:
  - 80 stages grown under FLOOR0 and FLOOR1 from random census starts (seed 20261201, 3 to 6 rounds, up to 40 laws
    and 36 takes), each fixed to its true roles, in both modes (`ctl_true.py`, `out/controls_true_roles.json`);
  - 129 random sub-collections of grown stages in out mode (`ctl_sub.py`, `out/controls_subsets.json`);
  - ten small grown stages solved freely (`ctl.py`, `out/controls_grown.json`);
  - the paired-birth pattern of the one-block referee to level 12, and the whole newest-choice stages at round 8 on
    census entries 1598, 1565 and 1248, with up to 61 laws and 56 takes (`ctl_pattern.py`,
    `out/controls_pattern.json`).
  One encoding error was found and fixed this way: E2 had been applied to two start knots sharing two distinctions.
- **Which facts carry each none** (`core.py`, `out/cores.json`): a minimal set of fact families with no solution.
- **No round bound.** `run.py`, `probes.py` and `core.py` put no upper bound on the rounds; each z3 check has 300
  seconds and would report `unknown`, never a none, if it ran out. None of the target or probe checks did. `core.py`
  does not log the statuses of its deletion checks, and the referee settled four that timed out by containment.
- **Which settings** (`probes.py`, `out/probes.json`, out mode only). Probes of the necessary conditions with a loose
  distinction dealt in any later round (as under HOLD or CANCEL-WAIT), and with two takes per birth. These are not laws
  run by the engine, and the coordinator asked that two-take laws not be opened yet.

## Scaffolds

- The registered rule's one take per birth and dealing in the next round. The meeting rule's settings are A336; one
  take per birth is entered as A338.
- The targets' layout, tested over all 16 layouts.
- Starts with at most two holders per distinction.
- The crossing reading (A334) that defines the targets.

## Commands

```sh
cd research/LAY-TWO-20261201-001
../../.venv/bin/python -B orient16.py      # every layout binds
../../.venv/bin/python -B run.py           # every target, both modes, both floors, census and any start
../../.venv/bin/python -B core.py          # which facts carry each none
../../.venv/bin/python -B probes.py        # later dealing, two takes
../../.venv/bin/python -B ctl_true.py; ../../.venv/bin/python -B ctl_sub.py; ../../.venv/bin/python -B ctl.py; ../../.venv/bin/python -B ctl_pattern.py
```
