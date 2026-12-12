# Physical replay of the sign drift

The independent physical replay agrees with all three compact transition rows at seven selected states. Ten population comparisons agree within \(1.161\times10^{-15}\), covering horizons zero, one and five and two distinct clamp switches. The replay also checks the full centering census for the tested one- and two-example readings. [Compact transition calculation](../transition/check.md) · [Comparison results](comparison.json)

## Reconstructing the physical law

The replay reads the eight physical rows, held names and C parameters from the archived implementation. It independently finds the four shortest sequences by looking for rows with two names in common. It computes the grade on the full 24 literal bits from the violated rows and the minority sequence sums. At a tie both kinds contribute eligible signs. The grade and eligible sites agree with the archived engine in 39 cases. All 1,092 tested changes in grade also agree, including the four free-name flips and all 24 sign positions in each case. [Archived C](../../../proofs/CLAMP-LEARN-20261112-001A/CLAMP-LEARN-20261112-001A-P001_a_clamped_phase/clamp_lib.py)

Normalizing row inversions and enumerating name flips gives 512 law classes. Enumerating their physical assignments selects the same 64 rest laws as the archive. The counting law and its opposite each give 256 distinct sign strings after row normalization. The distance uses unrestricted single-sign changes. A separate check minimizes the physical Hamming cost over row inversions for selected literal strings and agrees with the shortest sign-change distances.

The start draws a law class uniformly and divides its mass equally among its satisfying assignments. Enumerating all 256 name flips gives the same post-force distribution as enumerating just the 16 held-name flips. A free name flip changes its signs and its initial value together, leaving those literal values unchanged. For each of the 16 forced words the distribution on the 5,008 occupied literal states is exactly the same. Their grade probabilities are in the [physical results](results.json). The mass initially above the envelope is exactly \(1208501/4815360\), about 0.251, and remains in the distribution.

## The first moves and clamp switches

A state or sign attempt proposes its physical edits before testing the absolute envelope \(W\le4\). Accepted uphill proposals of grade increase two or four have weight \(z=e^{-1}\) or \(z^2\). A failed proposal stays. For example, canonical literal state 37776 has grade six. Of nine eligible signs, three take it to grade four and six stay by the envelope. Its expected next-sign change is \(1/9\) in nearest-law score and \(1/27\) in untaught feasibility. This probe conditions on choosing the sign branch. All rejected signs are included in the denominator.

The six starting mean scores are exactly zero. At the correct clamp the first conditional sign attempt has mean changes \(-583/437760\) and \(-4710583/127733760\) in nearest-law score and untaught feasibility. All six aggregate changes have exact rational coefficients, with zero coefficients for \(z\) and \(z^2\) at this checkpoint. The unconditional ordinary first attempt gives half those changes because a state attempt preserves the law.

| Preparation | Attempts | Nearest-law endpoint | Next-sign nearest-law change | Next-sign untaught feasibility change |
| --- | ---: | ---: | ---: | ---: |
| Ordinary C | 0 | 0 | −0.001331780 | −0.036878136 |
| Ordinary C | 1 | −0.000665890 | +0.005233920 | −0.027186513 |
| Ordinary C | 5 | +0.017894996 | +0.005348095 | −0.015081122 |
| Sign attempts replaced by stays | 5 | 0 | +0.020528038 | −0.039705560 |

After one ordinary attempt with the four held letters `0000`, the above-envelope mass is about 0.180201. Switching to `0011` makes it about 0.247876, and switching instead to `0010` makes it about 0.235425. The switch changes one held input, with a correct and incorrect output respectively. It changes literals and the grade while holding the physical signs fixed. The replay checks a second phase of one attempt under each new clamp, retains both matched completion counts for each example, and excludes both examples and their complements from the untaught feasibility score. These two switch tests use one ordered difference and two answer choices. The compact calculation covers the other ordered differences and the frozen longer phases.

## Filtering and the shuffle comparison

Multiplying the initial law weight by \(1+\eta\) when only the correct taught answer is feasible gives nearest-law means \(83/641,83/385,249/899\) at strengths one through three. Giving the extra weight whenever the correct answer is feasible gives \(83/825,83/569,249/1451\). Untaught feasibility also increases in both controls. Both leave all four centered means exactly zero. The reweighting is constant within each matching group and changes no signs.

Both matching rules permit variation on the full set of 4,096 laws modulo row inversions and free-name flips. For one clamp, completion-count matching leaves nonzero nearest-law and feasibility residuals at 318 and 374 laws. Feasibility matching leaves them at 1,034 and 1,514. The corresponding counts for the pair `0000` then `0011` are 48 and 44, then 464 and 444. These counts concern the full carrier. A preparation can occupy only a subset of it. [State-only support analysis](../transition/check.md)

For a single held example, translating the input and adjusting its parity answer likewise preserves the averaged nearest-set and untaught feasibility comparisons. Flipping only the held answer reverses their signs, including after either matching operation. The replay checks this covariance on 128 selected law representatives under all 16 held words, then checks all 70 balanced answer tables. For these readings a table with \(w\) wrong outputs reduces to the corresponding mixture of correct and wrong clamps. The numbers of tables with \(w=0,2,4,6,8\) are 1, 16, 36, 16 and 1.

For a **fixed** counting-law presentation and its own output-flipped partner, let \(A_x\) be the next-sign score change with correct teaching at input \(x\). Flipping the held answer swaps the two distances and reverses this change. The difference between parity teaching and the uniform average over all 70 balanced tables is \(\sum_x A_x/8\), since half the tables prescribe either output at each given input. For a single balanced table that disagrees with parity on the input set \(S\), the corresponding contrast is \(\sum_{x\in S} A_x/4\). Using only the size of \(S\) requires an additional symmetry of the fixed-partner score. For the two checked partners all eight starting values equal \(-273629/101122560\) exactly, so the reduction holds for them there. After five ordinary attempts the per-input changes agree at the reported precision near \(-0.0115958753\), while the nearest-set probe is positive. The finite per-input checks cover these two partners and horizons. [Fixed-partner calculations](results.json)

## Replay

Run from the repository root with the existing `.venv` used by the archived engine. The comparison builds the compact implementation in a temporary directory with a C++20 compiler. It also accepts an existing binary as a positional argument.

```bash
sign_drift_controls=research/SIGN-DRIFT-20261211-001/controls
prlimit --as=402653184 -- env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$sign_drift_controls/check.py" --pilot
prlimit --as=402653184 -- env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$sign_drift_controls/check.py" --output "$sign_drift_controls/results.json"
prlimit --as=402653184 -- python3 -B "$sign_drift_controls/compare.py" --output "$sign_drift_controls/comparison.json"
```

Probabilities of initial laws and the first-attempt polynomials are exact fractions. The short propagation evaluates the physical kernel with 36-digit decimal arithmetic and brackets \(e^{-1}\) by rational alternating sums. The comparison script independently rounds the accepted components of the seven rows to 62 fixed-point bits and compares the resulting rows exactly. The compact propagation provides the certified arithmetic bounds for the full set of frozen horizons. The capped pilot took 6.12 seconds and 122,224 KiB of peak resident memory. The physical replay took 10.23 seconds and 133,460 KiB. Building and running the comparison took 1.40 seconds and 176,148 KiB. This replay concerns the specified single-copy weighting, physical phase and scores. It leaves performance on a search task outside the comparison.
