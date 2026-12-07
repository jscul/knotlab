# Execution of the matched dockets

Before any enrolled outcome was read, the shared runner rejected a single source service with an aggregate cap of 20 GiB. Its enforced limit is 16 GiB per service including at least 1 GiB reserved for its parent. Register one service per preassigned tape, both using the identical frozen job, three workers and a 10 GiB aggregate cap apiece. For paid trials use three workers and 13 GiB per tape service. The combined resources, six workers, per-case limits, algorithm, complete dockets and wall ceilings retain their registered values. Outcomes and ordered rows remain identifiable by physical tape and cell.

## Reproduction

The four saved job specifications record the executable and parameters. The two source jobs run independently. On each tape the paid docket opens after its nine source cells close. The job reads already-sealed source and paid receipts when available. A recomputation from the input growth archive uses an empty derived artifact directory in a separate copy. [Tape 00 source](../../artifacts/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001C/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001C-E001_matched_lower_supply/source_run_s00/job.json) · [Tape 01 source](../../artifacts/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001C/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001C-E001_matched_lower_supply/source_run_s01/job.json) · [Tape 00 payment](../../artifacts/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001C/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001C-E001_matched_lower_supply/paid_run_s00/job.json) · [Tape 01 payment](../../artifacts/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001C/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001C-E001_matched_lower_supply/paid_run_s01/job.json)

From the repository root, the last command reconciles completed ledgers, verifies the contracted hashes, reconstructs every ordinary step distance and checks the specific signed receipts.

```sh
ticket=FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001C
family=experiments/$ticket/${ticket}-E001_matched_lower_supply
.venv/bin/python -B "$family/reconcile.py"
```
