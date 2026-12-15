# Two successive uses from the seed

[Registered comparison](../plan/age.md) · [Physical replay](compose.py) · [Exact results](results.json)

The fourth single on the first chosen group separates its last two distinctions and recruits the second group. The second group then produces its own loss. Legal changes at the shared payment can preserve either loss or both. Both causal links survive complete spending of the six issued by their respective sources.

## Literal comparisons

The seed tape reaches the two prepared blocks after 56 births. One example chooses the earlier candidate in each block and uses the unused candidate for the first intervening draw and the other old four for the second. The watched outsider is `176`. All three watched meetings are offered beforehand. The six issued at rank 57 is entirely spent by rank 63. The six issued at rank 64 is entirely spent by rank 70. All four original primary issues have paid before rank 57.

| Rank | Paid pair | Watch | Actual price |
| --- | --- | --- | --- |
| 57 | `132,83` | `133,176` | `1/18444` |
| 64 | `84,89` | `85,176` | `1/23270` |
| 71 | `90,172` | `91,176` | `1/28656` |

Keeping every other payer, rank and issued slot fixed, the legal alternatives give the following restored watches. Each comparison begins with its meeting permitted and keeps both watched distinctions. The same pattern holds with both later candidates chosen, using their own matched watches.

| Change | Restored rank or ranks |
| --- | --- |
| Rank 57 pays `132,200` | 64 |
| Rank 64 pays `84,278` | 71 |
| Both of those changes | 64 and 71 |
| Keep the rank 57 candidate and change its predecessor payer | 57 |
| Keep the rank 64 candidate and change its predecessor payer | 64 |
| Rank 57 pays spare cross `146,152` | 57 and 64 |
| Rank 64 pays that spare cross | 64 and 71 |

Changing an effective primary to the spare cross restores its own lost watch and its block's final watch. Changing the other primary restores only that primary's own watch. Ranks 31 and 44 are effective for the earlier selections, and ranks 33 and 46 are effective for the later selections. A change saving each final watch must be among the first three singles of that six, by the [fourth-single necessity theorem](../../AFTER-RESET-20261214-001/fourth/proof.md#locate-every-possible-earlier-cause). The third earlier draw in each case is a loss-free ordinary cross. Each final watch therefore has exactly two earlier losses that save it, including the preceding link. Rank 57 cannot itself save the rank 71 watch. Literal omissions of any of these primaries or either of the two uses encounter an absent issued distinction during retirement.

## Exact weighting and readout

The nine assignments pay the same full price at every rank, including the preparations and retirements. The two blocks have respective slot multiplicities `20,16,20` for `CD`, `CL`, `DD`. Their choices factor because the shared payment takes one closing slot of the first block and one candidate slot of the second. The first trigger and the two closings have three choices apiece. With all other outside slots and ranks fixed, the qualifying free-draw event consists of `27 × 56² = 84,672` named tapes. Its probability is that count times the full 71-row product in the result. The product charges all competing draws, while the event specifies a schedule. This check uses rolling helpers for retiring the issued sixes.

The terminal cut has 292 distinctions. Its largest part has 202, with one independent part of 24, six even sixes and fifteen opposite pairs. Write `Q` for the number of blocks finishing with groups of sizes three and five. For fixed `Q`, one matching of all 292 distinctions takes the complete missing relation to the other state. The matching fixes every live distinction issued at or after rank 57. The replay checks a full factor identity against the literal seed relation for each history before matching the named factors. The comparison that assigns the lone (3,5) block to opposite positions explicitly moves sixteen old names. At different `Q`, the parity counts are (90,90) for (3,5) and (100,96) for (4,4), so the full missing-word counts distinguish them.

For the same anonymous question, draw once, then ask if the next payment uses two distinctions of that issue. The prices include the whole drawing. Literal calls checked one of each paying-size class in the two extreme main states, including the distinct rules for an internal double and a cross of two triples. The contribution of the common 24-distinction part uses its [previous exact census](../../AFTER-THREE-20261215-001/controls/partners.py#L109).

| Number `Q` | Probability of the two-row observation |
| --- | --- |
| 0 | `5477/1328892` |
| 1 | `18632752/4518565023` |
| 2 | `713735107/172996489452` |

In this conditioned comparison the two ordered effective-primary indicators enter the full anonymous state through `Q`. Let `K` count the earlier primaries. Given `K`, `Q` is binomial with `K` trials and success probability `4/9`. Which positions carry the earlier primaries adds no information about `Q` at fixed `K`. With ℓ protected blocks, the information between the ordered age list and `Q` equals the information between `K` and `Q`, and it stays bounded as ℓ grows. The binomial entropy upper bound is half of log₂ ℓ plus a constant, by adding uniform jitter and comparing with the Gaussian. The maximum point probability at `K` trials is at most a constant times the inverse square root of `K`. Concentration of `K` therefore gives a lower bound of half of log₂ ℓ minus a constant on the conditional entropy of `Q` given `K`. The record conditions on the comparison data. One free observation gives a single binary outcome.

## Spending the remaining distinction groups

Compare the four paths choosing the earlier candidate both times, allowing either qualified intervening use for each. Within each differing block, identify one exceptional slot of the second four with the extra slot of the five. Identify the other four slots of the five with the first four, and identify the remaining second-group slots with the triple. A common sequence pays the exceptional slot, two of the first four and one of the second group against a rolling helper. Both tapes release the same two residual pairs on the third and fourth crosses. Redeeming them spends all eight remaining distinctions of the (4,4) or (5,3) groups. The already released pairs of the chosen candidates are common exterior parts. The rank-71 issue remains untouched.

The four histories have exactly the same complete relation by physical name after rank 83. All twelve clearance prices agree row by row, and the same two-row observation then has probability `53173373/14249839875`. The timing difference in the anonymous readout was carried by the other surviving ordinary groups. The final fresh issue grants no separate readout after their matched removal.

The capped pilot took 1.12 seconds and 137,376 KiB peak resident memory. The nine factual paths, 22 changed tapes, 12 literal omissions, four clearance tapes, and the receiver checks took 23.16 seconds and 397,260 KiB peak resident memory under a 2 GiB cap and 100-second timeout. Reproduce with `python3 -B research/SAVE-BOTH-20261215-001/controls/compose.py`. The comparisons cover these fixed histories and rivals. Survival under unrestricted growth remains a separate question.
