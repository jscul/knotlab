# What was checked beyond the first examples?

The [three questions](instrument.md) have separate proofs. The tests here check their calculations and limits. They do not substitute a finite history for induction. All times below are elapsed seconds on the study host.

**Reproduction.** I reran the original eight-place relation through the project's knot checker and matched the [saved result](../EIGHT-MAKERS-20261211-001/seed/primitive.json). I reran each pilot, then each complete calculation under a 512 MiB limit and compared the emitted JSON byte for byte with the committed controls.

| Test | Pilot | Complete | Peak KiB, complete |
| --- | ---: | ---: | ---: |
| [Matched histories](replay/check.md) | 0.83 | 4.95 | 189384 |
| [Recovery on six old knots](repairs/check.md) | 0.44 | 3.17 | 46768 |
| [Two returns](clocks/proof.md#focused-exact-replay) | 0.14 | 0.77 | 54704 |
| [Both choices on the four names](use.md#exact-finite-check) | 0.03 | 0.14 | 12632 |

**Larger checks.** The [additional replay](one_more.py) ran in 1.65 seconds on a first block and 6.63 seconds on these larger controls, peaking at 224944 KiB under a 1 GiB cap.

- Compare legal offers after three repetitions of the four identical births, to 19 knots in each history. The new groups still have zero and 36 meetings, respectively. In the separate five-birth test actually take the two across meetings whenever they are possible, through 22 knots. The two histories give 0 and 36, then 36 and 0, then 0 and 36, then 36 and 0. Each pair of numbers counts the possible meetings between the two groups just made.
- Challenge the initial condition of the five-birth proof. Start with one spent seed pair. Cross its two sixes four times. Spend the two mixed pairs that remain separately. The successive numbers between the two fresh groups are 0, 0 and 36. The repeated argument needs the parity condition. [Independent derivation](review/partners.md)
- Reconstruct the response on named physical rows with one, two, three and 17 middle knots. All marker draws pass, giving 5, 16, 38 and 3,741 response checks respectively. The first three sizes also have direct unsatisfiability checks for the final effective exterior at every draw, separate from the physical satisfaction check. The 17-middle case checks the physical responses and the final canonical assignment using the proved characterization.
- Extend both ordinary sources through four steps under parity and not-all-equal. Birth counts are 12, 24, 56, 143 and 10, 17, 34, 71. The path calculations up to release index seven pass 36 ordered comparisons each way and 60 same-spacing comparisons with distinct indices. The calculation of joint births one step later uses the first two packets only.

Run from the repository root. Add `--pilot` to an individual calculation for the small case, without the comparison.

```bash
set -eo pipefail
r=research/MEETINGS-AND-RETURNS-20261212-001
t=research/EIGHT-MAKERS-20261211-001/seed
prlimit --as=268435456 -- python3 -B "$t/primitive.py" | cmp - "$t/primitive.json"
for arm in replay repairs clocks use
do
  timeout 90s prlimit --as=536870912 -- env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$r/$arm/check.py" | cmp - "$r/$arm/results.json"
done
timeout 120s prlimit --as=1073741824 -- env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$r/one_more.py"
```

## What if just the middle knot has to stay odd?

The [review of recovery](review/recovery.md) suggested an intermediate control. Forbid both constants at the middle knot and allow them everywhere else. The [additional check](middle.py) adds two clauses per state, holds the initial solution common to the three draws and separately verifies each accepted state and terminal exterior. The pilot through one outside birth took 0.87 seconds. The complete comparison took 1.71 seconds with 36372 KiB peak memory under a 512 MiB limit. With two changes per response, waits zero, one and two are impossible, and three succeeds. With three changes the least wait is two, and with four changes it is zero. Here as in the main comparison each wait excludes the challenge birth itself. This extension came from review, after the original design.

```bash
timeout 90s prlimit --as=536870912 -- .venv/bin/python -B research/MEETINGS-AND-RETURNS-20261212-001/middle.py
```
