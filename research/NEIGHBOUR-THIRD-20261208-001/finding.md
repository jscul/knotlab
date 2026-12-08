# The neighbour third slows the thinning of closings but does not stop it

**With the old third drawn among the payer's neighbours, credited closings still thin out on running uppers over the 47-original lower, more slowly on the point estimates: 430 credits between 300 and 600 names, then 303 between 600 and 1,200. That is a ratio of 0.705, against 0.548 under the uniform third.** Read by start, the difference is largest on the bare lower (0.60 against 0.39) and borderline: the frozen tape bootstrap excludes zero and an exact tape-level test gives p = 0.029 (the smallest four tapes a side can give: every neighbour tape lies above every uniform tape), while a per-credit counting test of the two late bands, which was not frozen, gives p about 0.12. After the ten archived births (0.76 against 0.62) it is not resolved (p 0.20 to 0.24), and pooled it is borderline (p 0.05 to 0.08). The pooled 0.70 sits between the frozen thresholds, so the rule licenses neither "the thinning belongs to the uniform draw" (at least 0.8) nor "the third is not the cause" (at most 0.7). No depth-two join is credited on any tape's own births. These are computed readings of single histories under A461 with the neighbour weighting (A465), and the frozen reader (A464). [Instrument](instrument.md) · [Analysis](analysis.json) · [Differences](differences.json) · [Their script](differences.py)

| Tapes (47 originals) | Draw | 300–600 names | 600–1,200 | Ratio | Tape bootstrap | Below one |
|---|---|---:|---:|---:|---|---:|
| 4 from the bare lower | neighbour | 144 | 86 | 0.60 | 0.49–0.76 | 4 of 4 |
| 4 from the bare lower | uniform | 66 | 26 | 0.39 | 0.32–0.45 | 4 of 4 |
| 8 after the ten archived births | neighbour | 286 | 217 | 0.76 | 0.65–0.89 | 7 of 8 |
| 8 after the ten archived births | uniform | 144 | 89 | 0.62 | 0.48–0.78 | 7 of 8 |
| All twelve | neighbour | 430 | 303 | 0.70 | 0.61–0.81 | 11 of 12 |
| All twelve | uniform | 210 | 115 | 0.55 | 0.44–0.68 | 11 of 12 |

The built join at birth 10 is left out of the counts. Its three archived old births are not moves the neighbour draw could make: payer (47,49), for one, has the menu {6, 7}. So the after-ten start lies outside what that draw samples, and the bare-lower tapes are the clean comparison. For each start, the 95% range of the bootstrap difference (neighbour minus uniform) is 0.08 to 0.37 on the bare lower, −0.07 to 0.33 after ten births, and −0.01 to 0.31 pooled. Deviation from the instrument: it grew 3,200 births so that the widths would pass 1,200 names, but the neighbour tapes reach only 1,106 to 1,170 names, against 1,167 to 1,206 for the twelve uniform tapes; this biases the neighbour ratio down. With both cut at 1,100 names, the pooled ratios are 0.66 and 0.51.

**What changes.**
- **More credits per offer.** Credited closings (all of them) per old offer on a pair of originals run two to four times higher under the neighbour draw on the bare lower: about 0.12 and 0.08 in the two late bands, against 0.045 and 0.019. These figures are approximate, for two reasons. The log stores a window only every 250 births, so the neighbour tapes' offers for births 3,001 to 3,200 are missing while their credits count (on births to 3,000 the 0.084 becomes 0.076). And each window is banded by its last name count.
- **Fewer offers do not explain it.** The offers on original pairs fall at about the same pace under both draws.
- **Nearly all credits are re-closings, by construction.** Under the neighbour draw an old knot has two of its three pairs already sharing a knot (25,316 of 25,317 neighbour old writes), so a new credit can hardly arise. Its own new credits are 21 up to 300 names (3 bare, 18 after ten) and 1 after; 16 more, at births 10 or earlier on the after-ten tapes, are the archived births.
- **The two-original class** has a ratio of 0.66.
- **Three-original knots.** Accepted old writes on three original names are about 55 per tape up to 300 names under the neighbour draw and on the four uniform bare tapes, then 0 to 3 per tape past 300 names under the neighbour draw (by names at the birth) against none under the uniform draw.
- **The built pair.** Re-closings of the built pair (49, 52), to be counted apart, number zero on every after-ten tape under either draw.
- **Spent draws.** Each neighbour tape spends 1,188 to 1,384 draws on repeats and empty menus, which never reach the offer log, against 100 to 120 under the uniform draw.

**The frozen prediction.**

| Part of the advisor's prediction | Outcome |
|---|---|
| Pooled ratio between 0.4 and 0.85 | holds (0.70) |
| Ratio at most 0.8, credence about two in three | holds |
| Two-original class within 0.2 of 0.59 | holds (0.66) |
| Share of new credits lower in both late bands | holds (they nearly vanish) |
| At least three times as many three-original accepted writes | fails: about the same up to 300 names, a handful after |

**Credits per doubling of names** (advisor's count from the census files, twelve tapes a side):

| Draw | 75–150 | 150–300 | 300–600 | 600–1,200 |
|---|---:|---:|---:|---:|
| Neighbour | 563 | 484 | 430 | 303 |
| Uniform | 481 | 273 | 210 | 115 |
| Neighbour, bare four | 175 | 187 | 144 | 86 |
| Uniform, bare four | 146 | 88 | 66 | 26 |

The draws separate most at the first doubling, and no ratio rises towards one. The neighbour tapes stop at 1,106 to 1,170 names; filling their last band at its late rate would give about 0.76, still between the thresholds. Rows read at nominal depth two and credited at depth one double, from 15 to 31.

**Not shown.** None of this proves recurrence or finiteness under either draw. Neither draw reaches the harmonic band, and both are read only to about 1,150 names, with one reader (A464), on one built lower. The after-ten difference is not resolved at twelve tapes.

**Cost.** Each tape took 4 to 9 minutes to grow and each census 6 to 11 minutes, at one core and 4 GiB, six at a time.
