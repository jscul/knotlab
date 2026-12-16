# Review of a common output under either partner choice

**Bounded exclusion for B524.** Through four internal payments on a mixed six, at every fixed supporting odd-entrance exterior, every mixed word of the last six occurs. Thus even one legal suppressing history is impossible in the class. Keeping the same old exterior through the comparison, matching the final payers or allowing partial replacement cannot provide the requested operation. The proof also explains why there are successful transfers with *different* readouts that still fail the target. [Freeze](../test.md) · [Odd-entrance proof](../operation.md)

## Attempt to break the proof

A prescribed mixed last word requires both old payer orientations of a fixed parity in every backward step. When each earlier issue has at least two final survivors, make those survivors mixed. The earlier issues then stay mixed in every reconstruction, no matter which old orientations are tried. Adjust total parity on the next-to-last issue, which has at least four survivors, or on the four original survivors for a one-payment history. All possible reconstructions of the original P have odd total, which on six letters guarantees mixing. This works at the supplied exterior independently of the actual letters of the prescribed mixed last word.

The only failure of that construction through four is the first issue losing at least five names. If no more original pays, fix the four original survivors to an odd word. The first issue then has exactly the odd entrance, and the three remaining payments satisfy the preceding argument on it and its descendants. If another original pays, at least five of the six payment slots after the first must come from its first issue. That leaves precisely one original and no slots for a later-issued name. Two payments are doubles on the first issue, at least one before the last. Give that earlier intact child a mixed even word. Its two old payers are then opposite in *every* reconstruction, ensuring the first issue mixes. The three surviving originals can fit total parity. This includes the case in which the sole cross occurs last. At a complete turnover through four only two of eight input slots can ever be from issued groups, so every issued group has at least four survivors and the simpler argument suffices.

Constant final words are excluded by fixed parity and the primitive's two-completion rule. The result is therefore exactly all 62 mixed words at odd entrance. Full support there supplies witnesses at every earlier prefix. Even entrance has additional restrictions and can actually lose a payment. The root OO preparation admits odd entrance at genuine exteriors of the original law.

## Independent count of shared histories

I checked the paired count by a different construction from the primary final-survivor calculation. At a divergence choose three distinct living names in order for the common payer, the first partner and its alternative. All three leave the set of names still common to the two paths. The two partners themselves each remain live on exactly one path. Only common names can be used in the literal common suffix, and a new issue restores six common names at every step. This retains the named identity of the final two payers. In particular, when both paths retire every original, neither differing partner can be an original. The partial-replacement count must still admit such partners.

For length \(k\), let \(N_i=6+4(i-1)\) just before payment \(i\). Each divergence at \(j<k\) contributes

\[
\prod_{i<j}{N_i\choose 2}\;\,N_j(N_j-1)(N_j-2)\;\,
\prod_{i>j}{N_i-1\choose 2}
\]

named ordered comparisons before the entrance screens. Retaining the birth group of each of the three names and applying the same formula with the remaining common group counts gives the full-replacement and legal counts. I used each recorded single-history outcome for the legality filter. Within a birth, an actual permutation transports a marked history and all its later payments together, so a count by remaining group sizes is valid for the comparison.

| Length | Single named histories | Paired named comparisons before legality | Legal comparisons at both entrances | Both paths retire all six, before legality | Both paths retire all six and are legal |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 15 | 0 | 0 | 0 | 0 |
| 2 | 675 | 4,320 | 4,320 | 0 | 0 |
| 3 | 61,425 | 1,179,360 | 1,179,360 | 0 | 0 |
| 4 | 9,398,025 | 360,884,160 | 323,667,360 | 768,960 | 542,160 |

At four the corresponding paired group counts are 1,341 before legality, 1,112 after, and 30 or 23 with all six original names replaced on both paths. The primary census has 173 single patterns, each with full mixed support at odd entrance. Eighteen fail at even entrance. Of the 155 legal at both entrances, eight copy, and 147 have full mixed support at both. I matched all named and grouped comparison categories to the independent receipt, including its 64,800 completely replaced legal comparisons with unequal readouts, counting both orientations. The match-count pilot at length two took under 0.001 seconds. The four-length tally took 0.02 seconds at 11,940 KiB with a 128 MiB limit. These are counts of possible schedules, with no probability weighting. [Primary cases](../output.json) · [Independent census](../census/receipt.json)

## A matched near miss

Number the six original names 1–6. Pay \((1,2),(3,4)\), then \((7,13)\) or \((7,8)\), and finish both histories with \((5,6)\). Both branches spend every original and produce the same final birth. In the cross branch at even entrance, if the remaining original pair were equal, the first two issue parities would be equal at the cut before the cross. In one of the two required cross orientations both would be odd. Equal old inputs in both groups could then make the original P constant. Thus the pair 5,6 must be opposite, so the final issue must be even. The ordinary copy holds here. In the alternative branch keep the second issue mixed even. Its old payers are opposite and already ensure the original was mixed. A mixed surviving part of the first issue can adjust total parity, permitting an odd final word even at even entrance. At odd entrance the general proof permits every mixed final word on both histories. Thus the substitution can change the readout while failing the requested direction of suppression. The ordinary and substitute transfer controls show the same two types of readout. [Named controls](../census/receipt.json)

The prior-work gate and searches are recorded with the companion review. The earlier four-payment transfers supply examples of copying or allowing odd output in both cases. I found no previous complete odd-entrance obstruction over all the placements through four and their same-final-payer matches. Since no target exists in the frozen class, the follow-on use and its price have no witness. Larger internal histories and paths admitting outside payers remain open. [Prior-work check](internal.md) · [Earlier transfer](../../DIFFERENCE-AFTER-20261212-001/transmission/proof.md)

The final report agrees with the independently reconstructed counts before and after legality. The two receipts and the backward-filling proof give the same bounded verdict. [Final report](../output.md) · [Receipt reconciliation](../check_b.py)
