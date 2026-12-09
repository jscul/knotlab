# Referee brief: KIND-RATE-20261209-001 (the five-name parity kind's rate by size and law)

Independent referee in /home/jscul/p-vs-np-contact-first. Write ONLY inside research/KIND-RATE-20261209-001/referee-R1/ (report.md; return it in full in your reply if refused). Do not edit other files, commit, or stop other processes. .venv/bin/python from the repository root; prlimit --as=8589934592; at most 20 minutes and one or two cores per run; do not import the authors' study modules (rate_by_size, native_last, control_native, analyze_kr) — write your own reader. You may regrow histories with the same growers (research/ONE-LAW-CHANCE-20261208-001/grow_chance.py grow(seed, births, 0.9); research/SELF-LAYER-LAW-20261208-001/grow_walk.py grow(seed, births, 0.9, 0.5), one law per process) and read stored histories as data.

Read instrument.md (frozen), the scripts, run.sh, out/*, analysis.json, finding.md, and the advisor's consultation for this study in docs/ADVISOR_HIVEMIND.md.

1. **The rates.** Regrow at least 30 growing histories per law from the frozen seeds and read them at 40, 70, 100 and 150 names with your own exact reader (a set counts when its allowed words are exactly one signed class's 24; classes in research/FIVE-LEAST-20261209-001/kind_sat.py). Do your counts match the stored rows history by history? Is the read stage at N names the right one?
2. **Exactness.** Can the sampled-state reader miss a set (the row guard, tied names, both neq orientations)? Check the direct reads and the known-answer control (all 219 native sets at read 200).
3. **The native re-read** at 400 and 600 on at least 20 sets.
4. **The statistics and wording.** The intervals, Fisher's test, "endings" (only "exactly 24 words" can end), the class tallies, overclaims, and the predictions' scoring.

Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check.
