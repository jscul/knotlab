# Exact reader census on the two archived one-round rosters

Every one of the 252 qualifying readings had four populated selector cells. All 252 failed the full-register equality test, and the largest conditional score before that test was 12622/49995. The table counts every selector assignment and both answer orders for each reader. Exchanging the two reader identities transposes the cells and gives the same tests and score.

| Archived roster | Complete allowed words | Mark pairs / supporting splits | Cell masses | Ordered readings | Full-register passes | Largest conditional score | Largest independent-index score |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| `tree_4_2_extra` | 54,378 | 4 / 4 | Unequal | 144 | 0 | 23329/126701 | 94/1007 |
| `tree_4_3_extra` | 54,000 | 3 / 3 | Equal | 16 | 0 | 61/250 | 37/250 |
| `tree_4_3_extra` | 54,000 | 3 / 3 | Unequal | 92 | 0 | 12622/49995 | 4/25 |

The two records are the grown forms of two archived four-knot trees with one extra loose distinction each. I enumerated all 524,288 complete assignments at each grown stage. Both grown rosters preserved the exact set of allowed old words. The archived births spent each old singly held distinction once and had disjoint fresh sets. The 18 grown support projections gave exactly their not-all-equal relations and passed K1–K3 using `knotlab check`. The six previously saved placements also reproduced their full 64-entry histograms and conditional scores.

I tested all 255 two-part divisions of the nine knots in each roster. At least two distinctions separate each qualifying reader-support pair, and the divisions used for scoring expose exactly two distinctions outside both mark triples. The qualifying common names were `0,9` in the first roster and `2,3` in the second. Joining the side counts on each of the four possible shared words gave the same 64 marked-word counts as the literal enumeration for **every** supporting split. A second arithmetic check using direct signed sums and normalized marginals agreed on all 252 readings and all 36 repeated-meeting control readings. [Exact results](results.json) · [Archived literal inputs](../../../artifacts/FOUR-READINGS-20261120-001C/FOUR-READINGS-20261120-001C-E001_embodied_settings/sample_tables.json.gz)

The closest physical reading was `(0,6,5),(10,11,8)` in response-pair-then-selector order in the second roster. Its masses were `13014,13986,13986,13014`. The two changes in Alice's full register were each 31/8917, and Bob's were each 135/17834. Its score was 1203/8917. The closest equal-mass reading still changed one register by 9/250.

## Controls

| Control | Selector-cell masses | Full registers hide the far selector | Largest conditional score | Largest independent-index score |
| --- | --- | --- | ---: | ---: |
| Two genuine not-all-equal knots sharing two unmarked distinctions | 57, 56, 56, 57 | No | 2/57 | 2/113 |
| Frozen supplied two-bit factor weights | 30, 20, 20, 30 | Yes | 32/15 | 32/25 |
| Unit weight on the supported eight-name words of that supplied control | 7, 6, 6, 7 | No | 40/21 | 10/13 |
| Prior supplied 16-word relation on six marks | 4, 4, 4, 4 | Yes | 4 | 2 |
| Prior supplied 5:1 weights on two unlinked parity knots | 48, 48, 48, 48 | Yes | 8/3 | 2/3 |
| Unit complete-state weighting on the same two parity knots | 16, 16, 16, 16 | Yes | 0 | 0 |

The repeated meeting has 226 complete words. Its full-register change is 15/1064 in every local comparison in each of the 36 orders. The frozen factor control preserves whole-word complementation and factors between the two readers conditional on the two bits. Its raw correlations are (1, −4/5, −4/5, 7/15). For either reader the normalized response-pair distribution in binary order is (0, 3/10, 2/5, 3/10) at its selector 0 and its reverse at selector 1. Its two marked triples each project to the six ternary not-all-equal words. Its masses are unequal and its supplied complete-word weights vary on the positive support. Giving unit weight to each of those same supported eight-name words makes all four full-register changes 2/21. The [independent proof](../audit/review.md) also rules out the exact unsmoothed table for ordinary presentations satisfying the physical hypotheses. Its support omits mandatory words. [Frozen control](../instrument.md) · [Prior 16-word comparison](../../FOUR-READINGS-20261120-001C/results.md#when-the-settings-belong-to-the-state-the-supplied-relation-works-as-stated) · [Prior 5:1 weighting](../../ENTANGLEMENT-READ-20261120-001/decision.md)

## Reproduction and limits

```sh
/usr/bin/time -f 'pilot elapsed %e s, peak %M KiB' prlimit --as=536870912 -- \
  python3 -B research/TWO-READERS-20261211-001/checks/check.py --pilot
/usr/bin/time -f 'full elapsed %e s, peak %M KiB' prlimit --as=536870912 -- \
  python3 -B research/TWO-READERS-20261211-001/checks/check.py \
  --output research/TWO-READERS-20261211-001/checks/results.json
```

The 16,384-assignment pilot and controls took 0.08 s and 25,716 KiB peak resident memory. The pilot estimated about 0.16 s for the two bare scans. The full check including the split counts and canonical projections took 0.85 s and 35,456 KiB. These are exhaustive counts of two fixed roster stages and the named controls. The comparison resolves neither B239 for other ordinary rosters nor the abstract bound at equal masses. The selectors were values inside sampled states, and the independent-index controls reuse those same weighted words with the indices varied separately.
