# Results

Engine: the referee's KEPT-CHANGES engine (`code/ref_engine.py`). Outputs in [results/](results/).

## The search

| Rivals for step 1 | Rivals | With a strictly enabled step-two candidate reading gadget 2 | Candidates each |
| --- | --- | --- | --- |
| Pairs inside the untouched six 33–38 ([file](results/chain_ref_step1_all.json)) | 15 (one rival, renamed) | 0 | 0 |
| Every pair legal in every history ([file](results/chain_ref_any_step1_any.json)) | 1,402 | 1,386 | 72 |

## The artifact check

[artifact_check.json](results/artifact_check.json).

* **This study's step-two candidates.** For 40 rivals sampled evenly from the 1,402, 39 gave candidates; in none, for
  any candidate, was the rival in the old name's part in a history where the candidate is legal. Every candidate is
  enabled only because the step's six joined the gate's part instead of the rival's.
* **DEEPER-RULES seed 120.** H = (34, 335) is legal in 27 histories; its rival (339, 342) lay outside 334's part before
  the payment in all 27. The published "enabling product" is the same effect (corrected in that study's record).

The advisor's reading (by hand): a payment never adds a meeting between two names unpaid in both arms except through the
part into which the new six is issued. **The referee refuted it** ([report](referee-R1/report.md)). Its exact criterion:
after a payment of (a, b) issuing U, a fresh u meets an old z exactly when, with the other old letters fixed, all four
assignments of one parity on a, b, z are missing; so z must have met both payers before (a rival in another part always
refuses), but a same-part rival need not allow it. Over all 1,402 rivals of this study's gate, no candidate passes with a
same-part rival (exhaustive). In a separate preparation (eleven common payments, then three binary choices of legal
payment) the referee built gates (8, 10), (93, 20), (99, 26), each using a name issued by the one before, reading b1,
b1 and b2, b1 and b2 and b3, each refused when the preceding payment is forced to its rival, with same-part rivals
([construction](referee-R1/choice_chain.py), [eight histories](referee-R1/choice_chain.json)).

## What was not run

Step 3 for this gate (no same-part step 2); other first gates; a fourth input on the referee's preparation.
