# Referee report R1 · SUBSTITUTE-UPPER-THIRDS-20261206-001

The referee was an independent Claude Opus subagent at extra-high effort, used because Codex was unavailable until 13 December. It worked from [the brief](brief.md) and its own code, importing none of the author's modules. It could not write this file itself, so the thread saved its final report here verbatim in substance. Its scripts, results and logs are in this folder. Each run was capped at 8 GiB on one core and took at most 400 seconds.

## Verdict: confirmed with fixes

Every computed claim it rechecked holds when recomputed with its own code. Nothing blocks a result. The fixes are narrowings:

- one application of the theorem is stated more broadly than its proof covers;
- one pinning checkpoint is broken by its sampler;
- several sentences need their scope stated.

The author was revising the texts during review, so the comments refer to the versions on disk at 12:01 local time.

## Fixes needed

1. **The r = 1 routes.**
   - Proof §2 says "with any first third and any choice of w", and the decision note says "each completes only finitely often almost surely for any first third".
   - The proof covers r = 1 only when the first third comes from a fixed menu of at most V names.
   - With an unrestricted first third, the bound per enrollment is O(1/n), and summing over widths gives a divergent harmonic series, so the method decides nothing.
   - The six r = 1 credits have original substitutes, so the credited cases themselves are covered.
   - Reword as: any first third when r ≥ 2; an original first third for the r = 1 routes.
2. **A missing hypothesis.**
   - The constant C·K^r is uniform only for a fixed finite template: a bounded number of fresh roles, each born on a specified pair of bound roles, and finitely many orders.
   - "Any number of fresh births on bound pairs may interleave" should say that births outside the route may interleave, while the route's own roles form a fixed finite set.
   - All three families satisfy this.
3. **The pinning record at 1,000 births, seed 1, 47 originals.**
   - The Glucose sampler returned the same input 24 times, and the record shows 172/358 = 48% held at some input.
   - The complement of any allowed input is also allowed, and the stage has at least 64 distinct complete inputs, so this is a failure of the sampler.
   - Two samplers that actually use their random choices give 98.9% to 99.2% at that checkpoint.
   - As written, "96–100% at every checkpoint" contradicts the author's own `dilution/finding.md`.
   - Also reword "at some one of 24" to "at some input among 24", because the best single input holds 60% to 78%.
4. **`repeat/finding.md`.**
   - Lower knots 5, 2, 15 and 14 cannot each return both words at a common complete original. Once a complete original satisfying the removed knot is fixed, the erased stage equals the intact stage.
   - They return the words plainly, which is what the grader tests.
   - Only the parent marks at births 4 and 8 return the words at a common original.
5. **The scope of the "pinned" statements.**
   - The sentences in `substitutions.md` and the decision note should name their basis: five simulated runs up to about 1,200 names under A461/A428, where "held" means held at some sampled input.
   - Proof §3's "fails, by computation" should be "is not supported by computation up to about 1,200 names".
6. **Minor wording.**
   - The newest preparations, 53 and 153, take both values at the signed originals. They are therefore an exception to "every upper-born name is already pinned there".
   - The 18 transported donor routes re-route the second elementary part. Their later old thirds are still names of the route, so the theorem applies.
   - The four-write route has r ≥ 2 (from 2 to 8 over the ten births), not r = 2.
   - "Once for each new fresh name" rests on one receipt. The referee checked one more case: fresh 55 on (49,53) or (49,54), then N(49,52,55). Its core conditions pass; its matched comparisons were not run.
7. **Headline precision (optional).**
   - 749 of the 782 credits come from the four-write route, and 597 come from it alone.
   - In that route the displaced third y is written again on the relabelled payer (k,c), and the substitute is a necessary earlier cause.
   - This meets A462 and is not a retry of N(x,h,y). It is worth saying, so that "earns" is not read as the substitute taking over y's role.

An earlier draft condition on Y_n in proof §3 was already corrected on disk.

## Claim 1 · the census: confirmed

The referee recounted every figure from the raw ledgers (`census.py`, `census.json`).

- **The menus.** L = 130 + 980, with 45 upper-born substitutes. Its own exact gate reproduces every menu's legal and refused sets (`menu_check.py`).
- **None of the 1,110 pays the requested depth at once.** This rests on the proof in `closing/finding.md`. The referee read the argument but did not machine-check it. It checked the premises:
  - the earlier old marks number 0–1 against 2 needed on 47 originals, and 0–5 against 6 needed on 139;
  - only 53 and 153 take two values at the signed complete originals (`terminal_check.py`);
  - G = P = 118 and 344 by its own gate (`gcheck.py`), so the stated masses hold.
- **782 earn the requested depth later**, 92 on 47 originals and 690 on 139.
  - Every earner is original, and the set equals `verdicts.json`.
  - By family: four-write 749, donor 158 and unchanged suffix 33.
  - Every donor and suffix credit has the substitute's own birth among its returning cuts.
