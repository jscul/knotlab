# Independent referee assignments

Scope: THREE-INPUTS-20261214-001, referee R1. Each writer owns files in this directory only.

| Worker | Assignment | Evidence / status |
| --- | --- | --- |
| [Prove the arbitrary-size construction](agent://01a27719-c5d9-7ba2-b731-8efa00a9d2e0) | Derive all common payments and the parity of the probe | Complete. [Proof](parity_proof.md), checked against [whole-history parities and counts](probe_parities_13.json). |
| [Replay the primitive histories](agent://01a27719-dfd3-7691-9be4-7a9075f76d35) | Literal eight-place replay and four-seed-payment counterexample | Complete. Sizes three through six for [A/B](literal_B.json) and [A/C](literal_C.json), plus the [later first refusal](literal_mixed_joins.json). |
| [Replay the exact tapes](agent://01a27719-f962-7de3-a495-1a3d2f23ea69) | Exhaustive A/B and A/C replays using independent incidences | Complete. [8,304 histories and 445,376 common payments](exact_replay.json). |

The lead checks the matched physical histories, competing payments, scaffold changes, search evidence and report.
