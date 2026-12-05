# How to replay the prospective search

The design was sealed at `8890b45a7b4c9aea64d1dab45e7ebb22b2a29bdb`. The registered lower and upper generators, accepted and refused offers, original-input reading, and the matched private histories are implemented in the experiment family. The producer checks the design and executable against separate Git revisions. All eight donor dispositions must be sealed before starting the formation phase. All eight formation dispositions and their chosen controls must be sealed before starting the first continuation.

The shared runner calls `job.py` with `phase=donors`, `phase=enroll` and, in order, `phase=later` for each enrolled group. All phases take `code` as the full implementation revision. Enrollment also takes `donor_seal`. Continuation takes `donor_seal`, `enrollment_release` and the zero-based `group`. Each phase writes the actual chronology once. Gzip files hold the larger signed reading and control receipts. The run directory with system telemetry belongs to the local runner.

The archived donor and upper generator took about half a second for one donor and under a second for 160 accepted births. Checking all possible original four-name readings over 27 archived births took about three seconds. The known source comparison took 0.12 seconds, and checking its known later use took 0.02 seconds. Allow for different donors and numbers of word losses. The eight eligible-group runs are independent at enrollment. The later runs are issued one at a time under the scientific stop. Per-case memory is capped at 2 GiB.


## Execution note before the first upper draw

The first enrollment invocation stopped while importing the historical generator in all eight groups. The runner had loaded this study’s adapter under the name `growth`, which is also the name used by the archived generator. No upper proposal or scientific reading had been made. The runner now loads its study modules under distinct names and checks its own revision through `driver_seal`. The scientific-module revision remains the one bound to the sealed donors. The eight original donors and their upper seeds are retained.
