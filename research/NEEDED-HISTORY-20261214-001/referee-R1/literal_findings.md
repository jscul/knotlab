# Literal replay of the three largest recorded needed histories

The three reported minima are confirmed for the first narrowings on these draws. Each equals the full inside ancestry of its final birth. All three ancestries branch. Their sizes are 11, 10 and 9 births, and their longest chains have 7, 8 and 8 births, respectively. Both counts include the final birth and exclude the birth that starts the closure.

| Draw seed | First narrowing birth | Closure started at birth | Inside births | Minimum kept | Longest issuer chain | Smaller legal replays without final birth | Still narrow |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 40 | 216 | 60 | 12 | 11 | 7 | 39 | 0 |
| 125 | 1,013 | 158 | 14 | 10 | 8 | 36 | 0 |
| 197 | 747 | 107 | 13 | 9 | 8 | 27 | 0 |

The forced ancestry includes births 88 and 90 for seed 40, births 267 and 275 for seed 125, and births 358 and 383 for seed 197. Within each pair, neither birth descends from the other by issuance.

Each reported kept set was regenerated from the issuer of each input name. Keeping the final birth and requiring every kept birth's inside issuers forces the full inside ancestry by iterating the rule. Since the forced set itself narrows the closure on replay, it is the unique least set under the study's requirements in each case. There are zero strictly smaller sets eligible under those requirements. The study's original second-engine check also records zero tested sets of size one less in all three cases. Its positive replay checks the output. The lower bound follows by issuing the inputs needed for the specified final birth.

The additional test relaxed the requirement to keep the final birth. Every smaller issuer-closed set was replayed, withholding the omitted births together with all their later users, with the read at the original stopping birth number. All 102 smaller replays were legal, and none narrowed the closure, even earlier in the replay. An independent reverse calculation from the literal allowed predicates verified a meeting between one unpaid member and one outside name at the stopping birth number for each smaller replay. Each resulting pair of words was checked against the reverse constraints. For every draw, the reverse formula also agreed with literal conjoin-and-forget on the seed plus the first ten births.

For both the full and minimum-kept replay of each draw, the reverse calculation independently found a pair meeting across the closure just before the final birth. At the final birth it verified that each of the parts proposed to cover the unpaid closure members has exactly one parity on the missing words. The whole unpaid closure therefore also has exactly one parity, excluding a two-name flip across its membership. This verifies narrowing directly through the allowed predicates. Every earlier stage was checked by the exact part law. Each literal endpoint check took under three seconds under the one-core and 8 GiB caps.

The costlier chronological conjoin-and-forget replay also certified all earlier mixed stages and the final narrowing for the full tapes of all three seeds and the minimum-kept tapes of seeds 40 and 197. It certified the mixed endpoint when seed 40's final birth was omitted. The reverse calculation completed the required endpoint checks for all three draws, so the redundant chronological checks ended after the full tape for seed 125.

The draw uses the exact order of parts in the previous referee's state, sorts the names within them, chooses one eligible name uniformly, and repeatedly draws from its part until the partner differs. No sampled-loss draws are interleaved. The full tapes were scanned for the first narrowing from the birth of the named closure. The replay retained recorded surviving payments, so the minima describe these particular histories under the specified withdrawal rule. They leave open cheaper histories obtained by changing the surviving payments or redrawing after each omission.

[Replay program](literal_replay.py) · [Exact draw 40](literal_exact_40.json) · [Exact draw 125](literal_exact_125.json) · [Exact draw 197](literal_exact_197.json) · [Alternative witness program](literal_alternatives.py) · [Draw 40 witnesses](literal_alternatives_40.json) · [Draw 125 witnesses](literal_alternatives_125.json) · [Draw 197 witnesses](literal_alternatives_197.json)

[Literal narrowing program](literal_successes.py) · [Draw 40 narrowing](literal_successes_40.json) · [Draw 125 narrowing](literal_successes_125.json) · [Draw 197 narrowing](literal_successes_197.json)
