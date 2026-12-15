# R2 referee assignments

| Worker | Assignment | Evidence and status |
| --- | --- | --- |
| [Replay both tapes from the primitive](agent://01a2772d-f654-7ca0-bb36-67f8723710bd) | Check all physical payments and probes | Complete. [628 legal payments and 20 final probes](literal_replay.json) |
| [Derive the probe parities](agent://01a2772d-d58e-7890-86d2-1b22813c902c) | Derive the missing-word and flip conditions | Complete. [Proof](parity.md) and [all 20 parity checks](incidence_check.json) |
| [Test higher conjunctions](agent://01a2772e-1503-7191-a377-9fa5c45a0b06) | Assess a third requirement and majority on a common tape | Complete. The worker found a three-fold AND. The lead [replayed all eight histories](three_and.json) and checked majority on the same continuation. |

The lead owns the [incidence replay](incidence_check.py), the check on the untouched six and the final report. All work belongs to this referee directory.
