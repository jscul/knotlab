# Fixed alternating transfers from birth 66

All nine fixed choices of odd and even partners completed four transfers and established their matched comparisons through birth 74. The first choice, odd partner 4 and even partner 44, completed twenty transfers through birth 106. Every chronological check retained the specified held pair. The longer run checked 2,060 writes across the funded histories, before the additional writes used to establish each new private comparison. It ended with 83 funded histories. Both runs specified every write and made zero random offers. [Plan](../../../proofs/GROWN-RECURSION-20261205-001O/GROWN-RECURSION-20261205-001O-P001_alternating/plan.md) · [Four-transfer evidence](result.json.gz) · [Twenty-transfer evidence](twenty.json.gz)

Let `v` be the new distinction. The reading `(45,v,44,46)` went from all sixteen words to fourteen at each close, excluding `0100` and `1011` on odd transfers and `0000` and `1111` on even transfers. The last reading was `(45,68,44,46)`. Each lost word had six supporting complete original assignments before an odd close and thirty-seven before an even close. Every such assignment survived that close with `v` reversed and the retained reading values held fixed. The exact sets of complete original assignments recurred by parity on the twenty-transfer run. [Signed results and complete-state examples](twenty.json.gz)

Omitting each designated earlier close separately, or the designated lower knot or introducing birth, recovered the signed losses. Reimposing the appropriate earlier reading ruled out every return in that omission. The required fixed-original reversals passed independently for each sign and each applicable omission. The extra fixed-original reversal for birth 58 passed at every step as well. On the twenty-transfer rule, per sign, the seven omissions already present at birth 66 kept their exact sets of original assignments throughout. For a later close, its exact set of returning originals at every subsequent transfer was the same as its own supporting set before it closed. [Omission set digests and matched witnesses](twenty.json.gz)

The deterministic private comparison chose original pair `(0,10)` on all twenty transfers. Its first trial `(0,2)` already held, but the private introduction failed the whole-stage check for word `001` on `(11,20,p)` with `p` the first private distinction. The old knots `(0,11,20)` and `(2,11,20)` force `0=2=1` when `11=20=0`. The trial knot `(0,2,p)` then forces `p=0`. The distinct four-transfer rule `(20,44)` needed original pair `(1,9)` at its odd closes. Its `(0,10)` trial passed the two private introductions and the true close, then the private neutral close with third distinction 20 made `011` on `(2,p,q)` unavailable. These are refusals of specific private comparisons within otherwise successful rules. [Ordered private trials](result.json.gz) · [Twenty-transfer trial receipts](twenty.json.gz)

The repeated sets give a finite test of periodic Boolean relation composition. A uniform proof still needs to carry every required three-distinction check, each ordered payer and each previously introduced private comparison through arbitrary finite depth. The twenty-transfer check covered only `(4,44)`. [Proof obligations](../../../proofs/GROWN-RECURSION-20261205-001O/GROWN-RECURSION-20261205-001O-P001_alternating/plan.md)

## Replay record

On one CPU with a 3 GiB address-space limit, the nine-rule run took 4.64 seconds to reconstruct birth 66 and 15.94 seconds to check the continuations. The compact runner took 2.28 seconds on the four-transfer calibration. Its conservative estimate for twenty transfers was 125 seconds and the measured full run took 27.31 seconds. The calibration reproduced the sealed signed evidence and the entire 35-history endpoint at birth 74. [Nine-rule calibration](pilot.json) · [Compact calibration](twenty_pilot.json) · [Twenty-transfer summary](twenty_summary.json)

These were the run commands, with `mode=pilot` for calibration and `mode=finite` for the authorized run. The finite entry points reserve their output path exclusively. Use the sealed archives to inspect the finished runs.

```bash
base=research/GROWN-RECURSION-20261205-001O/finite
for entry in replay.py through_twenty.py; do
  for mode in pilot finite; do
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
      .venv/bin/python -B -c 'import os, sys
os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
os.execv(sys.executable, [sys.executable, "-B", *sys.argv[1:]])' \
      "$base/$entry" "$mode"
  done
done
```

The four-transfer inventory was sealed at `ff266428346e0ea60695aa052bc02deb2f7c0e46` and the twenty-transfer inventory at `2866783e754a9d3479d8fdef21d1304b3ed261f1`. [Nine-rule entry point](replay.py) · [Twenty-transfer entry point](through_twenty.py)
