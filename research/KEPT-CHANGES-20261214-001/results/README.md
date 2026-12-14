Raw outputs of KEPT-CHANGES-20261214-001.

* `task1.json`, `task1.out`: the 83-birth tape. `valrep_task1.out`, `../code/valrep.py` output in `results.md`: replay checks.
* `task3_<weighting>_<seed>_1500.json`: every loss of each random history, with the kept sets at 60, 120 and 240 family
  births, the transfers, the literal and switched-pair links. These are the final runs.
* `control_<seed>_1500.json`: every fourth birth that divides nothing, on the same histories.
* `first_pass/`, `second_pass/`: the same histories run before two additions, kept as run. The first pass lacks the
  record of when each side first acts. The second pass classified an emptying as healed when two labels still had
  common names anywhere; the final runs classify it by the emptying birth (kept or withheld). The counts that both
  passes share are identical.
