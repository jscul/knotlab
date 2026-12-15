# Design

No predictions were frozen; this is a search, and the order of work is recorded.

`code/chain.py`: the three-gadget base of DEEPER-RULES; step 1 pays the gate (7, 13), which reads gadget 1, where legal
and a rival elsewhere. A pair qualifies as the next gate when one of its names was issued by step 1's payment, both
names are unpaid in every history, it is legal somewhere, every history where it is legal had the gate paid and refuses
it when the rival is paid instead (strict enabling), and its legality depends on a contribution of gadget 2. The same
test with gadget 3 was to be applied after step 2. Rivals: first, pairs inside the untouched six (all equivalent by
renaming, as the advisor noted); then every pair legal in every history (1,402).

`code/artifact_check.py` (added after the advisor's answer): for each strictly enabled candidate (x issued by the step, y
old), in each history where it is legal, were the rival's names in y's part just before the payment? Applied to 40
rivals sampled evenly from the 1,402 and to DEEPER-RULES' seed-120 case.

Scaffolds: the gadgets, the paying rule (A603), the rival pools, the strict enabling test, the sample of 40 rivals.
