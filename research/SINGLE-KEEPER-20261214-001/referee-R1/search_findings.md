# Exhaustive withholding at birth 1,300 in the history from seed 81

**Upheld.** Among sets of inside births closed under use for the closure issued at birth 148, nine is the least number whose withholding restores any of the three recorded meetings. Every outside birth, including the dividing birth, stays in the replay. Exactly one of the 985 closed sets of nine succeeds, and all 2,963 closed sets of sizes zero through eight fail.

| Withholding, closed under use | Removed births | Result for the three sampled pairs |
| --- | --- | --- |
| Births 333 and 462 with all later users | 333, 395, 461, 462, 508, 718, 926, 977, 1019 | All return. All 61 proper closed subsets fail. |
| Birth 348 with all later users | 348, 412, 505, 608, 616, 626, 708, 718, 808, 926, 955, 1172 | All return. All 64 proper closed subsets fail. |
| Births 718 and 926, shared by both sets | 718, 926 | All remain lost. |

The first two rows are the only inclusion-minimal successes. Each of the 8,425 closed sets obeys the same rule for each meeting. It returns exactly when the set includes birth 348 or includes both births 333 and 462. This yields 559 successful sets. Withholding a single generating birth can also give a larger success. Birth 274 generates a successful set of ten, comprising birth 274 and the nine in the first row.

The ordered pairs of unpaid names were (7556, 896), (3898, 891) and (6699, 891). All five distinct names remained available under every withholding. These results concern three sampled losses at one birth in the history drawn by uniform first name then partner.

## Reconstruction and checks

The referee's seeded history replay matched all 273 archived loss rows through birth 1,300. A separate pass marked the six names issued at birth 148 and marked the six outputs of a later birth precisely when both of its inputs were marked. This reproduced the 26 inside births. All later users of the names issued by those 26 births were themselves inside.

The chronological enumeration branches on keeping or withholding each inside birth. Withholding an issuer forces the omission of all its later users. A second enumeration traced every one-birth omission forward through the original physical names and formed every union of those sets. The two methods enumerated exactly the same 8,425 distinct closed sets. For each set, the referee's physical-incidence reader evaluated the three meetings at the end of the retained history. Every return also had a successful legal replay from the original seed through the dividing birth, with the original names. [Seeded history](search_tape.json) · [All outcomes](search_all.json) · [Minima and counts](search_summary.json)

An additional replay through the referee's independent two-completion law checked every retained payment in all 8,425 sets. All were legal and all three meetings were available immediately before the dividing birth in every case. After the division, the law agreed for every set and every pair with the physical-incidence reader. All three meetings returned in 559 cases and all three stayed lost in 7,866 cases. [Complete legality and outcome comparison](search_crosscheck.json)

The 97-case search pilot took 0.88 seconds. The full physical-incidence search took 79.92 seconds, with peak resident memory of 31,216 KiB on one core. A 64-case pilot for the second law estimated 151 seconds for the full replay. Sharing identical payment prefixes reduced the complete check to 2,428,789 payment steps, which took 165.49 seconds with peak resident memory of 88,560 KiB on one core. [Physical-incidence pilot](search_all_pilot.json) · [Two-completion pilot](search_crosscheck_pilot.json)

From the repository root, run the following commands. The programs verify existing result files on a rerun.

```bash
referee=research/SINGLE-KEEPER-20261214-001/referee-R1
bounded=(timeout 420s prlimit --as=8589934592 -- taskset -c 13 .venv/bin/python -B)
"${bounded[@]}" "$referee/search_least.py" --prepare
"${bounded[@]}" "$referee/search_least.py" --max-size 26 --output "$referee/search_all.json"
"${bounded[@]}" "$referee/search_summary.py"
"${bounded[@]}" "$referee/search_crosscheck.py"
```
