# Under the walk law every attachable pattern roots completed copies at a positive lower share of names

**Under the walk law (A477), for every attachable pattern H, the lower limit of the share of names whose attempt completes
H is at least α_H > 0, almost surely once the fifth name is born; so every attachable pattern, those with old writes
included, roots completed protected copies at a positive lower share of names, not only infinitely often (proof; refereed, confirmed with
fixes, [report](referee-R1/report.md)).** The proof thins each race to an exact chance, so each thinned attempt succeeds with chance exactly α_H after
any past (the real attempt at least as often), and bounds the variance of the thinned count by 3K·α_H·n through a
martingale over draws (a draw touches at most 3K attempts); Chebyshev along squares gives the lower share. No limit is
shown, copies overlap, and none is shown present together at one stage. No bound on old writes is needed for this count
by names. The paid joins of every depth are such patterns, but their chance per attempt is below 10^(−85.7) at depth two
and 10^(−208.5) at depth three (the self-layering referee's upper bounds; deeper not computed), so the share says
nothing a finite run can see. On the stored histories the first races land
inside their bounds.

**The scaffold test (the coordinator's).** The result does not need A477's particular walk: it holds for every rule for the
old third whose chance of naming a name is at most a constant times its partners over the held pairs (R1) and whose chance
of naming a pattern's third along its own names is bounded below (R2) (proof, section 4). The walk with any length law
giving every length positive chance meets both for every pattern; a third uniform within one step meets both for patterns whose old thirds are one step away;
a third uniform within two or more steps fails R1 in a fan, so the proof does not cover it; law A's third, uniform over
all names, fails R2 and loses the share for patterns with an old write (refereed). So the positive lower share is about
the class of rules meeting R1 and R2, not about the registered walk; under the two uniform local rules the race shares are
of the walk's order (`census_rules.json`). [Proof](proof.md) · [Census](census.json)

## The census (computed)

For every name from 4 on in 16 stored histories per arm, the races of its attempt read off the history (`census.py`);
shares of resolved races, with the walk law's bounds from Lemma 2 (lower) and the self-layering referee's fresh-competitor
bound (upper):

| Race | Walk, b = 1/2 | Bounds | Walk, b = 9/10 | Bounds | Law A, b = 1/2 |
|---|---|---|---|---|---|
| Launch: a fresh name on a pair of y | 0.636 (4,058 of 6,378) | 0.4 – 1 | 0.155 (1,243 of 8,031) | 0.069 – 1 | 0.306 (2,298 of 7,504) |
| u on (y, z) | 0.183 (542 of 2,968) | 0.08 – 0.25 | 0.035 (39 of 1,105) | 0.014 – 0.25 | 0.082 (153 of 1,859) |
| v on (y, z) after u | 0.136 (59 of 434) | 0.044 – 0.167 | 0.054 (2 of 37) | 0.008 – 0.167 | 0.041 (6 of 145) |
| An old write inside after u and v | 0 of 47 | from 0.003 | 0 of 2 | from 0.005 | 0 of 6 |

Every walk-law share lies within its bounds. These rows test the refereed Lemma 2 of the self-layering study, not the new
steps of this proof (its launch row agrees with that referee's figures). By thirds of the birth index the launch shares
fall by about 0.04 in the three arms of the census. The referee measured why: quick resolutions do not lean to failure,
and in a fixed window after birth the shares are level; at 9/10 the decline is real, since the exact per-draw launch chance
falls with the stage (0.31 to 0.15 on one history) as the gate refuses fewer old offers touching y, while at 1/2, under law
A and under the two uniform local rules there is no trend. The theorem is untouched (q is a lower bound). No attempt
reached an old write inside its enrolled names; about one success was expected among the 47 resolved fourth races at 1/2
(the referee's exact per-draw chances, 0.014 to 0.026), so the zero tests nothing. Launches still open when the histories
end: 4,604 of 10,982 at 1/2. The census counts from name 4, as the theorem does; its `size_1` control, run by the referee,
agrees on all 96 stages, and m_T/m_end ≥ q holds on all 81,632 race stages it evaluated (least margin 1.155·q).

## What this does not show

- **A limit, a share of the stage, per knot, or a waiting time.** The latter need P = O(n): sketched by hand for b < 1/3,
  and not available from faithfulness alone for b ≥ 1/3; the stored histories have old writes a name 1.50 and 1.49 at
  names 250 and 500 at 9/10, 0.28 and 0.30 at 1/2.
- **Fresh patterns under law A.** Law A's zero for old-write patterns is proved (the advisor's argument, refereed); a
  positive share for fresh patterns under law A would need P = O(n) by the bound used.
- **Any ranking of patterns**: α_H is a lower bound, tiny for patterns with old writes.
- **The dispersion of completions by history** was not run.