- **The upper-born substitutes.** 24 were tested and 21 skipped.
  - The skipped set is exactly z in [139,146) at births 14, 18 and 20 (`extensions/enclosing.py`).
  - The 24 tested fail as 11 / 6 / 4 / 3, as stated.
  - The suffix family also refuses the 21 skipped names: 19 on its constituent-order precondition and 2 physically.
- **471 pay their local depth at once**: 467 in the two-cause ledgers, plus the two readings of third 145, plus 141 and 144 at 139/20.
- **1,110 of 1,110 leave a later join possible without credit.**
- **The number r of later named old writes.** Exactly six substitutes have r = 1, all original, all at birth 47/8: thirds 0, 1, 13 and 21 on the suffix route, and 22 and 26 on the donor route. Every other credit has r ≥ 2, and none has r = 0.
- **All 1,356 credited routes rechecked on literal stages** (`sweep.py`; 749 four-write, 158 donor and 449 suffix readings), covering all 782 substitutes. Each was checked for four things:
  - the lost pair is allowed before and absent after;
  - the full measured table loses exactly that pair;
  - every listed lower knot returns both words;
  - every listed birth, including the substitute's own, returns them at a common complete original.

  There were no failures. `local_sweep.py` does the same for all 471 receipts paid at once, also with no failures.

## Claim 2 · the second closing: confirmed

The referee read the lower from the 139 archive's `exterior` field and the ten births from the 47 archive's first paid parent (`repeat_check.py`).

- **The loss.** 0010111 and 1101000 are allowed before and absent after, and the table goes from 128 words to 126 with every proper projection full.
- **The lower knots.** Omitting knot 5, 2, 15 or 14 returns the words, and {2, 5, 14, 15} is the complete set of single lower knots that do.
- **The parent marks.** Births 4 and 8 return the words at a common original.
- **The first join.** Omitting birth 10 does not return them: the first join supplies the payer, not a cause.
- **The remaining tests.**
  - The sibling and three-of-four tests pass.
  - All twelve births are legal, and all 13 prefixes are faithful under its own gate.
  - The 46 present names split 25 / 11 / 10, as claimed.

## Claim 3 · the route theorem: holds with fixes 1 and 2

- **The inequalities hold:** 9h/(n(n−1)); the bound 9CK^r[(n−1)^−(r+1) + (n−1)^−r/r]; and O(VK/n²) for r = 1.
- **At most two enrollments per width.** This is correct, because one fresh birth N(u,v,h) creates exactly the payers (u,h) and (v,h).
- **The enrollment hypothesis holds at every birth.** At each of the ten, h was born just before, on a pair containing x.
- **No counterexample was found.**

## Claim 4 · simulation and pinning: confirmed

The referee ran its own A461 upper with its own exact gate (`sim.py`), seeds 101 and 102, for 600 births on 47 originals.

| Run at 600 births | Names n | Held pairs P | Share of held pairs touching an original |
|---|---:|---:|---:|
| Referee, seed 101 | 266 | 1,249 | 0.635 |
| Referee, seed 102 | 266 | 1,235 | 0.622 |
| Author, seeds 1–4 | 262–266 | 1,228–1,237 | 0.601–0.640 |

Old-offer acceptance by the number of original names (0 / 1 / 2 / 3) is 29 / 22 / 15 / 17% and 33 / 21 / 13 / 15% in the referee's runs. In the author's seed 1 it is 29 / 21 / 15 / 14% at 1,000 births and 22 / 17 / 10 / 13% at 3,000. The ordering matches.

The referee's gate accepts all of the author's first 600 accepted births. False refusals cannot be checked, because rejected offers are not stored.

Recomputed pinning (`pins.py`, with a greedy random assignment of originals and separately Minisat with random phases):

| Run and births | Held at one input, mean | Held at some input among 24 |
|---|---:|---:|
| 47 originals, seed 1, 250 births | 58–61% | 97.4% |
| 47 originals, seed 1, 1,000 births | 57–59% | 98.9–99.2% (author's record: 48%, the sampler failure) |
| 47 originals, seed 1, 3,000 births | 52–54% | 96.5–97.2% |
| 139 originals, seed 1, 1,000 births | 59% | 98.2–98.5% |
| 139 originals, seed 1, 2,500 births | 56–58% | 97.8–98.1% |

## Claim 5 · overclaims

These are fixes 1, 3, 5 and 6 above. The referee found no "typical", "rare" or "likely" without a named weighting, and no computed claim stated as proved.

One sentence in the decision's scaffold line needs to name which scaffold was varied: the pinning runs start on the two built lowers, and only the upper is sampled.

## Not checked

- the matched true/fresh comparison arms;
- source-only reimposition, sibling and three-of-four tests on the census receipts (checked only for the second closing);
- the renewed existence receipts, which were counted but not recomputed;
- the whole-depth argument beyond its premises;
- the physical-supply and incidence proofs;
- false refusals by the author's gate.
